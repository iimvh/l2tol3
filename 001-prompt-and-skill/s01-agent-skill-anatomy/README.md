# S01 - Agent Skill anatomy

Skill `testcase-writer` viết acceptance test case từ user story, kiểm bằng script rồi render bảng Markdown.

- `../skills/testcase-writer/SKILL.md`: frontmatter có name trùng tên thư mục, description nêu việc skill làm, khi nào dùng và khi nào không
- `../skills/testcase-writer/scripts/`: `validate_cases.py`, `render_cases.py`
- `../skills/testcase-writer/assets/cases.schema.json`: schema `out/cases.json`
- `story.md`: user story dùng chạy thử
- `cases.json`, `cases.md`: output agent tạo ra
- `codex-skill-call.png`: ảnh chụp log lần chạy Codex CLI, agent đọc `SKILL.md`, gọi hai script và nhận `OK 4 case, phu 3/3 AC`

Lần chạy thử dùng gpt-5.6-luna (effort low) qua Codex CLI trên thư mục có `.agents/skills/testcase-writer/`. Agent tạo 4 test case phủ AC-1, AC-2, AC-3; validator báo `OK 4 case, phu 3/3 AC`. Ảnh chụp từ bản 1.0.0, trước khi S04 chỉnh description.

![Lần chạy Codex CLI gọi skill testcase-writer](codex-skill-call.png)
