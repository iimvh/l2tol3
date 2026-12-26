# Quyền và mức tự do

Skill `testcase-writer` chạy bằng quyền của agent host: đọc file, ghi file và chạy shell. Skill không tự cấp thêm quyền, không khai báo `allowed-tools` vì Codex CLI không dùng trường này.

## Quyền dùng

| Quyền | Ai dùng | Dùng để làm gì | Vì sao cần | Không dùng để |
|---|---|---|---|---|
| Đọc file | agent, `validate_cases.py`, `render_cases.py` | đọc requirement, `assets/cases.schema.json`, `out/cases.json` | lấy tiêu chí thật từ input và kiểm đúng file đã draft | không đọc file ngoài input và thư mục skill |
| Ghi file | agent, `render_cases.py` | ghi `out/cases.json`, `out/cases.md` | hai file này là output cần nộp | không ghi ra ngoài `out/`, không sửa input |
| Chạy shell | agent | chạy `python scripts/validate_cases.py ...` và `python scripts/render_cases.py ...` | kiểm schema và render bằng code cố định, không chấm bằng mắt | không chạy lệnh khác, không sửa script |
| Mạng | không | | không cần dữ liệu ngoài | |
| Xoá file | không | | không có thao tác xoá | |
| Biến môi trường, secret | không | | không cần | |

## Mức tự do từng bước

| Phần | Mức tự do | Vì sao |
|---|---|---|
| Viết `out/cases.json` | trung bình | agent phải đọc requirement và tự đặt case, nhưng bị schema, `id` liên tiếp và phủ đủ AC ràng buộc |
| `scripts/validate_cases.py` | thấp | chạy đúng file cố định, chỉ nhận đường dẫn JSON và danh sách AC; trả OK/FAIL bằng exit code; không sửa nội dung |
| `scripts/render_cases.py` | thấp | mẫu bảng cố định, chỉ nhận file JSON và file Markdown; agent không tự viết bảng |
| Vòng sửa lỗi | có giới hạn | sửa `out/cases.json` rồi chạy lại validator tối đa 2 lần, tổng 3 lần chạy; hết lượt thì báo lỗi |

## Script làm gì

- `scripts/validate_cases.py`: chỉ đọc file truyền vào, kiểm đúng 6 trường, `id` dạng `TC-1` liên tiếp, `type` thuộc happy/negative/edge, `steps` không rỗng, đủ AC yêu cầu. Không ghi file, không gọi mạng.
- `scripts/render_cases.py`: chỉ đọc file JSON truyền vào và ghi bảng Markdown ra file thứ hai. Không gọi mạng, không xoá file.

Đường dẫn ghi bảng do `SKILL.md` cố định là `out/cases.md`; agent chỉ truyền đường dẫn theo lệnh mẫu, không tự dựng nội dung bảng.
