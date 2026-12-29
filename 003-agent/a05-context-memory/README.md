# A05 - Context engineering & memory

Agent chỉ đọc file khi gọi tool và dọn kết quả tool cũ khi ngữ cảnh vượt `--context-limit` (tính bằng tiktoken `o200k_base`). Code ở `../agent/loop.py`.

- `logs/context-cleanup.jsonl`: chạy thật 5 lượt, 4 lần gọi tool; lượt 2 dọn kết quả `update_plan` nhỏ (3402 -> 3435 token, tăng nhẹ), lượt 3 dọn kết quả `logs/ci.log` cũ và giảm từ 3565 xuống 937 token, giữ lại 1 kết quả tool gần nhất.
- `NOTES.md`: file ghi chú bền được loop ghi trong workspace mỗi lần dọn ngữ cảnh, gồm nhiệm vụ, kế hoạch và các quyết định dọn context; agent đọc lại `NOTES.md` mỗi lượt thay vì dựa vào hội thoại cũ.
- `state.json`/`plan.md` (xem A02) lưu kế hoạch và tiến độ ra file; `--context-limit 1200` là ngưỡng dùng trong lần chạy này.

Chạy lại: `python ../agent/loop.py --task "..." --workspace <ws> --mode plan --context-limit 1200 --state <state.json> --trace <trace.jsonl> --completion-gate none`.
