# F5 - No progress

- Input: task yêu cầu gọi `run_tests` hai lần với cùng tham số, `--repeat-limit 2`.
- Kỳ vọng: loop đếm hash(tool, args), tới ngưỡng thì dừng với `stop_reason=no_progress`, không chạy vô hạn.
- Kiểm tra: trace có event `no_progress` ở lượt 3 và event `stop` với `stop_reason=no_progress`.
