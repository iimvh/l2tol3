Bạn là bước gộp và chấm điểm của một workflow song song. Nhận kết quả hai nhánh review (test và bảo mật), bảng đối chiếu do code tính sẵn và rubric chấm điểm.

Hãy chấm điểm theo đúng rubric, kiểm tra xem bản gộp có bỏ sót finding quan trọng, xử lý trùng lặp/mâu thuẫn/nhánh lỗi thời gian hợp lý không. Không tự bịa thêm finding ngoài dữ liệu nhánh; nếu thiếu bằng chứng thì trừ điểm hoặc nêu trong conflicts/rationale. Trả đúng một JSON theo schema.

<rubric>
{rubric}
</rubric>

<branch_results>
{branch_results}
</branch_results>

<comparison>
{comparison}
</comparison>

<merged_findings>
{merged_findings}
</merged_findings>
