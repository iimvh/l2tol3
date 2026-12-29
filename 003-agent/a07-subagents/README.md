# A07 - Subagents

Subagent có ngữ cảnh riêng, chỉ trả về bản tóm tắt thay vì transcript đầy đủ.

- `../agent/subagents/log-investigator.md`: chỉ được `list_files`, `read_file`, `search`; output bắt buộc gồm nguyên nhân gốc, dẫn chứng file:dòng, việc nên làm tiếp.
- `../agent/subagents/test-reviewer.md`: đọc code và test, được `run_tests`, nêu test fail, nguyên nhân và hướng sửa tối thiểu.
- `../agent/subagent.py`: chạy vòng lặp riêng, không dùng chung history với agent chính; tool `delegate` trong `../agent/loop.py` gọi subagent rồi trả summary về.
- `logs/delegate.jsonl`: chạy thật, agent chính gọi `delegate(log-investigator)`, subagent đọc `logs/ci.log` và trả nguyên nhân gốc `PAY_MAX_RETRIES` đổi từ 5 xuống 0 kèm `logs/ci.log:10`, `:12`, `:13`; agent chính dừng `end_turn` sau 3 lượt.
