# W03 - Shipped GenAI solution

Trợ lý viết release notes chạy bằng HTTP server stdlib trong `app.py`, mặc định cổng 8787. `config.json` ghim model gpt-5.6-luna effort low, prompt `v1`, owner và tên file kill switch; prompt ở `prompt_v1.md`, output kiểm bằng `schemas/release_notes.schema.json`. Trang web có ô nhập changes, nút tạo và nút gửi góp ý về `POST /api/feedback`.

Chạy: `python app.py --port 8787`, mở `http://127.0.0.1:8787`; kiểm tra `GET /healthz`. Runbook vận hành, SLO, kill switch và rollback ở `runbook.md`.

- `eval/results.md`: 5/5 ca đạt, E01 đến E04 gọi model thật mỗi ca khoảng 20 giây; E05 changes rỗng bị chặn 400 ở cửa vào, không gọi model.
- E03 (mơ hồ) và E04 (thay đổi nội bộ) ra `insufficient_input`, không bịa tính năng.
- `logs/requests.jsonl` ghi request_id, prompt version/hash, token, thời gian, status; `logs/feedback.jsonl` ghi 1 góp ý rating up.
- Tạo file `KILL_SWITCH` thì request trả 503, `/healthz` báo `kill_switch_on`; xoá file để chạy lại.
