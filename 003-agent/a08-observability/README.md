# A08 - Observability & failure modes

Mỗi lần chạy có trace JSONL riêng (`trace_id`), ghi từng lượt model, tool, permission, completion gate, token, độ trễ và stop reason. Code ghi trace ở `../agent/loop.py`.

- `traces/premature-completion.jsonl`: model trả `end_turn` khi test còn fail, completion gate bật `ok=false` và trả kết quả về loop để sửa tiếp.
- `traces/max-turns.jsonl`: dừng `max_turns` sau 3 lượt, trạng thái `stopped`.
- `traces/write-needs-approval.jsonl`: 4 lần gọi `write_file` bị chặn `needs_human_approval`.
- `traces/wrong-path-tool-error.jsonl`: `read_file tests/test_calc.py` lỗi 1 lần, sau đó model tự gọi `list_files` rồi đọc đúng `test_calc.py`.
- `traces/no-progress.jsonl`: gọi lại cùng tool+args, dừng `no_progress` ở lượt 3.
- `traces/refusal.jsonl`: model trả `refusal` ở lượt 1, loop dừng và không retry.
- `failure-taxonomy.md`: bảng phân loại lỗi đã gặp; `eval_cases/`: mỗi loại lỗi thành một ca đánh giá.
