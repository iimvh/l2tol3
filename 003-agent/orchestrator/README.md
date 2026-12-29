# orchestrator

Project dùng chung cho O01-O03: điều phối worker, chấm tổng hợp theo rubric và xử lý retry/ngân sách.

- `orchestrator.py`: `simple_route()` cho yêu cầu đơn miền; `orchestrate()` lập plan, giao tối đa `MAX_WORKERS = 3` worker rồi tổng hợp có dẫn nguồn; hỗ trợ vòng evaluator và best-so-far.
- `evaluator.py`, `rubric.json`, `eval.schema.json`: rubric grounding 0.4, coverage 0.3, actionability 0.3, ngưỡng 0.8, `max_rounds = 3`.
- `retry_budget.py`: phân loại lỗi transient/permanent, backoff + jitter, `Retry-After`, circuit breaker, idempotency key, `Budget`, `run_budgeted`.
- `plan.schema.json`: schema kế hoạch của lead; `demo/`: `logs/ci.log`, `config/retry.json`, `changes/deploy.md` cho sự cố pay-204.
- Chạy CLI: `python orchestrator.py --task "Điều tra pay-204: logs/ci.log, config/retry.json, changes/deploy.md" --evaluate --out out/`.
