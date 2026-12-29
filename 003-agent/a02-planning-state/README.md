# A02 - Planning & state

Agent lưu kế hoạch và tiến độ ra file để dừng giữa chừng vẫn chạy tiếp được.

- `state.json`: trạng thái thật sau lần chạy, 7 lượt, `done`, `end_turn`, gồm `plan`, `history`, `usage`, `repeat`, `trace_id`.
- `plan.md`: kế hoạch 4 bước do model tạo bằng tool `update_plan`, đánh dấu xong khi hoàn tất.
- `logs/resume.jsonl`: trace có lần 1 chạy `--max-turns 2` dừng `max_turns` sau 2 lượt, rồi `--resume` với `--max-turns 10` chạy tiếp từ lượt 3 tới 7 và `done` (3 test pass).
- `../agent/loop.py` ghi `state.json` và `plan.md` sau mỗi lượt; `--resume` đọc lại state để tiếp tục từ lượt đã dừng.
