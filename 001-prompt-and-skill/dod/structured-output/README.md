# DoD G1 - structured output, prompt spec và abstention

Prompt trích acceptance criteria từ ticket cho QA, dùng Codex CLI `--output-schema schema.json` để ép JSON theo schema, kèm escape `cannot_extract` và `none`/`unknown` cho dữ liệu thiếu.

- `prompt.md`: nêu reader, purpose, length (description 5-40 từ, tối đa 10 tiêu chí), cách xử lý thiếu dữ liệu và lý do sau từng ràng buộc; không viết hoa gào lệnh
- `schema.json`: schema strict, `status` chỉ `ok` hoặc `cannot_extract`
- `inputs/01.md` ... `10.md`: 6 ticket có tiêu chí, 4 ticket không có (gồm 1 ca chèn lệnh); nhãn ở `labels.json`
- `outputs/01.json` ... `10.json`: output thật của gpt-5.6-luna effort low, chạy bằng `--output-schema`
- `check.py`: kiểm schema, range (description 5-40 từ, tối đa 10 tiêu chí), luật (id liên tiếp, `source_quote` khớp input, `given`/`when`/`then` cùng `none` hoặc cùng có, status khớp criteria), in accuracy và abstention; lỗi thì thoát mã 1
- `runs/low.jsonl`: log từng lần gọi (model, effort, thời điểm, hash prompt/schema, raw output)
- `results.md`: bảng kết quả; `negative-check.txt`: thử sửa output làm sai range/quote thì `check.py` báo lỗi và thoát mã 1
