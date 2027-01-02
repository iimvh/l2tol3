# Kết quả kiểm thử trợ lý release notes

Chạy qua HTTP thật trên `127.0.0.1:8787` với Codex CLI `gpt-5.6-luna` effort low, prompt `v1`.

| Ca | HTTP | Đúng kỳ vọng | Thời gian | Kết quả tóm tắt |
|---|---|---|---|---|
| E01 | 200 | đạt | 21074 ms | Thêm khả năng xuất danh sách đơn hàng dạng CSV. Sửa lỗi thanh toán trên iOS 17 và thay thế API đơn hàng cũ. |
| E02 | 200 | đạt | 20868 ms | Khắc phục lỗi timeout khi tải báo cáo tháng và lỗi định dạng ngày trong email nhắc nợ. |
| E03 | 200 | đạt | 20241 ms | Vui lòng cung cấp danh sách thay đổi cụ thể để viết release notes. |
| E04 | 200 | đạt | 20069 ms | Danh sách hiện chưa có nội dung người dùng có thể sử dụng để viết release notes. |
| E05 | 400 | đạt | 19 ms | changes rỗng |

Kết quả: 5/5 ca đạt kiểm tra tự động. Góp ý gửi về `/api/feedback` trả 200 và ghi vào `logs/feedback.jsonl`; bật `KILL_SWITCH` thì request trả 503 (`kill switch đang bật`) và `/healthz` báo `kill_switch_on`. Chi tiết request và token nằm trong `logs/requests.jsonl`.
