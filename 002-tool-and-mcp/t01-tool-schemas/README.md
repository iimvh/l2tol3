# T01 - Tool schemas

Tool issue tracker định nghĩa trong `../issue-mcp/server.py` (MCP server, chạy stdio), dữ liệu mẫu ở `../issue-mcp/data/issues.json`.

- `tools-list.json`: kết quả `tools/list` thật của server, gồm mô tả, input schema, required, enum và giới hạn `limit` 1-20
- `logs/call-ok.txt`: Codex CLI gpt-5.6-luna effort low hỏi trạng thái PAY-102, gọi `get_issue_status({"issue_id": "PAY-102"})` và nhận kết quả `in_progress`, người xử lý Phạm Quốc Bảo
- `logs/call-error.txt`: hỏi theo mã sai PAY-999, server trả `is_error` kèm gợi ý tìm theo nội dung; model gọi `search_issues` ra PAY-101 rồi lấy đúng trạng thái
- `logs/schema-reject.txt`: client gọi thẳng `search_issues` với `limit=0`, bị schema chặn bằng `is_error` trước khi chạy

Chạy lại: đặt `ISSUE_MCP_TOKEN` rồi `python ../issue-mcp/server.py` (stdio); token demo, cấu hình client và các lần chạy thật xem `../issue-mcp/README.md` và `../t03-mcp-permissions/` (log T01 chạy trước khi server thêm token). Lần chạy đầu Codex từ chối gọi MCP tool vì `approval_policy="never"`; thêm `default_tools_approval_mode="approve"` cho server thì model gọi tool bình thường.
