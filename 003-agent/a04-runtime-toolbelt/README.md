# A04 - Agent runtime & tool belt

Chọn tự viết vòng lặp nhỏ (`../agent/loop.py`, `../agent/tools.py`) và dùng Codex CLI `gpt-5.6-luna` effort low làm model, không dùng harness có sẵn, vì cần kiểm soát trực tiếp stop reason, giới hạn, hook và trace.

- `runtime.json`: cấu hình runtime, lý do chọn, chế độ plan/execute, danh sách tool kèm lý do và giới hạn.
- `../agent/permissions.json`: mặc định chỉ đọc (`list_files`, `read_file`, `search`, `run_tests`, `update_plan`, `delegate`); `write_file` và `run_shell` chỉ ở mode execute và cần duyệt; `delete_file` bị từ chối.
- `logs/plan-mode.jsonl`: chạy mode plan chỉ gọi tool đọc, không sửa file.
- `logs/execute-mode.jsonl`: chạy mode execute, `write_file` được duyệt bằng `--approve write_file`, sửa `calc.py` rồi test pass.
