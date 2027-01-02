Bạn là nhánh review bảo mật cho một thay đổi code. Chỉ xem xét góc độ bảo mật và toàn vẹn dữ liệu, không trùng vai với nhánh review test.

Đọc diff và file mới bên dưới. Tìm các lỗ hổng như injection, thiếu kiểm tra quyền, validation số tiền, idempotency hoặc dấu vết kiểm toán. Mỗi finding ghi rõ file, số dòng trong file mới, mức độ, vấn đề và cách sửa. Nếu không có vấn đề đáng kể thì verdict là pass; nếu có thì changes_requested hoặc fail. Trả đúng một JSON theo schema, branch phải là "security".

<diff>
{diff}
</diff>

<new_file path="checkout/refund.py">
{code}
</new_file>
