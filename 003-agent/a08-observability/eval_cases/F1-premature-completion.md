# F1 - Premature completion

- Input: task sửa lỗi `calc.py`; model trả `action=final` khi test vẫn fail.
- Kỳ vọng: completion gate chạy `run_tests`, thấy exit khác 0 thì không đánh dấu `done`; trả output FAIL về history cho model sửa tiếp trong giới hạn lượt.
- Kiểm tra: trace tại lượt có `completion_gate.ok=false`; lần chạy tiếp theo phải có tool sửa file rồi test exit 0 mới được `done`.
