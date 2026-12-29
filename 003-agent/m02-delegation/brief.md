# Delegation brief - review vòng lặp agent

- Mục tiêu: rà soát `003-agent/agent/loop.py` và `003-agent/agent/hooks.py`, tìm tối đa 3 chỗ có thể làm agent vượt giới hạn hoặc bỏ sót stop reason.
- Phạm vi: chỉ đọc 2 file trên. Ngoài phạm vi: không sửa file, không review orchestrator, không bàn UI.
- Input: `003-agent/agent/loop.py`, `003-agent/agent/hooks.py`, `003-agent/agent/permissions.json`.
- Tool được phép: đọc file và tìm kiếm trong repo (Codex CLI chạy read-only).
- Định dạng output: tối đa 6 dòng; mỗi finding ghi `file:dòng`, mức độ (cao/vừa/thấp) và lý do ngắn; nếu không có thì ghi rõ "không tìm thấy".
- Ngân sách: 1 phiên, model `gpt-5.6-luna` effort low, tối đa 60 giây.
- Điều kiện dừng: trả đủ finding hoặc xác nhận đã kiểm tra xong 2 file; không tự sửa file.
