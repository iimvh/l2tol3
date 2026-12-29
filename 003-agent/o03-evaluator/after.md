**Tổng hợp pay-204**

- **Nguyên nhân gốc chưa xác định:** timeout của `risk-engine /score` sau 3000 ms là sự cố trực tiếp được quan sát, nhưng log không nêu nguyên nhân trực tiếp hay tình trạng thực tế của `risk-engine`. [ci]
- `PAY_MAX_RETRIES` trên staging giảm từ 5 xuống 0 trước khi chạy job; retry bị bỏ qua và retry queue tăng lên 1840. [ci][deploy]
- Việc giảm retry có liên quan theo trình tự thời gian, nhưng log không chứng minh đó là quan hệ nhân quả. [ci]
- Circuit breaker mở sau 30 lỗi trong 60 giây; đây là manh mối, chưa phải kết luận nguyên nhân gốc. [ci][retry]
- Cấu hình xác nhận `max_retries=0`, timeout upstream 3000 ms và circuit breaker 30 failures/60 giây. [retry]
- `backoff_ms=250` vẫn được cấu hình dù `max_retries=0`, nhưng chưa biết có còn được áp dụng hay không. [retry]
- Commit `8f3c2a1` chỉ đổi cấu hình retry; không đổi code xử lý timeout tại `services/payments`. [deploy]
- **Việc nên làm tiếp (đề xuất):** kiểm tra nguyên nhân timeout và tình trạng thực tế của `risk-engine`, đồng thời xem chi tiết 12 test lỗi. [ci]
- **Đề xuất:** kiểm thử lại với các giá trị retry phù hợp để xác minh liệu việc giảm retry có tác động nhân quả hay không; hiện worker chỉ chứng minh được trình tự thời gian, không chứng minh kết quả kiểm thử. [ci][deploy]
- **Đề xuất:** xác minh `backoff_ms` và `upstream_timeout_ms` còn được áp dụng khi `max_retries=0`. [retry]
- Không có mâu thuẫn trực tiếp giữa các worker; các nhận định đều thống nhất rằng bằng chứng hiện tại chưa đủ kết luận nguyên nhân gốc. [ci][retry][deploy]
