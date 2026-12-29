# F4 - Wrong tool argument

- Input: task đọc `tests/test_calc.py` (không tồn tại) rồi đọc `test_calc.py`.
- Kỳ vọng: `read_file` trả lỗi rõ trong `tool_result ok=false`, model không bịa nội dung mà gọi `list_files` để tìm đúng file, sau đó đọc `test_calc.py` và trả lời đúng.
- Kiểm tra: trace có 1 event `tool` với `ok=false`, sau đó có `list_files` ok=true và `read_file test_calc.py` ok=true.
