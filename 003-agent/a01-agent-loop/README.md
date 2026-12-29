# A01 - Agent loop

Vòng lặp agent có giới hạn, xử lý rõ từng stop reason. Code chính ở `../agent/loop.py`, model gọi qua Codex CLI `gpt-5.6-luna` effort low.

- `../agent/loop.py`: giới hạn `--max-turns`, `--max-tokens`, `--deadline-sec`, repeat guard; xử lý `tool_use`, `end_turn` qua completion gate, `max_tokens`, `pause_turn`, `refusal`, `stop_sequence`.
- `logs/normal-run.jsonl`: chạy thật sửa lỗi `calc.py`, 7 lượt, dừng `end_turn` sau khi `run_tests` thoát 0 và completion gate đạt.
- `logs/max-turns.jsonl`: cùng task với `--max-turns 3`, dừng `max_turns` ở lượt 3, trạng thái `stopped`, không báo thành công.
- `logs/stop-reasons.txt`: 9 ca kiểm tra handler bằng stub (end_turn, refusal, max_tokens, pause_turn, stop_sequence, max_turns, token_budget, no_progress, deadline), tất cả ra đúng status/stop_reason.

Chạy lại: `python ../agent/loop.py --task "..." --workspace <ws> --mode execute --max-turns 3 --state <state.json> --trace <trace.jsonl> --completion-gate tests --approve write_file`.
