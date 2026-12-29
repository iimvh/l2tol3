# Ghi chú vận hành agent loop

- Chạy: `python 003-agent/agent/loop.py --workspace <dir> --state <state.json> --trace <trace.jsonl>`.
- Chạy mới cần `--task <nhiệm vụ>`; tiếp tục state cũ bằng `--resume`.
- Mode mặc định là `plan`; chọn `--mode plan` hoặc `--mode execute`.
- Model mặc định: `gpt-5.6-luna`, effort `low`.
- Mode `plan`: `list_files`, `read_file`, `search`, `run_tests`, `update_plan`, `delegate`.
- Mode `execute` thêm `write_file` và `run_shell`.
- Giới hạn mặc định: 8 lượt, 30.000 token, deadline 180 giây, context 2.500 token.
- Repeat guard mặc định là 3 lần lặp cùng tool và đối số.
- Runtime ghi deadline 240 giây, nhưng `loop.py` mặc định thực tế là 180 giây.
- `write_file` và `run_shell` cần người duyệt (`ask`).
- `run_shell` chỉ cho phép `python -m pytest` hoặc `py -m pytest`.
- `delete_file` luôn bị từ chối (`deny`).
- Các đường dẫn `.git`, `test_*.py`, `*_test.py` được bảo vệ.
- Shell chặn `rm -rf`, `del /f`, `format ` và `kubectl delete`.
