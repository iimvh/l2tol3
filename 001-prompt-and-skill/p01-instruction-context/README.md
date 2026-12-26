# P01 - Instruction & context design

Trích acceptance criteria từ ticket ra JSON.

- `prompt.md`: prompt, `{{DATA}}` là chỗ dán nội dung ticket
- `schema.json`: schema đầu ra
- `inputs/1.md` ... `5.md`: 5 ticket chạy thử (`5.md` là ticket không có tiêu chí nào)
- `outputs/1.json` ... `5.json`: 5 output mẫu, mỗi ticket một file

Output sinh bằng gpt-5.6-luna (effort low) qua Codex CLI, cả 5 đều khớp `schema.json`.
