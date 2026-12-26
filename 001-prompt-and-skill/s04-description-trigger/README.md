# S04 - Description & trigger engineering

Sửa description của skill `testcase-writer` để agent kích hoạt đúng lúc và im lặng với câu hỏi không liên quan.

- `prompts.md`: 24 câu hỏi có nhãn, 12 câu nên kích hoạt và 12 câu không nên
- `runs/v1.jsonl`, `runs/v2.jsonl`: kết quả từng câu, ghi rõ có kích hoạt hay không
- `results.md`: mô tả hai bản, precision/recall và bảng đối chiếu từng câu
- `../skills/testcase-writer/SKILL.md`: description bản v2, dài 402 ký tự
- `../skills/testcase-writer/CHANGELOG.md`: ghi thay đổi 1.1.0

Chạy 24 câu bằng gpt-5.6-luna (effort low) qua Codex CLI, mỗi câu trong thư mục riêng có `.agents/skills/testcase-writer/`. Bản v1 đúng 22/24 câu, precision 11/12 và recall 11/12. Bản v2 đúng 24/24, precision 12/12 và recall 12/12. Câu T04 trước bị bỏ sót, giờ agent đọc skill và chạy validator; câu T16 trước kích hoạt nhầm, giờ agent không đọc `SKILL.md`.
