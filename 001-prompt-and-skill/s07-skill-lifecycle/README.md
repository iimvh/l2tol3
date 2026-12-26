# S07 - Skill distribution & lifecycle

PR thay đổi skill `testcase-writer` từ 1.1.0 lên 1.2.0: https://github.com/iimvh/l2tol3/pull/1

- `../skills/testcase-writer/CHANGELOG.md`: changelog 1.0.0, 1.1.0, 1.2.0
- `../skills/testcase-writer/SKILL.md`: owner `iimvh`, version 1.1.0 trên main và 1.2.0 trong nhánh PR
- `../s04-description-trigger/prompts.md`: bộ 24 câu trigger dùng đánh giá
- `../s03-skill-testing-safety/cases.md`: bộ 8 ca outcome dùng đánh giá
- `evaluation.md` gốc nằm trong PR tại `skills/testcase-writer/EVALUATION.md`, kèm `evaluation/trigger_v120.jsonl`, `evaluation/outcome_v120.jsonl`, `evaluation/guard_tests.txt`

PR thêm kiểm tra đường dẫn vào `render_cases.py` để chỉ ghi được `out/cases.md`, bump version lên 1.2.0 và cập nhật changelog. Kết quả đánh giá bản 1.2.0: guard 4/4, outcome 23/24 so với baseline 9/24, trigger precision 12/13 và recall 12/12. PR đang mở và chưa có người review nên ô tự kiểm về PR review để trống.
