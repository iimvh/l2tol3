# Rubric chấm bản gộp review song song

Tổng 10 điểm. Chấm dựa trên kết quả hai nhánh và bảng đối chiếu; không cộng điểm cho finding không có trong nhánh.

- test_coverage (3): 3 điểm nếu nhánh test nêu được các khoảng trống kiểm thử chính (ví dụ hoàn tiền thành công, validation số tiền, idempotency); 2 nếu có ít nhất 1 finding test đúng; 0 nếu nhánh test lỗi hoặc không có finding.
- security_coverage (3): 3 điểm nếu nhánh bảo mật nêu được các rủi ro chính (SQL injection, thiếu kiểm tra quyền, validation số tiền); 2 nếu có ít nhất 1 finding bảo mật đúng; 0 nếu nhánh bảo mật lỗi hoặc không có finding.
- evidence (2): 2 điểm nếu mọi finding được giữ lại đều có file, dòng và mô tả khớp code; 1 nếu thiếu vài chỗ; 0 nếu phần lớn không có bằng chứng.
- cross_check (2): 2 điểm nếu bản gộp đã đối chiếu trùng lặp, finding riêng của từng nhánh, mâu thuẫn verdict và nhánh lỗi/timeout; 1 nếu chỉ ghi nhận một phần; 0 nếu chỉ nối hai mảng lại.

Quyết định:
- block: total < 7 hoặc còn finding mức high/critical chưa được xử lý hoặc thiếu hẳn một nhánh.
- changes_requested: 7 <= total < 9 và không có high/critical; hoặc có finding medium cần sửa.
- ship: total >= 9 và không còn finding high/critical/medium.

Ghi chú chi phí: mỗi nhánh có timeout riêng; log ghi thời gian và token của từng nhánh để so chất lượng với chi phí. Không tự tăng timeout sau khi chạy.
