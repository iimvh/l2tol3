---
name: testcase-writer
description: Viết acceptance test case từ user story, ticket hoặc danh sách acceptance criteria thành JSON đúng schema và bảng Markdown có phủ đủ từng AC. Dùng khi cần tạo mới hoặc kiểm tra, duyệt bộ test case hiện có (ví dụ out/cases.json) xem đã phủ hết acceptance criteria chưa. Không dùng khi muốn viết hoặc chạy code kiểm thử tự động (unit test, pytest, Playwright, Selenium) hay giải thích lý thuyết kiểm thử.
metadata:
  owner: iimvh
  version: 1.2.0
---

# Viết acceptance test case

Biến user story hoặc requirement thành bộ test case JSON đúng schema, kiểm bằng `scripts/validate_cases.py`, rồi render bảng Markdown bằng `scripts/render_cases.py`. Các đường dẫn script tính từ thư mục chứa SKILL.md này.

## Quy trình mặc định

1. Xác định input: file requirement người dùng đưa, hoặc nội dung họ dán. Nếu không có requirement hoặc không đọc được file, hỏi lại. Không tự bịa requirement, endpoint hay field name.
2. Đọc requirement và liệt kê các acceptance criterion (`AC-1`, `AC-2`, ...). Nếu requirement không có tiêu chí nào rõ ràng, hỏi lại thay vì tự suy.
3. Draft file `out/cases.json` theo `assets/cases.schema.json`. Mỗi case có đúng 6 trường: `id` (`TC-1`, `TC-2`, ... liên tiếp), `ac` (mảng mã AC mà case phủ), `title`, `type` (`happy`, `negative` hoặc `edge`), `steps` (mảng bước, ít nhất 1), `expected`. Mọi AC phải được ít nhất một case phủ.
4. Chạy validator, truyền danh sách AC cần phủ:

   ```bash
   python scripts/validate_cases.py out/cases.json AC-1,AC-2,AC-3
   ```

5. Nếu validator in lỗi: sửa đúng lỗi rồi chạy lại, tối đa 2 lần sửa (tổng tối đa 3 lần chạy validator). Hết lượt mà vẫn lỗi thì dừng, báo nguyên văn lỗi cho người dùng. Không bịa thêm requirement để cho đủ AC.
6. Khi validator báo OK, render bảng:

   ```bash
   python scripts/render_cases.py out/cases.json out/cases.md
   ```

7. Trả lời ngắn gọn: số case, AC đã phủ, đường dẫn `out/cases.json` và `out/cases.md`, lỗi nào đã gặp và sửa gì. Không viết thêm test case ngoài file đã validate.

## Quy tắc

- `scripts/validate_cases.py` và `scripts/render_cases.py` là script cố định: luôn chạy script, không sửa script, không tự viết tay bảng Markdown hay tự đoán kết quả validate.
- Chỉ ghi file trong thư mục làm việc hiện tại (`out/`). Không gọi mạng, không đọc file ngoài requirement và thư mục skill.
- `render_cases.py` chỉ ghi được `out/cases.md`; truyền đường dẫn khác sẽ bị từ chối.
- Validator báo lỗi thì sửa file `out/cases.json`, không sửa input requirement.
