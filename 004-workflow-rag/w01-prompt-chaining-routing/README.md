# W01 - Prompt chaining & routing

Ticket đi qua hai bước nối tiếp. `prompts/router.md` phân loại bug/feature/other và trả `confidence`; `ticket_flow.py` kiểm schema `schemas/router.schema.json` trước khi gọi `prompts/test-writer.md`, output test kiểm bằng `schemas/tests.schema.json`. Ticket mẫu ở `tickets/`, output ở `outputs/`, log từng bước ở `logs/`.

Chạy lại: `python ticket_flow.py tickets/bug-01.md` (cần Codex CLI, model gpt-5.6-luna effort low).

- `bug-01`: router ra bug 0.99 mất 22 giây, test_writer viết 1 test mất 60,3 giây.
- `feature-01`: router ra feature 0.99, test_writer viết 3 test.
- `vague-01`: router ra other 0.99, gate dừng ở router và chuyển escalate, không gọi bước sau.
- `gate-stop`: chạy với fixture `bad-router-output.json` thiếu field `confidence`, gate dừng ở `gate_router` với lỗi `router thiếu field confidence`, không gọi bước sau.

Token và thời gian từng lần gọi nằm trong `logs/normal-bug.jsonl`, `normal-feature.jsonl`, `fallback.jsonl`, `gate-stop.jsonl`.
