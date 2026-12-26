# Bằng chứng DoD rank 1

Các artifact mình tạo thêm để trả lời từng mục DoD G1 và G2 bằng kết quả chạy thật.

- `prompt-order.md`: thứ tự khối tĩnh trước, dữ liệu và câu hỏi cuối, số byte đo trên từng prompt (G1-05)
- `structured-output/`: prompt, schema strict, 10 ticket, output thật, `check.py` kiểm schema và luật (G1-04, G1-06, G1-07, G1-08)
- `effort-sweep/`: chạy low/medium/high trên hai tuyến, chọn effort thấp nhất đạt và ví dụ `<thinking>/<answer>` (G1-09)
- `prompt-template/`: template có version, `render.py` strict, escape biến, log hash từng lần gọi (G1-10)
- `skill-spec/`: `check_spec.py` kiểm tên, mô tả và thư mục skill (G2-01)
- `skill-loading/`: trace ba tầng nạp skill thật của Codex CLI và kích thước `SKILL.md` (G2-02)
