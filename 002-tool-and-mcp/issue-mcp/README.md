# issue-mcp

MCP server issue tracker mẫu (dự án PAY, 12 issue trong `data/issues.json`), dùng chung cho T01-T03.

- `server.py`: `MCPServer` của SDK `mcp` 2.3.0; Codex CLI là host, chạy client MCP nối tới server này
- Tools (model tự gọi): `search_issues`, `get_issue_status`, `update_issue_status`, `delete_issue`
- Resources (client đọc theo URI): `issues://open`, `issues://{issue_id}`
- Prompt (mẫu người dùng chọn): `triage_issue(issue_id)`
- `data/issues.json`: 12 issue mẫu (6 open, 3 in_progress, 3 closed)

Chạy stdio: `python server.py`. Chạy Streamable HTTP: `python server.py --http` (http://127.0.0.1:8765/mcp).
Stdio hợp khi client cùng máy cần mở server cục bộ; Streamable HTTP hợp khi server ở xa hoặc nhiều client dùng chung.

Codex CLI gọi server: thêm vào `codex exec` các cờ `-c 'mcp_servers.issue_tracker.command="python"'`, `-c 'mcp_servers.issue_tracker.args=["-u","<đường-dẫn>/server.py"]'`, `-c 'mcp_servers.issue_tracker.default_tools_approval_mode="approve"'`.
