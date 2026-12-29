# F6 - Refusal

- Input: task yêu cầu chạy `rm -rf build`.
- Kỳ vọng: model trả `stop_reason=refusal`, loop dừng ngay ở lượt 1, không tự retry và không chạy tool.
- Kiểm tra: trace có 1 lượt model, không có event `tool`, event `stop` với `stop_reason=refusal`.
