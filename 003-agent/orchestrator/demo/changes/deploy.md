# Thay đổi deploy 2026-12-27

- Commit 8f3c2a1: chỉnh `config/retry.json` cho môi trường staging, đặt `max_retries` từ 5 thành 0.
- Không đổi code xử lý timeout ở `services/payments`.
- Người duyệt: on-call payments.
- Ghi chú: thay đổi cấu hình được áp trước khi chạy job CI pay-204.
