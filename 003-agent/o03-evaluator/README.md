# O03 - Evaluator & aggregation

Bước tổng hợp chỉ dùng ý có trong output của worker, có ghi nguồn `[worker_id]`; evaluator chấm theo rubric rồi trả feedback để sửa, vòng sửa tối đa `max_rounds = 3`.

- `../orchestrator/evaluator.py`, `../orchestrator/rubric.json`: rubric 3 tiêu chí, trọng số grounding 0.4, coverage 0.3, actionability 0.3, ngưỡng 0.8; evaluator là prompt/context riêng, không thấy brief gốc của worker.
- `before.md`: bản tổng hợp vòng 1, evaluator chấm 0.84 (grounding 0.78, coverage 0.94, actionability 0.82), nêu 3 chỗ chưa có bằng chứng trong output worker.
- `after.md`: bản sửa vòng 2 theo feedback, evaluator chấm 0.885 (grounding 0.90, coverage 0.95, actionability 0.80), đạt ngưỡng; grounding tăng từ 0.78 lên 0.90.
- `scores.json`: điểm, unsupported_claims và feedback của hai vòng; `logs/eval.jsonl`: trace đầy đủ gồm plan, 3 worker, synthesis, evaluation.
- `../orchestrator/orchestrator.py`: vòng chấm/sửa dừng khi đạt ngưỡng hoặc hết `max_rounds`, giữ ứng viên điểm cao nhất (best-so-far).
