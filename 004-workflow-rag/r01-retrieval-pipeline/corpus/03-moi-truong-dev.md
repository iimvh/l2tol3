---
title: Môi trường phát triển và quy ước code
owner: Engineering
updated: 2026-12-12
---

## Cài đặt môi trường

Máy phát triển cần Python 3.12, Node 20 và Docker Desktop. Mã nguồn nằm trong GitHub org của công ty; bạn clone repo bằng SSH sau khi đã thêm khóa SSH vào tài khoản GitHub. Sau khi clone, chạy lệnh make dev để dựng môi trường local; lệnh này tạo virtualenv, cài dependency và khởi động các container cần thiết. Không commit file .env hoặc khóa bí mật lên repository.

## Quy ước branch và commit

Đặt tên branch theo dạng feat/<mô-tả-ngắn> cho tính năng mới, fix/<mô-tả-ngắn> cho sửa lỗi và chore/<mô-tả-ngắn> cho việc phụ. Mỗi commit nên gọn, message ở thể mệnh lệnh và nêu rõ thay đổi. Không push trực tiếp lên main; mọi thay đổi phải đi qua pull request và cần ít nhất một người review chấp thuận trước khi merge. Người review kiểm tra cả test đi kèm, không chỉ đọc mô tả.

## Kiểm thử và CI

Dự án dùng pytest cho unit test và integration test. Pull request phải có test mới hoặc cập nhật test cũ khi thay đổi hành vi; coverage của phần code thay đổi tối thiểu 80%. CI chạy tự động trên mọi pull request và phải xanh trước khi merge. Trước khi phát hành, chạy bộ kiểm thử end-to-end trên môi trường staging; nếu có test fail thì không được tạo tag phát hành.
