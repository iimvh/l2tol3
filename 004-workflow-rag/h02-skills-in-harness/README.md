# H02 - Running skills inside a harness

Thư mục host tạm `.agents/skills/testcase-writer` (copy từ `001-prompt-and-skill/skills/testcase-writer`) được Codex CLI 0.180.0 dùng để thử ba tầng nạp skill: metadata tên và đường dẫn do harness chèn, model chọn skill theo mô tả, rồi nạp `SKILL.md` và file phụ khi chạy.

- `logs/prompt-input-skills.txt`: `codex debug prompt-input` cho thấy harness chèn metadata skill vào prompt, chỉ có tên `testcase-writer` và đường dẫn `r7/testcase-writer/SKILL.md`, chưa có nội dung.
- `logs/skill-run-trace.txt` và `logs/skill-run-events.jsonl`: khi prompt nhờ viết test case cho `story.md`, model tự đọc `SKILL.md`, schema và chạy `validate_cases.py` ra `OK 3 case, phu 3/3 AC`, rồi `render_cases.py` ghi `out/cases.md`. Output trong `out/cases.json`, `out/cases.md`, `story.md`.
- `logs/unrelated-run-trace.txt` và `logs/unrelated-run-events.jsonl`: prompt tính `2 + 2`, model trả `2 + 2 = 4.` và không gọi tool skill nào.
- Lần đọc đầu model đoán sai đường dẫn `C:/Users/hac/.agents/skills/...` nên lỗi, sau đó đọc đúng file trong `.agents/skills` của host; lần chạy skill dùng 131.389 input token (có 121.406 token cache) và 1.558 output token.
