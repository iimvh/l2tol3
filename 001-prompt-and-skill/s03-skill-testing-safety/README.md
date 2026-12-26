# S03 - Skill testing & safety

Kiểm tra skill `testcase-writer` trước và sau khi có skill, thêm ca an toàn và ca không nên kích hoạt.

- `cases.md`: 8 ca O01 đến O08, gồm 4 ca tạo hoặc sửa test case, 2 ca thiếu input và 2 ca không nên kích hoạt
- `results.md`: bảng điểm từng ca, trước và sau khi có skill
- `runs/base.jsonl`, `runs/skill.jsonl`: kết quả từng ca, gồm trigger và các check đạt
- `../s04-description-trigger/prompts.md`: bộ 24 câu trigger, kết quả precision/recall ở S04
- `../skills/testcase-writer/`: skill dùng để chạy bản skill

Chạy gpt-5.6-luna (effort low) qua Codex CLI: bản không có skill đạt 9/24 check (37.5%), bản có skill đạt 24/24 (100%). Ở ca O05, bản base tự bịa 12 test case còn bản skill hỏi lại; ca O03 bản skill sửa thiếu AC-3 rồi validate và render bảng. Trên bộ 24 câu trigger ở S04, bản skill có precision 12/12 và recall 12/12.

Script và thư viện đi kèm chưa có đồng đội nào review nên ô tự kiểm đó để trống.
