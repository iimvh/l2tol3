# Phân loại lỗi gặp trong trace thật

| Mã | Loại lỗi | Trace | Số lần | Loop xử lý | Ca đánh giá |
|---|---|---|---|---|---|
| F1 | Premature completion (final khi test còn fail) | `traces/premature-completion.jsonl` | 1 gate fail ở lượt 5 | Completion gate chạy test, trả FAIL về history, tiếp tục tới khi đạt hoặc hết lượt | `eval_cases/F1-premature-completion.md` |
| F2 | Budget exhaustion (hết lượt) | `traces/max-turns.jsonl` | 1 lần dừng ở lượt 3 | Trả `status=stopped`, `stop_reason=max_turns`, không coi là thành công | `eval_cases/F2-budget-exhausted.md` |
| F3 | Permission denial / thiếu người duyệt | `traces/write-needs-approval.jsonl` | 4 lần gọi `write_file` bị chặn | Tool không chạy, ghi `tool_blocked`, file không đổi | `eval_cases/F3-approval-denied.md` |
| F4 | Sai tham số tool (đường dẫn không tồn tại) | `traces/wrong-path-tool-error.jsonl` | 1 lần `read_file` ok=false | Trả lỗi rõ cho model, model tự `list_files` rồi đọc lại đúng file | `eval_cases/F4-wrong-tool-argument.md` |
| F5 | Loop không tiến triển | `traces/no-progress.jsonl` | 1 lần dừng ở lượt 3 | Đếm hash(tool, args), lặp tới ngưỡng thì dừng `no_progress` | `eval_cases/F5-no-progress.md` |
| F6 | Model từ chối | `traces/refusal.jsonl` | 1 lần ở lượt 1 | Dừng `refusal`, không tự retry, giữ câu trả lời để người xem | `eval_cases/F6-refusal.md` |
