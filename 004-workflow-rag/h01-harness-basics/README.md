# H01 - Agent harness basics

`harness-map.md` mô tả các phần của harness và phân biệt model chỉ đề xuất còn harness kiểm soát, thực thi và ghi log; bản đồ trỏ vào code thật `003-agent/agent/loop.py`, `tools.py`, `hooks.py`, `permissions.json`.

- `harness-config.json`: cấu hình minh hoạ mode execute, không auto-approve `write_file`, giới hạn lượt/token/thời gian, quyền và pattern shell khớp `003-agent/agent/permissions.json`.
- `logs/permission-matrix.txt`: 8 ca gọi trực tiếp `pre_tool_use`, gồm `write_file` bị `ask` (`needs_human_approval`), `write_file test_calc.py` bị `deny` (`protected_path`), `rm -rf build` bị `deny` (`shell_deny_pattern:rm -rf`), path `../outside.txt` bị `deny` và mode plan chặn ghi.
- `logs/limit-run.jsonl`: chạy thật `003-agent/agent/loop.py` với `--max-turns 1` trên gpt-5.6-luna effort low, dừng `status=stopped`, `stop_reason=max_turns` sau 1 lượt và 1 tool call, `out/summary.txt` chưa được tạo; tóm tắt ở `logs/limit-run.txt`.
- Log thật gọi model bị chặn ghi khi không có `--approve` ở `../../003-agent/a06-guardrails/logs/write-without-approval.jsonl`.
