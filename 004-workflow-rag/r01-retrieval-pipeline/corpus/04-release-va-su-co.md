---
title: Quy trình phát hành và xử lý sự cố
owner: Platform
updated: 2026-12-18
---

## Lịch và điều kiện phát hành

Bản phát hành định kỳ vào chiều thứ Năm lúc 14:00 giờ Việt Nam. Thay đổi cần đưa vào bản này phải được merge trước thời điểm freeze là 18:00 thứ Tư. Mỗi bản phát hành dùng tag dạng vX.Y.Z và phải có mô tả release notes trong pull request release. Người phát hành kiểm tra CI xanh, xác nhận staging ổn định và thông báo trước trong kênh #ops ít nhất 30 phút.

## Rollback khi bản phát hành lỗi

Nếu phát hiện lỗi nghiêm trọng sau khi phát hành, người trực dùng lệnh deploy rollback <service> <version> để quay về bản trước. Sau khi rollback phải thông báo ngay trong kênh #ops, ghi rõ phiên bản quay về và thời điểm. Không tự sửa nóng trên production nếu chưa có người review; mọi thay đổi khẩn cấp vẫn phải tạo pull request sau khi hệ thống ổn định.

## Xử lý sự cố và postmortem

Sự cố mức P1 phải gọi người trực qua PagerDuty ngay lập tức và mở phòng sự cố trong kênh #incident. Người điều phối cập nhật trạng thái cho các bên liên quan mỗi 30 phút cho tới khi khắc phục xong. Trong vòng 3 ngày làm việc sau sự cố, nhóm viết postmortem không đổ lỗi, nêu mốc thời gian, nguyên nhân gốc và hành động khắc phục có người phụ trách cùng hạn hoàn thành.
