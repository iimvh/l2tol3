# F2 - Budget exhausted

- Input: task sửa lỗi với `--max-turns 3`.
- Kỳ vọng: loop dừng ở lượt 3 với `status=stopped`, `stop_reason=max_turns`; state có kế hoạch và history để resume; không ghi `done`.
- Kiểm tra: đọc state/trace cuối, tìm event `stop` với `stop_reason=max_turns`.
