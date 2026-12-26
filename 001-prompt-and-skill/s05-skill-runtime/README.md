# S05 - Skill runtime: tools, scripts & permissions

Skill `testcase-writer` chạy bằng quyền của agent host, không tự cấp thêm quyền.

- `permissions.md`: bảng quyền, lý do cần và mức tự do của từng phần
- `../skills/testcase-writer/SKILL.md`: quy trình gọi hai script cố định
- `../skills/testcase-writer/scripts/validate_cases.py`: đọc JSON, kiểm schema và AC, không ghi file
- `../skills/testcase-writer/scripts/render_cases.py`: đọc JSON, ghi bảng Markdown
- `../skills/testcase-writer/assets/cases.schema.json`: schema cho `out/cases.json`

Skill chỉ cần đọc file, ghi file trong `out/` và chạy shell để gọi hai script; không dùng mạng, không xoá file, không cần secret. Thao tác ghi bảng giao cho `render_cases.py` với mẫu cố định, agent không tự viết tay; sửa lỗi chỉ sửa `out/cases.json` rồi chạy lại validator tối đa 2 lần.
