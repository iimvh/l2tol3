# Thứ tự prompt: phần ổn định trước, dữ liệu và câu hỏi ở cuối

Mình đo trực tiếp các prompt thật trong repo để kiểm thứ tự khối theo PE 02/03/14: phần ổn định (vai trò, chỉ dẫn, luật, ví dụ, mô tả output) đi trước; phần thay đổi theo từng lần gọi (`{{DATA}}`) nằm trong `<data>` gần cuối; câu hỏi cuối prompt nằm sau `<data>`.

| File | Tổng byte | Byte tĩnh trước `{{DATA}}` | Tỉ lệ tĩnh | Dòng cuối |
|---|---|---|---|---|
| `p01-instruction-context/prompt.md` | 3211 | 3155 | 98.3% | `Trả về JSON cho <data> ở trên.` |
| `p02-few-shot/prompt_v1.md` | 2385 | 2329 | 97.7% | `Trả về JSON cho <data> ở trên.` |
| `p02-few-shot/prompt_v2.md` | 4628 | 4572 | 98.8% | `Trả về JSON cho <data> ở trên.` |
| `p03-prompt-robustness/prompt.md` | 4175 | 4119 | 98.7% | `Trả về JSON cho <data> ở trên.` |
| `dod/structured-output/prompt.md` | 2933 | 2877 | 98.1% | `Trả về JSON cho <data> ở trên.` |
| `dod/prompt-template/templates/ticket-triage.v2.md` | 1211 | 1192 | 98.4% | `</data>` (khối dữ liệu cuối prompt) |

- `p02-few-shot/prompt_v2.md`: `<system>` (vai trò), `<instructions>` (luật kèm lý do), `<examples>` (8 ví dụ có `<data>`/`<output>` cố định, dài nhất đặt trước `<output_format>`), `<output_format>`, `<data>` chứa `{{DATA}}`, câu hỏi cuối. Chỉ `{{DATA}}` đổi giữa các lần gọi nên 4572/4628 byte (98.8%) là prefix ổn định, có thể cache.
- `p03-prompt-robustness/prompt.md`: thêm `<security>` ngay sau `<system>`, vẫn giữ `<instructions>`, `<output_format>`, `<data>{{DATA}}</data>`, câu hỏi cuối; 4119/4175 byte (98.7%) tĩnh.
- `dod/structured-output/prompt.md`: `<system>` nêu reader/purpose, `<instructions>` nêu giới hạn và lý do, `<data>{{DATA}}</data>`, câu hỏi cuối; 2877/2933 byte (98.1%) tĩnh.
- `dod/prompt-template/templates/ticket-triage.v2.md`: `<system>`, `<instructions>`, `<data>{{REPORT}}</data>`, phần thay đổi chỉ ở cuối; 1192/1211 byte (98.4%) tĩnh.
- Tài liệu dài nằm gọn trong `<data>` trước câu hỏi, nên câu hỏi luôn ở cuối prompt; các khối trước `<data>` giống nhau giữa mọi lần gọi chỉ khác `{{DATA}}`.

Cách đo: đọc từng file UTF-8, lấy vị trí `{{DATA}}` (hoặc `{{REPORT}}`), đếm byte trước vị trí đó và chia cho tổng byte của file. Chưa đo tỉ lệ cache hit của nhà cung cấp, chỉ đo phần prefix tĩnh.
