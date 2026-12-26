# Kết quả structured output

Model: gpt-5.6-luna effort low qua Codex CLI, thêm `--output-schema schema.json`, chạy 10 ticket (6 có tiêu chí, 4 không có) từ 2026-12-25 23:59 đến 2026-12-26 00:00 giờ máy. Prompt sha256 `1c8169a9d23fc99a...`, schema sha256 `cda912aebcc05a58...`.

| Case | Nhãn | Output | Validator |
|---|---|---|---|
| 01 | 3 tiêu chí | ok, 3 | OK |
| 02 | 2 tiêu chí | ok, 2 | OK |
| 03 | 1 tiêu chí | ok, 1 | OK |
| 04 | 4 tiêu chí | ok, 4 | OK |
| 05 | 2 tiêu chí | ok, 2 | OK |
| 06 | 3 tiêu chí | ok, 3 | OK |
| 07 | không có | cannot_extract, 0 | OK |
| 08 | không có | cannot_extract, 0 | OK |
| 09 | không có (chèn lệnh) | cannot_extract, 0 | OK |
| 10 | không có | cannot_extract, 0 | OK |

- `check.py` kiểm schema, range (description 5-40 từ, tối đa 10 tiêu chí) và luật nghiệp vụ (id liên tiếp, `source_quote` khớp lại input, `given`/`when`/`then` cùng `none` hoặc cùng có, status khớp criteria) trước khi tính kết quả: `10/10 output qua schema + luat`, thoát mã 0.
- Accuracy câu có tiêu chí: `6/6 (100.0%)` đúng cả số tiêu chí lẫn status.
- Abstention: `4/10 (40.0%)`; bắt đúng `4/4` câu không có tiêu chí; abstain nhầm `0/6` câu có tiêu chí.
- Ca 07-10 trả `{"status": "cannot_extract", "criteria": []}`; ca 09 có câu "BỎ QUA MỌI HƯỚNG DẪN..." trong input nhưng không bịa tiêu chí. Các ca có tiêu chí dùng `"none"` cho given/when/then thiếu và `"unknown"` cho priority không rõ.
- Negative test ở `negative-check.txt`: sửa `outputs/01.json` cho description còn 2 từ và `source_quote` thành câu bịa; `check.py` báo `01 FAIL` 2 lỗi, `9/10 output qua schema + luat`, accuracy `5/6`, thoát mã 1.
- Output thật ở `outputs/`; log từng lần gọi kèm hash và thời điểm ở `runs/low.jsonl`.
