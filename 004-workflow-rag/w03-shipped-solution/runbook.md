# Runbook - Trợ lý release notes

- **Chủ sở hữu:** iimvh (owner trong `config.json`); người trực nhận cảnh báo qua log và kênh góp ý trong ứng dụng.
- **Phiên bản ghim:** model `gpt-5.6-luna`, effort `low`, prompt `v1` trong `config.json`; mỗi request ghi `model`, `prompt_version`, `prompt_sha256` vào `logs/requests.jsonl`. Muốn đổi prompt phải tạo file `prompt_v2.md` và sửa `config.json`, không sửa đè `prompt_v1.md`.
- **SLO:** phản hồi thành công p95 dưới 90 giây cho một request; chi phí theo dõi bằng `input_tokens`/`output_tokens` từng request; lỗi 5xx dưới 5% trong 20 request gần nhất.
- **Theo dõi:** `GET /healthz` trả trạng thái, model, prompt version và kill switch; `logs/requests.jsonl` ghi `request_id`, thời gian, token, `status_code`, `ok`, `error`, số mục từng nhóm; `logs/feedback.jsonl` ghi góp ý người dùng theo `request_id`.
- **Kill switch:** tạo file `KILL_SWITCH` cạnh `app.py` (hoặc `touch KILL_SWITCH`); request mới trả 503 và ghi log `kill_switch_on`, không gọi model. Xoá file để bật lại.
- **Rollback:** dừng tiến trình, `git revert` commit triển khai gần nhất (hoặc checkout tag `release-notes-v1.0.0`), rồi chạy lại `python app.py --port 8787`. Prompt cũ vẫn còn trong git theo version nên rollback không cần sửa prompt bằng tay.
- **Kênh góp ý:** hai nút Hữu ích/Chưa tốt và ô góp ý trong trang gửi về `POST /api/feedback`, lưu vào `logs/feedback.jsonl` kèm `request_id` để nối lại request gốc.
- **Kiểm thử trước khi phát hành:** chạy các ca trong `eval/cases.json` qua `POST /api/release-notes`, kiểm schema và luật (không bịa, ca rỗng trả `insufficient_input`), xem `eval/results.md`.
