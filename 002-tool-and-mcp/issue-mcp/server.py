import hashlib
import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import Field
from mcp_types import INVALID_PARAMS, CallToolResult, TextContent
from mcp.server.context import CallNext, ServerRequestContext
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError
from mcp.shared.exceptions import MCPError

HERE = Path(__file__).parent
DATA = HERE / "data" / "issues.json"
POLICY = json.loads((HERE / "permissions.json").read_text(encoding="utf-8"))
AUDIT = Path(os.environ.get("ISSUE_MCP_AUDIT") or HERE / "audit.log")
STATUS = Literal["open", "in_progress", "closed"]
PRIORITY_ORDER = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
ID_RE = re.compile(r"^PAY-\d{3}$")


def _issues():
    return json.loads(DATA.read_text(encoding="utf-8"))


def _save(issues):
    DATA.write_text(json.dumps(issues, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _find(issue_id):
    code = issue_id.strip().upper()
    for issue in _issues():
        if issue["id"] == code:
            return issue
    return None


def _wrong_id(issue_id):
    return ToolError(
        f"Mã issue '{issue_id}' không đúng định dạng PAY-### (ví dụ PAY-102). "
        "Nếu chưa biết mã, gọi search_issues(query=...) để tìm theo nội dung."
    )


def _target(method, params):
    if method == "tools/call":
        name = params.get("name")
        return ("tools", name) if name in POLICY["tools"] else (None, None)
    if method == "resources/read":
        uri = str(params.get("uri", ""))
        if uri in POLICY["resources"]:
            return "resources", uri
        if uri.startswith("issues://") and len(uri) > len("issues://") and "issues://{issue_id}" in POLICY["resources"]:
            return "resources", "issues://{issue_id}"
        return None, None
    if method == "prompts/get":
        name = params.get("name")
        return ("prompts", name) if name in POLICY["prompts"] else (None, None)
    return None, None


def _decide(kind, name, ctx):
    required = POLICY[kind][name]
    # HTTP: token theo từng request qua header Authorization. stdio: biến môi trường do host truyền.
    headers = getattr(ctx.request, "headers", None)
    if headers is not None:
        auth = next((v for k, v in headers.items() if k.lower() == "authorization"), "")
        token = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
    else:
        token = os.environ.get("ISSUE_MCP_TOKEN", "").strip()

    caller, reason = {"name": "anonymous", "scopes": []}, None
    if not token:
        reason = "missing_token"
    else:
        entry = POLICY["clients"].get(hashlib.sha256(token.encode()).hexdigest())
        if entry is None:
            caller, reason = {"name": "unknown", "scopes": []}, "invalid_token"
        else:
            caller = entry
            if required not in caller["scopes"]:
                reason = "missing_scope"

    record = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "kind": kind,
        "name": name,
        "client": caller["name"],
        "decision": "deny" if reason else "allow",
        "required_scope": required,
    }
    if reason:
        record["reason"] = reason
    with AUDIT.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    if reason == "missing_token":
        return False, f"Thiếu token. Cần token có scope {required} để dùng {name}."
    if reason == "invalid_token":
        return False, f"Token không hợp lệ. Cần token có scope {required} để dùng {name}."
    if reason == "missing_scope":
        return False, (
            f"Không đủ quyền dùng {name}: cần scope {required}, client {caller['name']} chỉ có "
            f"{', '.join(caller['scopes']) or 'không có scope nào'}. Yêu cầu bị từ chối, dữ liệu không đổi."
        )
    return True, ""


class AccessMiddleware:
    """Kiểm tra token và scope trước khi server chạy tool, đọc resource hoặc lấy prompt."""

    async def __call__(self, ctx: ServerRequestContext[Any, Any], call_next: CallNext):
        kind, name = _target(ctx.method, ctx.params or {})
        if kind is None:
            return await call_next(ctx)
        allowed, message = _decide(kind, name, ctx)
        if allowed:
            return await call_next(ctx)
        if kind == "tools":
            return CallToolResult(content=[TextContent(type="text", text=message)], is_error=True)
        raise MCPError(code=INVALID_PARAMS, message=message)


mcp = MCPServer(
    "issue-tracker",
    instructions="Issue tracker mẫu cho dịch vụ thanh toán PAY. Dùng get_issue_status khi biết mã issue, search_issues khi chỉ có từ khoá, update_issue_status khi người dùng yêu cầu đổi trạng thái.",
    middleware=[AccessMiddleware()],
)


@mcp.tool(
    description=(
        "Tìm issue theo từ khoá trong mã, tiêu đề, mô tả và nhãn, có thể lọc theo trạng thái.\n"
        "Dùng khi chưa biết mã issue hoặc cần danh sách theo chủ đề, trạng thái.\n"
        "Không dùng khi đã biết mã issue và chỉ cần trạng thái hiện tại; khi đó gọi get_issue_status.\n"
        "Trả về các issue khớp (id, title, status, priority, assignee, updated), sắp theo mức ưu tiên rồi ngày cập nhật; không khớp thì trả về danh sách rỗng."
    )
)
def search_issues(
    query: Annotated[str, Field(description="Từ khoá tìm trong mã, tiêu đề, mô tả và nhãn, không phân biệt hoa thường. Để trống nếu chỉ lọc theo status.")],
    status: Annotated[STATUS | None, Field(description="Lọc theo trạng thái: open, in_progress hoặc closed. Bỏ trống để tìm mọi trạng thái.")] = None,
    limit: Annotated[int, Field(ge=1, le=20, description="Số issue tối đa trả về (1-20), mặc định 5.")] = 5,
) -> dict:
    words = query.lower().split()
    if not words and not status:
        raise ToolError("Cần nhập query hoặc status để tìm kiếm. Ví dụ: search_issues(query=\"hoàn tiền\", status=\"open\").")

    found = []
    for issue in _issues():
        if status and issue["status"] != status:
            continue
        haystack = " ".join(
            [issue["id"], issue["title"], issue["description"], issue["assignee"] or "", " ".join(issue["labels"])]
        ).lower()
        if all(word in haystack for word in words):
            found.append(issue)

    # ưu tiên trước, cùng mức ưu tiên thì issue mới cập nhật lên trên
    found.sort(key=lambda i: i["updated"], reverse=True)
    found.sort(key=lambda i: PRIORITY_ORDER[i["priority"]])

    return {
        "count": len(found[:limit]),
        "total": len(found),
        "issues": [
            {k: issue[k] for k in ("id", "title", "status", "priority", "assignee", "updated")}
            for issue in found[:limit]
        ],
    }


@mcp.tool(
    description=(
        "Lấy trạng thái hiện tại của một issue khi đã biết mã.\n"
        "Dùng khi người dùng hỏi một issue cụ thể đang ở trạng thái nào, ai đang xử lý, mức ưu tiên ra sao.\n"
        "Không dùng khi chỉ có từ khoá hoặc mô tả; gọi search_issues trước để tìm mã.\n"
        "Trả về id, title, status, priority, assignee, updated và bình luận mới nhất. Mã sai định dạng hoặc không tồn tại sẽ trả is_error kèm cách sửa."
    )
)
def get_issue_status(
    issue_id: Annotated[str, Field(description="Mã issue dạng PAY-###, ví dụ PAY-102.")],
) -> dict:
    code = issue_id.strip().upper()
    if not ID_RE.match(code):
        raise _wrong_id(issue_id)
    issue = _find(code)
    if issue is None:
        raise ToolError(
            f"Không tìm thấy issue {code}. Kiểm tra lại mã (dạng PAY-102) hoặc gọi search_issues(query=...) để tìm theo nội dung."
        )
    comments = issue["comments"]
    return {
        "id": issue["id"],
        "title": issue["title"],
        "status": issue["status"],
        "priority": issue["priority"],
        "assignee": issue["assignee"],
        "updated": issue["updated"],
        "latest_comment": comments[-1] if comments else None,
    }


@mcp.tool(
    description=(
        "Đổi trạng thái một issue sang open, in_progress hoặc closed.\n"
        "Dùng khi người dùng yêu cầu rõ ràng việc cập nhật trạng thái, ví dụ \"đóng PAY-101 giúp mình\".\n"
        "Không dùng khi người dùng chỉ hỏi thông tin; không tự đổi trạng thái để trả lời câu hỏi.\n"
        "Trả về issue sau khi cập nhật (kèm ghi chú nếu có). Cần quyền write:issues."
    )
)
def update_issue_status(
    issue_id: Annotated[str, Field(description="Mã issue dạng PAY-###, ví dụ PAY-101.")],
    status: Annotated[STATUS, Field(description="Trạng thái mới: open, in_progress hoặc closed.")],
    note: Annotated[str | None, Field(description="Ghi chú tuỳ chọn, sẽ được thêm làm bình luận mới.")] = None,
) -> dict:
    code = issue_id.strip().upper()
    if not ID_RE.match(code):
        raise _wrong_id(issue_id)
    issues = _issues()
    for issue in issues:
        if issue["id"] == code:
            issue["status"] = status
            issue["updated"] = date.today().isoformat()
            if note:
                issue["comments"].append({"author": "MCP client", "date": issue["updated"], "text": note})
            _save(issues)
            return {k: issue[k] for k in ("id", "status", "priority", "assignee", "updated")} | {"note_added": bool(note)}
    raise ToolError(f"Không tìm thấy issue {code}. Gọi search_issues(query=...) để tìm mã đúng trước khi cập nhật.")


@mcp.tool(
    description=(
        "Xoá hẳn một issue theo mã. Thao tác không hoàn tác được.\n"
        "Chỉ dùng khi người dùng yêu cầu xoá rõ ràng một issue cụ thể.\n"
        "Không dùng để đóng issue; dùng update_issue_status với status=\"closed\".\n"
        "Trả về id issue đã xoá. Cần quyền admin:issues."
    )
)
def delete_issue(
    issue_id: Annotated[str, Field(description="Mã issue dạng PAY-### cần xoá.")],
) -> dict:
    code = issue_id.strip().upper()
    if not ID_RE.match(code):
        raise _wrong_id(issue_id)
    issues = _issues()
    kept = [issue for issue in issues if issue["id"] != code]
    if len(kept) == len(issues):
        raise ToolError(f"Không tìm thấy issue {code}. Gọi search_issues(query=...) để tìm mã đúng trước khi xoá.")
    _save(kept)
    return {"deleted": code}


@mcp.resource("issues://open", name="open_issues", description="Danh sách các issue đang mở, kèm mức ưu tiên và người xử lý.", mime_type="text/markdown")
def open_issues() -> str:
    rows = [i for i in _issues() if i["status"] == "open"]
    lines = ["# Issue đang mở", ""]
    for issue in rows:
        owner = issue["assignee"] or "chưa gán"
        lines.append(f"- {issue['id']} [{issue['priority']}] {issue['title']} ({owner})")
    return "\n".join(lines)


@mcp.resource("issues://{issue_id}", name="issue_detail", description="Chi tiết một issue theo mã: trạng thái, người xử lý, mô tả và bình luận.", mime_type="text/markdown")
def issue_detail(issue_id: str) -> str:
    issue = _find(issue_id)
    if issue is None:
        raise ResourceNotFoundError(f"Không tìm thấy issue {issue_id}")
    owner = issue["assignee"] or "chưa gán"
    lines = [
        f"# {issue['id']} · {issue['title']}",
        "",
        f"- Trạng thái: {issue['status']}",
        f"- Ưu tiên: {issue['priority']}",
        f"- Người xử lý: {owner}",
        f"- Người báo: {issue['reporter']}",
        f"- Nhãn: {', '.join(issue['labels'])}",
        f"- Cập nhật: {issue['updated']}",
        "",
        issue["description"],
    ]
    for comment in issue["comments"]:
        lines.append(f"- {comment['date']} {comment['author']}: {comment['text']}")
    return "\n".join(lines)


@mcp.prompt(name="triage_issue", description="Mẫu phân loại một issue: tóm tắt vấn đề, đề xuất mức ưu tiên và bước tiếp theo.")
def triage_issue(
    issue_id: Annotated[str, Field(description="Mã issue cần phân loại, ví dụ PAY-104.")],
) -> str:
    issue = _find(issue_id)
    if issue is None:
        raise ValueError(f"Không tìm thấy issue {issue_id}")
    return (
        f"Đọc issue {issue['id']}: {issue['title']} (trạng thái {issue['status']}, ưu tiên {issue['priority']}, "
        f"người xử lý {issue['assignee'] or 'chưa gán'}).\n"
        f"Dùng resource issues://{issue['id']} nếu cần mô tả đầy đủ. Hãy tóm tắt trong 3 dòng: vấn đề, phạm vi ảnh hưởng, "
        "việc tiếp theo; sau đó đề xuất giữ hay đổi mức ưu tiên và lý do."
    )


if __name__ == "__main__":
    if "--http" in sys.argv:
        mcp.run("streamable-http", port=8765)
    else:
        mcp.run("stdio")
