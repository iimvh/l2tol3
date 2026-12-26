# T03 - MCP permissions

Quyền do host và server quyết định, model chỉ gửi yêu cầu. Bài mẫu: connector chỉ đọc (`readonly-connector`) bị từ chối lệnh xoá.

- `codex-config.toml`: luật phía host cho Codex CLI, allow `search_issues`/`get_issue_status`, ask với `update_issue_status` (`approval_mode = "prompt"`), deny `delete_issue` (`disabled_tools`, không nằm trong `enabled_tools`)
- `../issue-mcp/permissions.json`: luật phía server, scope theo tool/resource/prompt và 3 client theo sha256 token (`readonly-connector` chỉ `read:issues`, `triage-writer` thêm `write:issues`, `issue-admin` thêm `admin:issues`); `../issue-mcp/server.py` kiểm tra trong middleware trước khi chạy và ghi audit, không ghi token
- `demo-tokens.txt`: 3 token demo (không phải secret thật) để chạy lại; server chỉ lưu sha256
- `logs/audit.jsonl`: 5 dòng audit từ các lần chạy Codex, 3 allow, 2 deny
- `logs/host-allow.txt`, `logs/host-ask-denied.txt`, `logs/host-deny-delete.txt`: host cho gọi đọc PAY-102, ca đổi trạng thái bị chặn vì cần người duyệt (`MCP tool call requires approval, but approval policy is never`), ca xoá không có tool để gọi
- `logs/server-deny-delete.txt`, `logs/server-deny-update.txt`: host mở hết tool nhưng token chỉ đọc, model gọi `delete_issue`/`update_issue_status` bị server trả `is_error` thiếu `admin:issues`/`write:issues`, dữ liệu không đổi
- `logs/scope-checks.txt`, `logs/http-bearer.txt`, `logs/temp-copy.txt`: gọi thẳng client stdio và Streamable HTTP với token thiếu/sai, và bản sao dữ liệu cho `triage-writer`/`issue-admin`; `logs/token-check.txt` quét 31 file trace, 0 lần token xuất hiện

Chạy lại: đặt `ISSUE_MCP_TOKEN` rồi `python ../issue-mcp/server.py` (stdio) hoặc `--http` (gửi `Authorization: Bearer`), truyền các khoá trong `codex-config.toml` cho `codex exec` qua `-c` (hoặc dán vào `~/.codex/config.toml`). Codex CLI gpt-5.6-luna effort low chạy 5 lần: host cho phép đọc, host chặn `update_issue_status` và `delete_issue`, server chặn `delete_issue` và `update_issue_status` với token chỉ đọc.
