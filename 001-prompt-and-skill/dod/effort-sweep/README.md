# DoD PE 07/08 - effort sweep và tagged reasoning

Chọn mức reasoning theo tuyến bằng cách chạy thật gpt-5.6-luna ở effort low, medium, high trên hai bộ eval cố định. Tuyến phân loại bug dùng `p02-few-shot/holdout` 20 case; tuyến trích tiêu chí dùng 10 ticket ở `dod/structured-output/`.

- `results.md`: bảng điểm từng effort, quyết định chọn effort, và lưu ý ca timeout/lần chạy lại
- `runs/triage-medium.jsonl`, `runs/triage-high.jsonl`: raw output và điểm từng case của tuyến phân loại bug; bản low là `p02-few-shot/runs/v2.jsonl`
- `runs/extract-medium.jsonl`, `runs/extract-high.jsonl`: output, hash prompt/schema và thời điểm từng lần gọi của tuyến trích tiêu chí; bản low là `dod/structured-output/runs/low.jsonl`
- `tagged-prompt.md`: prompt riêng cho tuyến escalation-review, bắt ghi căn cứ trong `<thinking>` rồi JSON trong `<answer>`
- `tagged/bug-02.txt`, `tagged/bug-18.txt`: output thật của hai bug critical; cả hai có đủ cặp thẻ và JSON trong `<answer>` khớp nhãn
- Tuyến phân loại thường trả JSON trần, không dùng thẻ; chỉ tuyến escalation-review mới dùng `<thinking>/<answer>` để người trực đọc được lý do

Chạy lại: `python .tmp/dod-work/run_triage.py <medium|high>` và `python .tmp/dod-work/run_extract.py <effort>` (script nằm trong `.tmp`, không commit).
