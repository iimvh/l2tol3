# R02 - Groundedness evaluation

`questions.json` có 13 câu hỏi tiếng Việt cho corpus onboarding của R01: 9 câu có đáp án kèm đoạn nhãn và 4 câu không có thông tin trong tài liệu. `eval.py` chạy từng câu qua pipeline R01, tính recall@1/3/5 trên đoạn nhãn, rồi gọi model chấm theo `prompts/judge.md` và `schemas/judge.schema.json` với các cờ faithful, citation_valid, abstained.

Chạy lại: `python eval.py` (cần Codex CLI; script retry tối đa 3 lần, timeout 180 giây mỗi lời gọi).

- `results.md`: 13 câu, 9 có đáp án, 4 không có đáp án; recall@1=1.0, recall@3=1.0, recall@5=1.0; faithful và citation hợp lệ 1.000 toàn bộ; 4/4 câu không có đáp án trả đúng `Không tìm thấy trong tài liệu.` và không trích dẫn.
- `results.json`: chi tiết từng câu, đoạn truy xuất, câu trả lời, điểm judge; `logs/answers.jsonl` và `logs/judge.jsonl` ghi thời gian, token, attempts của từng lời gọi.
- Lần chạy cuối không có lời gọi nào phải retry; điểm 1.0 trên bộ 13 câu của corpus 18 đoạn nên chỉ coi là kiểm tra cơ bản, chưa phải benchmark khó.
