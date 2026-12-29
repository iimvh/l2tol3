# O01 - Routing & worker orchestration

Điều phối viên chia việc cho worker có ngữ cảnh riêng rồi tổng hợp. Code ở `../orchestrator/orchestrator.py`; giới hạn cứng `MAX_WORKERS = 3` trong code.

- `logs/routing-baseline.txt`: thử routing đơn giản trước; 3 câu đơn miền đi thẳng 1 worker (log-worker/config-worker/change-worker), câu điều tra nhiều miền không route được nên chuyển sang orchestrator_workers.
- `plan.json`: kế hoạch thật do lead `gpt-5.6-luna` effort low lập, pattern `orchestrator_workers`, 3 worker `ci`, `retry`, `deploy` kèm brief riêng.
- `workers/worker-ci.md`, `worker-retry.md`, `worker-deploy.md`: kết quả thật của 3 worker (mỗi worker 1 attempt, token lượt 900/551/585 theo log).
- `synthesis.md`: bản tổng hợp có dẫn nguồn `[ci]`, `[retry]`, `[deploy]`; `logs/orchestrate.jsonl`: trace đầy đủ gồm route_check, plan, worker_done, workers_summary, synthesis, evaluation.
- `../orchestrator/retry_budget.py`: ngân sách fan-out/call/token/time dùng trong lần chạy; `../orchestrator/demo/`: 3 file sự cố pay-204.
