# Brief - worker tests (branch `m01-tests`)

- Mục tiêu: viết test pytest cho `003-agent/agent/hooks.py`, `003-agent/agent/permissions.json` và `003-agent/orchestrator/retry_budget.py`.
- Phạm vi: tạo file `003-agent/m01-multiplexing/workers/tests/test_agent_guard.py`. Không sửa file khác.
- Input: đọc 3 file trên trong worktree của nhánh `m01-tests`.
- Tool: Codex CLI read-only; worker chỉ trả nội dung file.
- Output: đúng nội dung file Python, không giải thích thêm.
- Ngân sách: 1 phiên, `gpt-5.6-luna` effort low, tối đa 180 giây.
- Điều kiện dừng: file test có các ca chặn `rm -rf`, chặn ghi ở mode plan, phân biệt lỗi transient/permanent và `run_budgeted` trả `budget_exhausted`.
