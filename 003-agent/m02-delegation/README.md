# M02 - Delegation contracts

Một bản giao việc đủ để worker tự làm và trả kết quả có bằng chứng cho vòng lặp agent ở `../agent/`.

- `brief.md`: có mục tiêu, phạm vi/ngoài phạm vi, input, tool được phép, định dạng output, ngân sách và điều kiện dừng.
- `result.md`: kết quả thật của worker chạy Codex CLI `gpt-5.6-luna` effort low read-only với nội dung `loop.py`, `hooks.py`, `permissions.json` đã đánh số dòng; worker trả 3 finding kèm `file:dòng` (`loop.py:274,262-264`, `loop.py:305-321`, `loop.py:256-280`) và xác nhận không sửa file.
- `logs/worker.jsonl`: metadata lần chạy (model, effort, prompt_sha256, attempts 1, elapsed 12890 ms, output 627 ký tự).
