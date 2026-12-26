# issue-mcp

Server MCP issue tracker mẫu (dự án PAY), dùng chung cho T01-T03.

- `server.py`: viết bằng `mcp` SDK 2.3.0 (`MCPServer`); tool `search_issues`, `get_issue_status`, `update_issue_status`, `delete_issue`; resource `issues://open`, `issues://{issue_id}`; prompt `triage_issue`
- `data/issues.json`: 12 issue mẫu (6 open, 3 in_progress, 3 closed)

Chạy stdio: `python server.py`. Chạy Streamable HTTP: `python server.py --http` (http://127.0.0.1:8765/mcp).

Codex CLI gọi server: thêm vào `codex exec` các cờ `-c 'mcp_servers.issue_tracker.command="python"'`, `-c 'mcp_servers.issue_tracker.args=["-u","<đường-dẫn>/server.py"]'` và `-c 'mcp_servers.issue_tracker.default_tools_approval_mode="approve"'`.
