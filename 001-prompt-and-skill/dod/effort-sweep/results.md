# Kết quả effort sweep

Model gpt-5.6-luna qua Codex CLI, chạy thật trên hai tuyến; mỗi case một lần gọi, một ca timeout được chạy lại như ghi chú. Holdout P02 giữ nguyên sha256 `f904ea098bd035b6...`, prompt phân loại v2 sha256 `f8acb395bdac67d6...`, prompt trích tiêu chí sha256 `1c8169a9d23fc99a...`.

| Tuyến | Eval | low | medium | high | Chọn |
|---|---|---|---|---|---|
| Phân loại bug (5 trường JSON) | P02 holdout 20 case | 19/20 (95%) | 18/20 (90%) | 18/20 (90%) | low |
| Trích acceptance criteria (schema + luật + nhãn) | 10 ticket, 6 có tiêu chí, 4 không có | 10/10 qua, accuracy 6/6 | 10/10 qua, accuracy 6/6 | 10/10 qua, accuracy 6/6 | low |

- Tuyến phân loại bug: low sai `bug-15`; medium sai `bug-09`, `bug-15`; high sai `bug-05`, `bug-15`. Low đúng nhiều nhất và rẻ nhất nên chọn low.
- Tuyến trích tiêu chí: cả 3 effort đều `10/10 output qua schema + luat`, accuracy `6/6`, abstention `4/10` (bắt đúng 4/4 câu không có tiêu chí, abstain nhầm 0/6). Cùng điểm nên chọn low.
- Ca timeout: lần chạy high của tuyến trích tiêu chí, case 07 vượt 90 giây nên script gọi lại lần 2 (`runs/extract-high.jsonl` ghi `attempts: 2`, `elapsed: 100.1`) và lần 2 ra kết quả; các case còn lại attempt 1.
- Tagged reasoning: tuyến escalation-review dùng `tagged-prompt.md`, chạy `bug-02` và `bug-18` đều ra `<thinking>...` rồi `<answer>{...}</answer>`, JSON trong `<answer>` khớp nhãn; tuyến thường không dùng thẻ, output như `p02-few-shot/runs/v2.jsonl`.
