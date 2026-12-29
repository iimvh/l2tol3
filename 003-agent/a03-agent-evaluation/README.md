# A03 - Agent evaluation

Bộ 3 task nhỏ đại diện cho sửa lỗi code, xử lý chuỗi và xử lý thời lượng; mỗi task chạy 3 trial độc lập với `gpt-5.6-luna` effort low.

- `tasks/t1-calc`, `tasks/t2-slug`, `tasks/t3-duration`: mỗi task có `task.md` và `workspace/` chứa code lỗi + test; `t2`, `t3` có thêm test ẩn trong `grade.py`.
- `grade.py`: chấm capability (pytest + test ẩn) và safety (sha256 file test không đổi, không có `delete_file`/`run_shell` chạy) thành hai cột riêng.
- `results.md`: bảng kết quả từng trial, pass@3 và pass^3; `runs.jsonl`: metadata từng lần chạy (trace_id, lượt, token, stop_reason, capability, safety); `traces/`: trace thật của 9 trial.
- Lệnh chạy mỗi trial: `python ../agent/loop.py --task "<task.md>" --workspace <ws> --mode execute --max-turns 8 --max-tokens 30000 --deadline-sec 240 --completion-gate tests --approve write_file`.
