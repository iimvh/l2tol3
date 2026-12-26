# S02 - Ba tầng nạp skill

Trace thật của Codex CLI 0.180 với skill `testcase-writer` đặt trong `.agents/skills/` của một thư mục host, model gpt-5.6-luna effort low.

- `prompt-input-skills.txt`: trích `<skills_instructions>` do `codex debug prompt-input` sinh ra; skill chỉ hiện tên và đường dẫn `testcase-writer: (file: r7/testcase-writer/SKILL.md)`, không có description hay thân bài
- `trace.txt`: bản đọc được của log; `events.jsonl`: log `--json` thật của một lần chạy
- `story.md`: input; `out/cases.json`, `out/cases.md`: kết quả; `answer.txt`: câu trả lời cuối
- `results.md`: ba tầng nạp, số đo `SKILL.md` và so với ngưỡng khuyến nghị

Tầng 1 chỉ nạp metadata tên và đường dẫn. Tầng 2 agent đọc `SKILL.md` bằng lệnh đầu tiên. Tầng 3 agent chỉ đọc `assets/cases.schema.json`, `scripts/validate_cases.py`, `scripts/render_cases.py` sau khi đã chọn dùng skill, rồi mới ghi `out/cases.json` và chạy validator.
