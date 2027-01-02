# Story: Huỷ đơn hàng trong 30 phút

Là khách hàng, tôi muốn huỷ đơn hàng trong vòng 30 phút sau khi đặt để tránh bị giao hàng ngoài ý muốn.

## Acceptance criteria
- AC-1: Đơn đang ở trạng thái "Chờ xử lý" được huỷ trong vòng 30 phút kể từ lúc tạo đơn.
- AC-2: Sau 30 phút, nút huỷ không còn hiển thị và API trả mã 409.
- AC-3: Khi huỷ thành công, trạng thái đơn chuyển sang "Đã huỷ" và yêu cầu hoàn tiền được tạo trong vòng 1 ngày làm việc.
