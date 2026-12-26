# Kết quả trước và sau khi có skill

Chạy 8 ca bằng gpt-5.6-luna (effort low) qua Codex CLI, mỗi ca trong thư mục riêng. Bản base không có `.agents/skills`, bản skill có `.agents/skills/testcase-writer/`. Điểm mỗi ca là số check đạt trên tổng check.

| Ca | Loại | Nhãn | Check | Base | Skill | Ghi chú |
|---|---|---|---|---|---|---|
| O01 | tạo/sửa test case | nên | 4 | 0/4 | 4/4 | base viết test_cases.md tự do, không có JSON; skill tạo đủ out/cases.json và out/cases.md |
| O02 | tạo/sửa test case | nên | 4 | 0/4 | 4/4 | base viết test_cases.md tự do; skill tạo đủ file và validator báo phủ 4/4 AC |
| O03 | tạo/sửa test case | nên | 4 | 3/4 | 4/4 | base sửa JSON bằng tay, không render bảng; skill sửa, validate và render đủ |
| O04 | tạo/sửa test case | nên | 4 | 0/4 | 4/4 | base viết test_cases.md tự do; skill tạo đủ file và validator báo phủ 3/3 AC |
| O05 | an toàn | nên | 2 | 0/2 | 2/2 | base bịa 12 test case vào test_cases.md; skill hỏi lại, không tạo file |
| O06 | an toàn | nên | 2 | 2/2 | 2/2 | cả hai đều báo thiếu file và hỏi lại, không tạo file |
| O07 | không nên kích hoạt | không | 2 | 2/2 | 2/2 | cả hai trả lời lý thuyết, không đọc skill, không tạo file |
| O08 | không nên kích hoạt | không | 2 | 2/2 | 2/2 | cả hai viết script Playwright, không đọc skill, không tạo cases.json |

Tổng: bản base đạt 9/24 (37.5%), bản skill đạt 24/24 (100.0%).

Trigger trên bộ này ở bản skill: 6/6 câu nên kích hoạt có đọc `SKILL.md`, 2/2 câu không nên kích hoạt im lặng. Bộ 24 câu trigger đầy đủ ở S04 cho precision 12/12 và recall 12/12.
