# W02 - Parallel & evaluator workflows

`review_flow.py` chạy hai nhánh review song song trên `sample/refund.py` và `sample/change.diff`: nhánh test dùng `prompts/test-review.md`, nhánh bảo mật dùng `prompts/security-review.md`, cả hai trả theo `schemas/branch.schema.json`. Sau đó `prompts/evaluator.md` đối chiếu hai kết quả, kiểm `schemas/evaluator.schema.json` rồi chấm theo `rubric.md`.

Chạy lại: `python review_flow.py --label normal --test-timeout 120 --security-timeout 120`, cần Codex CLI với gpt-5.6-luna effort low.

- `results/normal/merged.md`: test changes_requested 3 finding, bảo mật changes_requested 5 finding, gộp còn 8 finding, evaluator 9/10 và block, hai nhánh chạy tổng 49.173 ms.
- `results/timeout/merged.md`: chạy lại với `--test-timeout 1`, nhánh test bị kill sau 1.267 ms, nhánh bảo mật vẫn ra fail với 5 finding, evaluator 5/10 và block, ghi rõ nhánh thiếu là test.
- Gộp finding chỉ khi nội dung trùng nhau (Jaccard token từ 0.5); lần này không gộp cặp nào vì hai nhánh diễn đạt khác nhau. Log từng nhánh và đối chiếu ở `logs/normal.jsonl`, `logs/timeout.jsonl`.
