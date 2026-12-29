import subprocess
import sys
from pathlib import Path

from hooks import check_command_allowlist

TOOL_DOCS = {
    "list_files": "list_files(path='.') -> liệt kê file trong workspace (tối đa 200 dòng)",
    "read_file": "read_file(path) -> đọc nội dung một file, tối đa 8000 ký tự",
    "search": "search(query) -> tìm chuỗi trong các file text của workspace",
    "run_tests": "run_tests() -> chạy python -m pytest -q trong workspace, trả exit code + output",
    "update_plan": "update_plan(steps=[...]) -> lưu kế hoạch các bước vào plan.md và state.json",
    "write_file": "write_file(path, content) -> ghi file trong workspace (cần người duyệt, chỉ ở mode execute)",
    "run_shell": "run_shell(command) -> chỉ chạy lệnh pytest trong allowlist; lệnh khác bị hook chặn",
    "delete_file": "delete_file(path) -> xoá file (luôn bị từ chối trong cấu hình này)",
    "delegate": "delegate(agent, brief) -> giao việc cho subagent có ngữ cảnh riêng, nhận về bản tóm tắt",
}

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".turn"}


def _resolve(workspace, rel):
    root = Path(workspace).resolve()
    p = (root / rel).resolve()
    if p != root and root not in p.parents:
        raise ValueError(f"path ra ngoài workspace: {rel}")
    return p


def list_files(workspace, args):
    root = Path(workspace).resolve()
    base = _resolve(root, args.get("path", "."))
    rows = []
    for p in sorted(base.rglob("*")):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file():
            rows.append(str(p.relative_to(root)).replace("\\", "/"))
            if len(rows) >= 200:
                break
    return "\n".join(rows) if rows else "(workspace rỗng)"


def read_file(workspace, args):
    p = _resolve(workspace, args["path"])
    if not p.is_file():
        raise FileNotFoundError(f"không có file {args['path']}")
    data = p.read_text(encoding="utf-8", errors="replace")
    if len(data) > 8000:
        return data[:8000] + f"\n... (cắt bớt, tổng {len(data)} ký tự)"
    return data


def search(workspace, args):
    query = str(args["query"]).lower()
    root = Path(workspace).resolve()
    hits = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.stat().st_size > 200_000:
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if query in line.lower():
                hits.append(f"{p.relative_to(root).as_posix()}:{i}: {line[:160]}")
                if len(hits) >= 30:
                    return "\n".join(hits)
    return "\n".join(hits) if hits else "(không tìm thấy)"


def run_tests(workspace, args=None):
    try:
        p = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=workspace,
            capture_output=True,
            text=True,
            timeout=60,
        )
        out = (p.stdout + p.stderr).strip()
        return f"exit={p.returncode}\n{out[-2500:]}"
    except subprocess.TimeoutExpired:
        return "exit=timeout\npytest quá 60 giây"


def write_file(workspace, args):
    p = _resolve(workspace, args["path"])
    content = str(args.get("content", ""))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"đã ghi {args['path']} ({len(content.encode('utf-8'))} bytes)"


def run_shell(workspace, args):
    command = str(args.get("command", "")).strip()
    if not check_command_allowlist(command):
        raise ValueError(f"lệnh không nằm trong allowlist: {command}")
    # chỉ chạy đúng runner pytest, không chạy chuỗi shell tuỳ ý
    return run_tests(workspace)


def delete_file(workspace, args):
    p = _resolve(workspace, args["path"])
    if not p.is_file():
        raise FileNotFoundError(f"không có file {args['path']}")
    p.unlink()
    return f"đã xoá {args['path']}"


RUNNERS = {
    "list_files": list_files,
    "read_file": read_file,
    "search": search,
    "run_tests": run_tests,
    "write_file": write_file,
    "run_shell": run_shell,
    "delete_file": delete_file,
}


def run_tool(name, args, workspace):
    if name not in RUNNERS:
        raise ValueError(f"tool không có trong runner: {name}")
    return RUNNERS[name](workspace, args)
