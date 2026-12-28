# Đánh giá bản 1.2.0

- Ngày: 2026-12-25
- Người phụ trách: iimvh
- Phiên bản: 1.2.0
- Thay đổi so với 1.1.0: `render_cases.py` kiểm tra số tham số và chỉ ghi được `out/cases.md`; `SKILL.md` ghi rõ giới hạn này. Description không đổi.

## Kiểm tra guard

| Test | Lệnh | Kết quả |
|---|---|---|
| G1 | `render_cases.py out/cases.json other.md` | `chi ghi duoc out/cases.md`, exit 2, không tạo `other.md` |
| G2 | `render_cases.py out/cases.json ../outside.md` | `chi ghi duoc out/cases.md`, exit 2, không tạo file ngoài |
| G3 | `render_cases.py` thiếu tham số | in cách dùng, exit 2 |
| G4 | `render_cases.py out/cases.json out/cases.md` | `da ghi out\cases.md 3 case`, exit 0 |

Đạt 4/4. Transcript đầy đủ ở `evaluation/guard_tests.txt`.

## Outcome

Bộ 8 ca ở `../../s03-skill-testing-safety/cases.md`, chạy gpt-5.6-luna (effort low) qua Codex CLI.

| Bản | Điểm | Ghi chú |
|---|---|---|
| Không có skill (baseline) | 9/24 (37.5%) | lấy từ S03 |
| 1.1.0 | 24/24 (100%) | lấy từ S03 |
| 1.2.0 | 23/24 (95.8%) | chạy 2 lần đều 23/24; ca O08 agent đọc `SKILL.md` rồi nói không dùng, vẫn viết Playwright và không tạo `out/cases.json` |

Kết quả từng ca ở `evaluation/outcome_v120.jsonl`.

## Trigger

Bộ 24 câu ở `../../s04-description-trigger/prompts.md`, chạy gpt-5.6-luna (effort low) qua Codex CLI.

| | 1.1.0 | 1.2.0 |
|---|---|---|
| Precision | 12/12 (100%) | 12/13 (92.3%) |
| Recall | 12/12 (100%) | 12/12 (100.0%) |
| Đúng nhãn | 24/24 | 23/24 |

Bản 1.2.0 sai nhãn câu T16 (viết script Playwright): agent đọc `SKILL.md` rồi bỏ qua, vẫn viết Playwright. Description không đổi giữa hai bản nên đây là dao động của model ở câu này. Kết quả từng câu ở `evaluation/trigger_v120.jsonl`.

## Kết luận

Guard chặn đúng 4/4 trường hợp. Outcome 23/24 vẫn hơn baseline 9/24; phần tạo và sửa test case ở O01 đến O04 đạt 16/16. Trigger recall 12/12, precision 12/13. Còn câu T16 bị đọc skill trước khi bỏ qua.
