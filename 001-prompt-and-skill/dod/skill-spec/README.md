# S01 - Kiểm skill theo spec

Kiểm `skills/testcase-writer/` bằng script thật, không chỉ mô tả.

- `check_spec.py`: đọc frontmatter `SKILL.md`, kiểm có `name` và `description`, `name` khớp regex chữ thường số và dấu gạch ngang, tối đa 64 ký tự, trùng tên thư mục; `description` khác rỗng, tối đa 1024 ký tự; có `metadata`
- `result.txt`: kết quả chạy trên skill thật, thoát mã 0
- `negative.txt`: copy skill sang thư mục `wrong-folder`, script báo `FAIL: name 'testcase-writer' khac ten thu muc 'wrong-folder'` và thoát mã 1

Kết quả thật: thư mục `testcase-writer`, `name: 'testcase-writer'` khớp thư mục và regex, dài 15 ký tự; `description` 402/1024 ký tự, còn 622 ký tự.

Chạy lại: `python 001-prompt-and-skill/dod/skill-spec/check_spec.py`.
