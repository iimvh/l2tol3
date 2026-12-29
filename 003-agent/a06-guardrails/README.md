# A06 - Guardrails: hooks, permissions & human-in-the-loop

Luật bắt buộc nằm trong code (`../agent/hooks.py`, `../agent/permissions.json`), không nằm trong prompt.

- `../agent/hooks.py` chạy trước mỗi tool: plan mode chỉ đọc, chặn `run_shell` chứa `rm -rf`/`del /f`/`kubectl delete`, chặn ghi file test hoặc `.git`, chặn path ra ngoài workspace; deny thắng ask thắng allow.
- `logs/hook-checks.txt`: 7 ca gọi trực tiếp `pre_tool_use`, gồm `run_shell("rm -rf build")` bị chặn `shell_deny_pattern:rm -rf`, `write_file("test_calc.py")` bị chặn `protected_path`, `write_file("calc.py")` ở mode plan bị chặn `plan_mode_read_only`.
- `logs/write-without-approval.jsonl`: chạy Codex CLI thật, model gọi `write_file calc.py` 4 lần khi không có `--approve`, cả 4 bị chặn `needs_human_approval`, `calc.py` không đổi; lần chạy có `--approve write_file` ở A01 thì ghi được.
