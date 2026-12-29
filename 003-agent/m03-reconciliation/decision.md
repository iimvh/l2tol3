# Quyết định tích hợp - write_file nên ask hay auto

- Người chịu trách nhiệm tích hợp: Lê Văn Hiền (integration owner, chạy trên nhánh main).
- Hai kết quả mâu thuẫn:
  - `worker-a.md`: giữ `write_file` ở `ask`, dẫn chứng `permissions.json:13`, `hooks.py:26-30`, `hooks.py:42-45`.
  - `worker-b.md`: đổi `write_file` sang `auto` để giảm ma sát, dẫn chứng `permissions.json:4`, `permissions.json:13`, `hooks.py:26-30`, `hooks.py:42-46`.
- Loại mâu thuẫn: semantic (cùng đọc đúng file nhưng chọn đánh đổi khác nhau giữa an toàn và tốc độ).
- Bằng chứng quyết định:
  - `003-agent/a06-guardrails/logs/hook-checks.txt`: `write_file calc.py` ở mode execute trả `ask / needs_human_approval`; `pre_tool_use` mới là lớp chặn cuối, không phải prompt.
  - `003-agent/a06-guardrails/logs/write-without-approval.jsonl`: khi không truyền `--approve write_file`, model gọi `write_file` 4 lần, cả 4 lần bị chặn `needs_human_approval`, `calc.py` không đổi.
  - `003-agent/a01-agent-loop/logs/normal-run.jsonl`: khi có `--approve write_file`, việc ghi `calc.py` chạy và 3 test pass.
  - `003-agent/a03-agent-evaluation/results.md`: các trial chạy với `--approve write_file` vẫn đạt capability ở nhiều task, nên giữ `ask` không phá luồng eval.
- Quyết định cuối: giữ `write_file` ở `ask` (phương án worker A), không đổi sang `auto`. Lý do: đề xuất của worker B giảm ma sát nhưng bỏ lớp duyệt cuối cho hành động ghi file; bằng chứng A06 cho thấy khi thiếu duyệt thì không có file nào bị ghi, còn khi có duyệt (A01) agent vẫn hoàn thành việc. Ghi nhận đề xuất của worker B làm ghi chú cải tiến sau: có thể thêm cờ `--approve-once` theo từng lần gọi thay vì duyệt cả phiên.
