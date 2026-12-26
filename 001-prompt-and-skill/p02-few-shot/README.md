# P02 - Few-shot examples

Phân loại bug report thành JSON gồm 5 trường: area, severity, needs_info, priority, next_action.

- `prompt_v1.md`: bản zero-shot, chỉ mô tả các trường
- `prompt_v2.md`: thêm 5 ví dụ trong thẻ `<example>`, output mẫu đúng hệt định dạng cần nhận
- `holdout/bug-01.md` ... `bug-20.md`: 20 bug report cố định, label trong `holdout/labels.json`
- `runs/v1.jsonl`, `runs/v2.jsonl`: output thật từng case
- `results.md`: bảng so sánh hai phiên bản

Holdout sha256: `f904ea098bd035b6ecd7f506ffaf1faf3ca1a411c9051432782d18f4815b1f3d`.

Chạy gpt-5.6-luna (effort low) qua Codex CLI: v1 đúng 12/20 (60%), v2 đúng 19/20 (95%), cả hai đều 20/20 JSON đúng định dạng.
