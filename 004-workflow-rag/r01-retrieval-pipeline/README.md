# R01 - Retrieval pipeline

`rag.py` đọc 6 tài liệu onboarding trong `corpus/`, tách theo heading `##` thành 18 chunk, mỗi chunk giữ id dạng `<tên-file>#sN` cùng source, section và ngày cập nhật. Index hybrid gồm BM25 và vector hashing từ unigram và trigram ký tự (256 chiều), điểm cuối 0.65 BM25 + 0.35 cosine. Đây chưa phải embedding ngữ nghĩa học máy vì máy không có model embedding.

`prompt.md` bắt trả JSON theo `schemas/answer.schema.json`, mỗi ý có mã nguồn trong ngoặc vuông, và trả đúng câu `Không tìm thấy trong tài liệu.` kèm `citations` rỗng khi không đủ căn cứ.

Chạy lại: `python rag.py index --dump`, `python rag.py retrieve "câu hỏi" --top-k 3`, `python rag.py ask "câu hỏi"`.

Ba câu thử trong `answers/01.json` đến `03.json` đều ra top-1 đúng chunk nhãn và trích đúng nguồn; thời gian gọi model 19,7 đến 32,6 giây, token ghi trong `logs/runs.jsonl`.
