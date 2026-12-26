# Kết quả nạp skill ba tầng

Chạy Codex CLI 0.180 trong thư mục host có `.agents/skills/testcase-writer/` (bản sao của `skills/testcase-writer/`, cùng sha256 `f34e0ea318531f3b...` cho `SKILL.md`), input là `story.md`.

- **Tầng 1, metadata:** `codex debug prompt-input "Viết test case cho user story trong story.md"` sinh `<skills_instructions>`; mục của skill chỉ là `- testcase-writer: (file: r7/testcase-writer/SKILL.md)`, chỉ gồm tên và đường dẫn, không kèm description hay thân `SKILL.md` (`prompt-input-skills.txt`).
- **Tầng 2, thân `SKILL.md`:** `codex exec -m gpt-5.6-luna --effort low --json` ghi 23 sự kiện, 3 lệnh shell, 1 lần ghi file. Lệnh 1 đọc `SKILL.md` và `story.md`; output dài 3193 ký tự bắt đầu bằng frontmatter và toàn bộ thân hướng dẫn.
- **Tầng 3, file phụ:** sau khi chọn dùng skill, lệnh 2 mới đọc `assets/cases.schema.json`, `scripts/validate_cases.py`, `scripts/render_cases.py` (output 5077 ký tự); sau đó agent ghi `out/cases.json`, lệnh 3 chạy validator và renderer.
- **Kết quả chạy:** `validate_cases.py` in `OK 2 case, phu 3/3 AC`; `render_cases.py` in `da ghi out\cases.md 2 case`; câu trả lời cuối ở `answer.txt`. Usage ở `turn.completed`: input 73333 token, cached input 65425 token, output 1362 token, reasoning 104 token.
- **Kích thước `SKILL.md`:** 37 dòng, 2857 byte trên đĩa, 401 từ; `description` 402 ký tự. Ngưỡng khuyến nghị là dưới 500 dòng cho `SKILL.md` (theo hướng dẫn Agent Skills của Microsoft và Claude Academy) và `description` tối đa 1024 ký tự, nên skill còn cách xa ngưỡng.
- **Cách tái hiện:** đặt skill ở `<host>/.agents/skills/testcase-writer/`, chạy `codex debug prompt-input "<câu hỏi>"` tại `<host>` rồi chạy `codex exec -m gpt-5.6-luna --effort low --json -C <host> ...`.
