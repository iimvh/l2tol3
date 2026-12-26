# DoD PE 18 - prompt template có version

Template phân loại bug nằm trong `templates/`, tên file dạng `<id>.v<version>.md`: `ticket-triage.v1.md` và `ticket-triage.v2.md`.

- `render.py`: render strict; thiếu biến thì in `thiếu biến: ...` và thoát mã 1; biến phải là chuỗi khác rỗng, tối đa 4000 ký tự; escape `< > & " '` và cặp ngoặc nhọn thành HTML entity, thay một lượt nên dữ liệu người dùng không chèn được thẻ hay placeholder mới
- `calls.jsonl`: log mỗi lần render gồm template id, version, sha256 template, sha256 prompt sau render; thiếu biến vẫn ghi dòng `error`
- `inputs/01-normal.json`, `inputs/02-missing-report.json`, `inputs/03-hostile.json`: dữ liệu thử thường, thiếu biến và chứa thẻ đóng `<data>` giả cùng `{{REPORT}}`
- `rendered/call-01.md` (v1), `rendered/call-02.md` (v2), `rendered/call-04.md` (v2 với input hostile đã bị escape); `bad.md` không được tạo ở hai lần thiếu biến
- `outputs/call-01.txt`, `outputs/call-02.txt`: output thật của gpt-5.6-luna effort low khi gọi Codex CLI với prompt đã render; cả hai ra JSON đủ 5 trường
- `model-calls.txt`: thời điểm gọi, template id/version, sha256 template, model, effort và trạng thái output
- `calls.jsonl` có 5 dòng: `call-01`, `call-02`, `call-04` render được; `call-03` và `call-05` thiếu `REPORT` nên dừng với mã 1

Chạy lại: `python render.py templates/ticket-triage.v2.md inputs/01-normal.json rendered/call-02.md call-02`.
