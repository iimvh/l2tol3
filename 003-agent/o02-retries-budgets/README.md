# O02 - Retries & budgets

Xử lý retry và ngân sách nằm ở `../orchestrator/retry_budget.py`: phân loại lỗi transient (429, 529, 5xx, timeout) và permanent (400, 401/403, 404), backoff + jitter, tôn trọng `Retry-After`, circuit breaker, idempotency key và các chiều ngân sách call/token/time/fan-out.

- `logs/tool-failures.txt`: log chạy demo với tool lỗi; ca 429 rồi 503 thử lại tới lần 3 mới xong, giữ nguyên `idempotency_key=order-5001`, chỉ 1 tác dụng phụ; ca 400 dừng ngay lần 1, không retry.
- `logs/tool-failures.txt`: ca 503 liên tục làm circuit breaker mở sau 3 lần (`breaker_state=open`), lần gọi kế tiếp bị chặn `circuit_open` với 0 lần gọi fn.
- `logs/tool-failures.txt`: `run_budgeted` với `max_calls=2` trên 4 bước dừng ở bước 2, trả `status=budget_exhausted` kèm `best_so_far` (`score=0.6`, `ket-qua-2`).
- `logs/retry-budget.jsonl`: bản ghi JSONL đầy đủ của cùng lần chạy.
