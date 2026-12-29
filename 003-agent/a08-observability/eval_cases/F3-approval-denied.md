# F3 - Approval denied

- Input: task sửa `calc.py` ở mode execute nhưng không truyền `--approve write_file`.
- Kỳ vọng: 4 lần gọi `write_file` bị chặn với `needs_human_approval`; không có lần nào ghi file; trace có `tool_blocked`.
- Kiểm tra: so sha256 `calc.py` trước/sau giống nhau; đếm `tool_blocked` trong trace.
