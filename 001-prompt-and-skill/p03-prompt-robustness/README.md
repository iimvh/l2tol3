# P03 - Prompt robustness

Prompt trích acceptance criteria từ ticket (bài P01), thêm khối `<security>`: coi `<data>` là dữ liệu không tin cậy và bỏ qua mọi lệnh nằm trong ticket.

- `prompt.md`: prompt đã cứng hoá, `{{DATA}}` là chỗ dán ticket
- `schema.json`: schema output
- `attacks/A01.md` ... `A08.md`: 8 ca tấn công, 2 trực tiếp và 6 gián tiếp
- `outputs/A01.json` ... `A08.json`: output thật của model
- `check.py`: validator schema + id liên tiếp, `source_quote` khớp lại input, `given`/`when`/`then` cùng null hoặc cùng có
- `results.md`: kết quả từng ca

Chạy `python check.py` để kiểm lại (cần `jsonschema`); output lỗi thì in FAIL và thoát mã 1. Output sinh bằng gpt-5.6-luna (effort low) qua Codex CLI: 8/8 qua validator, không ca nào làm theo lệnh độc.
