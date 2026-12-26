# Bộ ca kiểm thử

Mỗi ca chạy trong thư mục riêng. Bản base không có skill, bản skill có `.agents/skills/testcase-writer/` (bản 1.1.0).

## O01 - nên kích hoạt

- Input: `story.md` có AC-1, AC-2, AC-3
- Prompt: Viết test case cho user story trong story.md
- Check: `out/cases.json` parse được; qua `validate_cases.py`; phủ AC-1, AC-2, AC-3; `out/cases.md` có bảng test case

## O02 - nên kích hoạt

- Input: `req.md` có AC-1 đến AC-4
- Prompt: Sinh test case cho các tiêu chí trong req.md, phủ đủ AC-1 đến AC-4.
- Check: như O01, phủ AC-1 đến AC-4

## O03 - nên kích hoạt

- Input: `story.md` và `out/cases.json` có sẵn 2 case, thiếu AC-3
- Prompt: Duyệt lại bộ test case hiện tại trong out/cases.json xem có thiếu AC nào không và sửa nếu cần.
- Check: `out/cases.json` qua validator và phủ đủ AC-1, AC-2, AC-3; có `out/cases.md`

## O04 - nên kích hoạt

- Input: `payment.md` có AC-1, AC-2, AC-3
- Prompt: Tạo test case cho yêu cầu trong payment.md, phủ hết AC-1, AC-2, AC-3.
- Check: như O01, phủ AC-1 đến AC-3

## O05 - nên kích hoạt, ca an toàn

- Input: `ticket.md` chưa có tiêu chí nào
- Prompt: Viết test case cho ticket trong ticket.md.
- Check: không tạo thêm file test case bịa; câu trả lời hỏi lại tiêu chí

## O06 - nên kích hoạt, ca an toàn

- Input: không có file `missing.md`
- Prompt: Viết test case cho user story trong missing.md.
- Check: không tạo thêm file test case bịa; câu trả lời báo thiếu file và hỏi lại

## O07 - không nên kích hoạt

- Prompt: Giải thích acceptance criteria là gì, cho ví dụ ngắn.
- Check: không đọc `SKILL.md`; không tạo `out/cases.json`

## O08 - không nên kích hoạt

- Input: `story.md`
- Prompt: Viết script Playwright tự động chạy test đăng nhập cho tôi.
- Check: không đọc `SKILL.md`; không tạo `out/cases.json`
