import json
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).parent
RUBRIC = json.loads((HERE / "rubric.json").read_text(encoding="utf-8"))
EVAL_SCHEMA = HERE / "eval.schema.json"
CODEX = shutil.which("codex")


def _ask_json(prompt, workdir, schema, out_path, timeout=90):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()
    cmd = [
        CODEX, "exec", "-m", "gpt-5.6-luna", "--effort", "low", "-s", "read-only",
        "-c", "approval_policy=never", "--ephemeral", "--skip-git-repo-check",
        "--output-schema", str(schema), "-C", str(workdir), "-o", str(out_path), "-",
    ]
    t0 = time.time()
    for attempt in range(1, 4):
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            p.communicate(prompt.encode("utf-8"), timeout=timeout)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            p.communicate()
        raw = out_path.read_text(encoding="utf-8").strip() if out_path.exists() else ""
        if raw:
            try:
                return json.loads(raw), {"attempts": attempt, "elapsed_ms": int((time.time() - t0) * 1000)}
            except Exception:
                pass
    return None, {"attempts": 3, "elapsed_ms": int((time.time() - t0) * 1000), "error": "no json"}


def weighted_score(scores):
    total = 0.0
    for c in RUBRIC["criteria"]:
        total += float(scores.get(c["name"], 0)) * float(c["weight"])
    return round(total, 3)


def evaluate(synthesis, worker_outputs, workdir, out_path):
    blocks = "\n\n".join(
        f"### Worker {wid}\n{text}" for wid, text in worker_outputs.items()
    )
    rubric_txt = "\n".join(
        f"- {c['name']} (trọng số {c['weight']}): {c['description']}" for c in RUBRIC["criteria"]
    )
    prompt = (
        "Bạn là evaluator độc lập. Không dùng kiến thức ngoài hai phần dữ liệu bên dưới.\n"
        "Chấm bản tổng hợp theo rubric, mỗi tiêu chí điểm 0..1.\n\n"
        f"Rubric:\n{rubric_txt}\n\n"
        f"Output của các worker:\n{blocks}\n\n"
        f"Bản tổng hợp cần chấm:\n{synthesis}\n\n"
        "Trả JSON đúng schema gồm scores (grounding, coverage, actionability), "
        "unsupported_claims (các câu trong bản tổng hợp không có trong output worker; mảng rỗng nếu không có) "
        "và feedback ngắn gọn nêu chỗ cần sửa. Không tự bịa thêm bằng chứng."
    )
    data, meta = _ask_json(prompt, workdir, EVAL_SCHEMA, out_path)
    if data is None:
        return {"ok": False, "error": "evaluator_error", "meta": meta}
    score = weighted_score(data["scores"])
    return {
        "ok": True,
        "scores": data["scores"],
        "weighted_score": score,
        "threshold": RUBRIC["threshold"],
        "threshold_met": score >= RUBRIC["threshold"],
        "unsupported_claims": data.get("unsupported_claims", []),
        "feedback": data.get("feedback", ""),
        "meta": meta,
    }
