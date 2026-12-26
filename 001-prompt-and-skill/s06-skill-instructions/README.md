# S06 - Skill instructions: workflows & feedback loops

SKILL.md của skill `testcase-writer` có 7 bước theo thứ tự, điểm quyết định và vòng validate có giới hạn.

- `../skills/testcase-writer/SKILL.md`: quy trình 7 bước; thiếu input hoặc không có tiêu chí thì hỏi lại; validator lỗi thì sửa `out/cases.json` rồi chạy lại, tối đa 2 lần sửa (tổng 3 lần chạy), hết lượt thì dừng và báo lỗi; validator OK mới render
- `run-log.txt`: log rút gọn một lần chạy thật bằng gpt-5.6-luna (effort low), bỏ banner CLI và hook
- `story.md`: requirement dùng trong lần chạy
- `before-cases.json`: file đầu vào có `TC-2` sai `type` là `regression` và thiếu `AC-3`
- `after-cases.json`, `cases.md`: file sau khi sửa và bảng render ra
- `prompt.txt`: câu lệnh đã chạy

Lần chạy đi qua bước 4, 5, 6 của SKILL.md: validator lần đầu trả `FAIL 2 loi`, agent sửa `TC-2` và thêm `TC-3`, validator lần hai trả `OK 3 case, phu 3/3 AC`, rồi `render_cases.py` ghi `out/cases.md`.
