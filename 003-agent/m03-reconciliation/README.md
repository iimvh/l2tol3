# M03 - Result reconciliation

Hai worker được giao cùng câu hỏi về `write_file` trong `003-agent/agent/permissions.json` nhưng theo hai góc nhìn ngược nhau, chạy thật bằng `gpt-5.6-luna` effort low.

- `brief-worker-a.md`, `brief-worker-b.md`: brief cho hai góc nhìn an toàn và tốc độ.
- `worker-a.md`: kết quả thật, giữ `write_file` ở `ask`, dẫn chứng `permissions.json:13`, `hooks.py:26-30`, `hooks.py:42-45`.
- `worker-b.md`: kết quả thật, đề xuất đổi sang `auto`, dẫn chứng `permissions.json:4`, `permissions.json:13`, `hooks.py:42-46`.
- `decision.md`: integration owner Lê Văn Hiền chốt giữ `ask`, dùng bằng chứng từ log A06 (`4` lần `write_file` bị chặn khi thiếu duyệt, `calc.py` không đổi) và A01 (có `--approve write_file` thì sửa được, 3 test pass), ghi rõ lý do và ghi chú đề xuất của worker B.
- `logs/workers.jsonl`: metadata hai lần chạy (model, effort, thời gian, prompt sha256).
