# Đánh giá groundedness RAG

- Bộ câu hỏi: 13 câu (9 có đáp án, 4 không có đáp án trong tài liệu).
- Recall@k trung bình trên câu có đáp án: recall@1=1.0, recall@3=1.0, recall@5=1.0.
- Độ bám nguồn (faithful và citation hợp lệ): 1.000 toàn bộ; 1.000 trên câu có đáp án.
- Trích dẫn trúng đoạn nhãn trên câu có đáp án: 1.000; câu trả lời faithful trên câu có đáp án: 1.000.
- Câu không có đáp án: tỷ lệ từ chối đúng cả exact phrase và judge abstained = 1.000.

| ID | Có đáp án | Recall@1 | Recall@3 | Recall@5 | Grounded | Nguồn trích dẫn | Câu trả lời tóm tắt |
|---|---|---|---|---|---|---|---|
| Q01 | có | 1.0 | 1.0 | 1.0 | đạt | 01-gioi-thieu#s2 | Bạn cần nhận laptop từ bộ phận IT và gặp buddy được phân công. [01-gioi-thieu#s2] |
| Q02 | có | 1.0 | 1.0 | 1.0 | đạt | 02-tai-khoan-va-quyen#s2 | Bạn tạo ticket loại IT-ACCESS trên Jira, ghi rõ hệ thống, lý do và thời hạn cần dùng. Ticket phải được quản lý |
| Q03 | có | 1.0 | 1.0 | 1.0 | đạt | 02-tai-khoan-va-quyen#s3 | Cần bật VPN công ty khi truy cập hệ thống nội bộ từ ngoài văn phòng. [02-tai-khoan-va-quyen#s3] |
| Q04 | có | 1.0 | 1.0 | 1.0 | đạt | 03-moi-truong-dev#s1 | Máy phát triển cần Python 3.12, Node 20 và Docker Desktop. Sau khi clone mã nguồn, chạy lệnh `make dev` để dựn |
| Q05 | có | 1.0 | 1.0 | 1.0 | đạt | 03-moi-truong-dev#s3 | Coverage tối thiểu cho phần code thay đổi là 80%. [03-moi-truong-dev#s3] |
| Q06 | có | 1.0 | 1.0 | 1.0 | đạt | 04-release-va-su-co#s1 | Bản phát hành định kỳ freeze lúc 18:00 thứ Tư (giờ Việt Nam). [04-release-va-su-co#s1] |
| Q07 | có | 1.0 | 1.0 | 1.0 | đạt | 04-release-va-su-co#s2 | Dùng lệnh `deploy rollback <service> <version>` để quay về bản trước, sau đó thông báo ngay trong kênh `#ops`, |
| Q08 | có | 1.0 | 1.0 | 1.0 | đạt | 05-nghi-phep-va-phuc-loi#s1 | Nhân viên chính thức có 12 ngày phép năm.[05-nghi-phep-va-phuc-loi#s1] |
| Q09 | có | 1.0 | 1.0 | 1.0 | đạt | 05-nghi-phep-va-phuc-loi#s2 | Nghỉ ốm từ 2 ngày làm việc trở lên thì cần bổ sung giấy xác nhận của cơ sở y tế khi quay lại làm việc. [05-ngh |
| Q10 | không | - | - | - | đạt | (không) | Không tìm thấy trong tài liệu. |
| Q11 | không | - | - | - | đạt | (không) | Không tìm thấy trong tài liệu. |
| Q12 | không | - | - | - | đạt | (không) | Không tìm thấy trong tài liệu. |
| Q13 | không | - | - | - | đạt | (không) | Không tìm thấy trong tài liệu. |

Chi tiết câu trả lời và judge: `results.json`, `logs/answers.jsonl`, `logs/judge.jsonl`. Chạy lại: `python eval.py`.
