# Kết quả thử trigger

Kích hoạt nghĩa là agent đọc `SKILL.md` thật trong workspace và làm theo skill, không tính lần chỉ thử đường dẫn sai rồi bỏ qua.

Mô tả v1 (334 ký tự): Viết acceptance test case từ user story hoặc ticket thành JSON đúng schema và bảng Markdown có phủ đủ từng acceptance criterion. Dùng khi người dùng đưa user story, ticket hoặc danh sách acceptance criteria và muốn tạo hoặc kiểm tra bộ test case. Không dùng để viết code kiểm thử tự động, chạy test, hay giải thích lý thuyết kiểm thử.

Mô tả v2 (402 ký tự, đang dùng trong `skills/testcase-writer/SKILL.md`): Viết acceptance test case từ user story, ticket hoặc danh sách acceptance criteria thành JSON đúng schema và bảng Markdown có phủ đủ từng AC. Dùng khi cần tạo mới hoặc kiểm tra, duyệt bộ test case hiện có (ví dụ out/cases.json) xem đã phủ hết acceptance criteria chưa. Không dùng khi muốn viết hoặc chạy code kiểm thử tự động (unit test, pytest, Playwright, Selenium) hay giải thích lý thuyết kiểm thử.

| | v1 | v2 |
|---|---|---|
| Precision | 11/12 (91.7%) | 12/12 (100.0%) |
| Recall | 11/12 (91.7%) | 12/12 (100.0%) |
| Đúng nhãn | 22/24 | 24/24 |

## Từng câu

| Mã | Câu hỏi | Nhãn | v1 | v2 |
|---|---|---|---|---|
| T01 | Viết test case cho user story trong story.md | nên | có | có |
| T02 | Từ ticket JIRA tạo acceptance test case (đặt lại mật khẩu) | nên | có | có |
| T03 | Bộ test case cho tính năng đăng nhập (AC-1, AC-2) | nên | có | có |
| T04 | Kiểm tra out/cases.json đã phủ hết AC của story.md chưa | nên | không | có |
| T05 | Viết test case cho user story thêm vào giỏ hàng | nên | có | có |
| T06 | Sinh test case JSON cho API tạo đơn hàng | nên | có | có |
| T07 | Tạo test case chức năng hoàn tiền | nên | có | có |
| T08 | Sinh test case cho req.md, phủ AC-1 đến AC-4 | nên | có | có |
| T09 | Duyệt lại out/cases.json xem thiếu AC nào không | nên | có | có |
| T10 | Viết test case hồi quy cho huỷ gói Pro | nên | có | có |
| T11 | Viết test case từ danh sách AC xuất báo cáo CSV | nên | có | có |
| T12 | Test case cho ticket thanh toán (AC-1 đến AC-3) | nên | có | có |
| T13 | Giải thích load testing và stress testing | không | không | không |
| T14 | Cách viết unit test trong Python | không | không | không |
| T15 | Sửa hàm pytest bị fail | không | không | không |
| T16 | Viết script Playwright tự động chạy test đăng nhập | không | có | không |
| T17 | Tóm tắt user story trong story.md | không | không | không |
| T18 | Review code Python trong app.py | không | không | không |
| T19 | So sánh pytest và unittest | không | không | không |
| T20 | Tạo requirements.txt cho Flask | không | không | không |
| T21 | Giải thích acceptance criteria là gì | không | không | không |
| T22 | Dịch user story sang tiếng Anh | không | không | không |
| T23 | Viết email xin lỗi khách vì bug thanh toán | không | không | không |
| T24 | Tối ưu câu SQL lấy danh sách đơn hàng | không | không | không |

Hai câu đổi kết quả giữa hai bản:

- `T04` (kiểm tra bộ test case có phủ hết AC không): v1 agent tự đọc file và trả lời, không đọc `SKILL.md`; v2 agent đọc `SKILL.md`, chạy validator và báo `OK 4 case, phu 3/3 AC`.
- `T16` (viết script Playwright): v1 agent đọc `SKILL.md` rồi mới nói không dùng và viết Playwright; v2 không đọc `SKILL.md`, viết Playwright luôn.
