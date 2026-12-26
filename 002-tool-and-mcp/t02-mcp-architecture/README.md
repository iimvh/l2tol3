# T02 - MCP architecture

MCP server issue tracker ở `../issue-mcp/server.py`. Codex CLI là host, bên trong chạy client MCP nối tới server qua JSON-RPC 2.0; server là tiến trình riêng chạy `server.py`.

- `primitives.txt`: client liệt kê đủ 4 tool (model tự gọi: `search_issues`, `get_issue_status`, `update_issue_status`, `delete_issue`), 2 resource (client đọc theo URI: `issues://open`, `issues://{issue_id}`), 1 prompt (mẫu người dùng chọn: `triage_issue`), rồi đọc thử `issues://open` và lấy `triage_issue(PAY-104)`
- `client-call.png`: log thật từ Codex CLI (gpt-5.6-luna, effort low) qua stdio, model gọi `search_issues({"query": "thanh toán", "status": "open"})` ra PAY-111 và PAY-103 rồi gọi `get_issue_status` cho từng issue
- `http-call.txt`: cùng server chạy `--http` tại `http://127.0.0.1:8765/mcp` (Streamable HTTP), client MCP Python gọi `search_issues({"query": "webhook"})` ra PAY-103, đọc resource và lấy prompt

Chạy lại: đặt `ISSUE_MCP_TOKEN` (token demo ở `../t03-mcp-permissions/demo-tokens.txt`) rồi `python ../issue-mcp/server.py` (stdio) hoặc thêm `--http`. Stdio dùng khi client và server cùng máy, server là tiến trình con, không cần mạng hay token. Streamable HTTP dùng khi server ở xa hoặc nhiều client dùng chung, cần endpoint `/mcp` và thêm auth khi mở ra ngoài.
