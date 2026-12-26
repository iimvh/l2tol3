# Kết quả so sánh

Holdout: 20 bug report cố định, sha256 `f904ea098bd035b6ecd7f506ffaf1faf3ca1a411c9051432782d18f4815b1f3d`. Model: gpt-5.6-luna, effort low, gọi từng case độc lập qua Codex CLI.

| | v1 zero-shot | v2 5 ví dụ |
|---|---|---|
| JSON đúng định dạng | 20/20 (100%) | 20/20 (100%) |
| Đúng cả 5 trường | 12/20 (60%) | 19/20 (95%) |
| area | 19/20 (95%) | 20/20 (100%) |
| severity | 19/20 (95%) | 19/20 (95%) |
| needs_info | 16/20 (80%) | 20/20 (100%) |
| priority | 17/20 (85%) | 19/20 (95%) |
| next_action | 16/20 (80%) | 20/20 (100%) |

v2 còn sai 1 case: `bug-15` (giỏ hàng mất món khi F5, lâu lâu mới bị) bị xếp `critical`/`P1` thay vì `medium`/`P2`.
