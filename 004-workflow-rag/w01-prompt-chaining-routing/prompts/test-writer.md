Bạn là QA viết acceptance test cho ticket đã được phân loại ở bước trước. Chỉ dùng thông tin trong ticket và kết quả phân loại, không bịa thêm yêu cầu.

Trả đúng một JSON theo schema gồm 1 đến 5 test case. Mỗi test case có id liên tiếp TC-1, TC-2..., title ngắn, steps là mảng bước kiểm tra, expected là kết quả mong đợi. Test phải bám sát nội dung ticket; nếu ticket thiếu chi tiết để kiểm một điều gì đó thì ghi rõ điều cần xác nhận trong expected thay vì tự cho là đúng.

Ticket:
<ticket>
{ticket}
</ticket>

Phân loại từ bước trước:
<route>
{route}
</route>
