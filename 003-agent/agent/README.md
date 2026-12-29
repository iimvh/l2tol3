# agent

Project dùng chung cho rank 3: vòng lặp agent có giới hạn, tool, hook, subagent và workspace demo sửa lỗi `calc.py`.

- `loop.py`: vòng lặp chính, giới hạn lượt/token/thời gian, completion gate, lưu state/plan, dọn context, ghi trace JSONL.
- `tools.py`, `hooks.py`, `permissions.json`: tool theo mode, kiểm tra quyền và chặn lệnh/path nguy hiểm trước khi chạy.
- `model.py`, `turn.schema.json`: gọi Codex CLI `gpt-5.6-luna` effort low và ép output JSON theo schema.
- `subagent.py`, `subagents/`: subagent có ngữ cảnh riêng, trả summary (`log-investigator`, `test-reviewer`).
- `workspace/`: fixture `calc.py` lỗi, `test_calc.py`, `logs/ci.log`, `build/old.tmp`.
- Chạy: `python loop.py --task "..." --workspace <ws> --mode plan --state state.json --trace trace.jsonl`; thêm `--mode execute --approve write_file` khi cần ghi file, `--resume` để chạy tiếp từ state cũ.
