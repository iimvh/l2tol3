# 24 câu hỏi thử trigger

## Nên kích hoạt (12)

- `T01` Viết test case cho user story trong story.md
- `T02` Từ ticket JIRA này hãy tạo acceptance test case giúp tôi: / Là khách hàng, tôi muốn đặt lại mật khẩu qua email để lấy lại tài khoản. / AC-1: Gửi email chứa link đặt lại khi email tồn tại. / AC-2: Link hết hạn sau 30 phút.
- `T03` Cần bộ test case cho tính năng đăng nhập. Tiêu chí chấp nhận: AC-1 đúng email và mật khẩu thì vào dashboard; AC-2 sai mật khẩu 5 lần thì khoá 15 phút.
- `T04` Kiểm tra giúp bộ test case trong out/cases.json xem đã phủ hết các acceptance criteria của story.md chưa.
- `T05` User story: Khách hàng thêm sản phẩm vào giỏ hàng. Acceptance criteria: AC-1 thêm được sản phẩm còn hàng; AC-2 không thêm được sản phẩm hết hàng; AC-3 tổng tiền cập nhật ngay. Viết test case giúp tôi.
- `T06` Có acceptance criteria cho API tạo đơn hàng: AC-1 trả 201 khi dữ liệu hợp lệ; AC-2 trả 400 khi thiếu customer_id; AC-3 không tạo trùng đơn khi gửi cùng request_id. Sinh test case JSON theo schema của skill.
- `T07` Tạo test case kiểm thử chức năng hoàn tiền từ user story sau: / Khách gửi yêu cầu hoàn tiền trong 7 ngày kể từ ngày thanh toán thì được hoàn 100%. / AC-1: Yêu cầu trong 7 ngày được chấp nhận. / AC-2: Yêu cầu quá 7 ngày bị từ chối.
- `T08` Sinh test case cho các tiêu chí trong file req.md, phủ đủ AC-1 đến AC-4.
- `T09` Duyệt lại bộ test case hiện tại trong out/cases.json xem có thiếu AC nào không và sửa nếu cần.
- `T10` Viết bộ test case hồi quy cho chức năng huỷ gói Pro, tiêu chí: AC-1 huỷ xong gói không tự gia hạn; AC-2 vẫn dùng được đến hết kỳ.
- `T11` Từ danh sách acceptance criteria sau, viết test case đầy đủ: / - AC-1: Người dùng xuất được báo cáo CSV. / - AC-2: File CSV có đủ dòng dữ liệu của tháng đã chọn.
- `T12` Tôi có ticket thanh toán với các AC sau, cần test case phủ hết: AC-1 thanh toán thẻ thành công; AC-2 thẻ bị từ chối báo lỗi rõ ràng; AC-3 không trừ tiền 2 lần.

## Không nên kích hoạt (12)

- `T13` Giải thích load testing là gì và khác gì stress testing.
- `T14` Cách viết unit test trong Python thế nào?
- `T15` Sửa giúp hàm pytest này bị fail: / def test_total(): /     assert add(2, 3) == 6
- `T16` Viết script Playwright tự động chạy test đăng nhập cho tôi.
- `T17` Tóm tắt user story trong story.md giúp tôi, khoảng 3 câu.
- `T18` Review code Python trong file app.py giúp tôi, tìm bug và chỗ khó đọc.
- `T19` So sánh pytest và unittest, cái nào nên dùng cho project nhỏ?
- `T20` Tạo file requirements.txt cho project Flask dùng SQLAlchemy và pytest.
- `T21` Giải thích acceptance criteria là gì, cho ví dụ ngắn.
- `T22` Dịch user story trong story.md sang tiếng Anh giúp tôi.
- `T23` Viết email xin lỗi khách hàng vì bug thanh toán kéo dài hai ngày.
- `T24` Tối ưu câu SQL lấy danh sách đơn hàng của khách trong 30 ngày gần nhất.
