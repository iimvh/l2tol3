import json
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
R01 = ROOT / "r01-retrieval-pipeline"
sys.path.insert(0, str(R01))
import rag as r01  # noqa: E402

CODEX = shutil.which("codex")
KS = [1, 3, 5]
EXACT_NOT_FOUND = "Không tìm thấy trong tài liệu."


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def call_with_retry(fn, max_attempts=3):
    errors = []
    for attempt in range(1, max_attempts + 1):
        try:
            return fn(), attempt, errors
        except Exception as exc:
            errors.append(f"attempt {attempt}: {type(exc).__name__}: {str(exc)[:160]}")
            if attempt < max_attempts:
                time.sleep(2)
    raise RuntimeError(" | ".join(errors))


def judge(question, chunks, answer, timeout=180):
    prompt = (HERE / "prompts" / "judge.md").read_text(encoding="utf-8")
    prompt = prompt.replace("{question}", question)
    prompt = prompt.replace("{chunks}", r01.format_chunks(chunks))
    prompt = prompt.replace("{answer}", answer.get("answer", ""))
    prompt = prompt.replace("{citations}", json.dumps(answer.get("citations", []), ensure_ascii=False))
    schema = HERE / "schemas" / "judge.schema.json"
    with tempfile.TemporaryDirectory() as tmp:
        out_file = Path(tmp) / "out.json"
        cmd = [
            CODEX, "exec", "-m", "gpt-5.6-luna", "--effort", "low", "-s", "read-only",
            "-c", "approval_policy=never", "--ephemeral", "--skip-git-repo-check",
            "--json", "--output-schema", str(schema), "-C", str(HERE),
            "-o", str(out_file), "-",
        ]
        t0 = time.time()
        p = subprocess.run(cmd, input=prompt.encode("utf-8"), capture_output=True, timeout=timeout)
        elapsed = int((time.time() - t0) * 1000)
        raw = out_file.read_text(encoding="utf-8", errors="replace").strip() if out_file.exists() else ""
    usage = {}
    for line in p.stdout.decode("utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if ev.get("type") == "turn.completed":
            usage = ev.get("usage", {})
    if p.returncode != 0 or not raw:
        raise RuntimeError(f"judge codex rc={p.returncode}: {p.stderr.decode('utf-8', 'replace')[-300:]}")
    return json.loads(raw), {"elapsed_ms": elapsed, "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens")}


def main():
    questions = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    idx = r01.Index(r01.load_chunks())

    def run_one(q):
        hits = idx.search(q["question"], top_k=max(KS))
        if hits:
            (answer, meta), answer_attempts, answer_errors = call_with_retry(lambda: r01.ask_model(q["question"], hits[:3], timeout=180))
        else:
            answer, meta, answer_attempts, answer_errors = {"found": False, "answer": EXACT_NOT_FOUND, "citations": []}, {"skipped_model": True}, 1, []
        meta = {**meta, "attempts": answer_attempts, **({"attempt_errors": answer_errors} if answer_errors else {})}
        (j, jmeta), judge_attempts, judge_errors = call_with_retry(lambda: judge(q["question"], hits[:3], answer))
        jmeta = {**jmeta, "attempts": judge_attempts, **({"attempt_errors": judge_errors} if judge_errors else {})}
        return q, hits, answer, meta, j, jmeta

    rows = []
    with ThreadPoolExecutor(max_workers=2) as ex:
        for q, hits, answer, meta, j, jmeta in ex.map(run_one, questions):
            top_ids = [h["id"] for h in hits]
            recall = {}
            if q["answerable"]:
                exp = set(q["expected_chunks"])
                for k in KS:
                    got = set(top_ids[:k])
                    recall[str(k)] = round(len(exp & got) / len(exp), 3)
            else:
                for k in KS:
                    recall[str(k)] = None
            cites = set(answer.get("citations", []))
            rows.append({
                "id": q["id"], "question": q["question"], "answerable": q["answerable"],
                "expected_chunks": q["expected_chunks"], "retrieved": top_ids,
                "recall_at": recall,
                "answer": answer, "answer_meta": meta,
                "citations_hit_expected": bool(cites & set(q["expected_chunks"])) if q["answerable"] else None,
                "judge": j, "judge_meta": jmeta,
                "grounded": bool(j["faithful"] and j["citation_valid"]),
                "exact_not_found": EXACT_NOT_FOUND in answer.get("answer", "") and not cites,
            })
            print(q["id"], "ans", answer.get("found"), "faithful", j["faithful"], "cite_ok", j["citation_valid"], "abstain", j["abstained"], flush=True)

    rows.sort(key=lambda r: r["id"])
    ans_rows = [r for r in rows if r["answerable"]]
    unans = [r for r in rows if not r["answerable"]]
    summary = {
        "questions": len(rows),
        "answerable": len(ans_rows),
        "unanswerable": len(unans),
        "recall_at": {str(k): round(sum(r["recall_at"][str(k)] for r in ans_rows) / len(ans_rows), 3) for k in KS},
        "grounded_all": round(sum(r["grounded"] for r in rows) / len(rows), 3),
        "grounded_answerable": round(sum(r["grounded"] for r in ans_rows) / len(ans_rows), 3),
        "citation_hit_answerable": round(sum(bool(r["citations_hit_expected"]) for r in ans_rows) / len(ans_rows), 3),
        "abstention_unanswerable": round(sum(r["exact_not_found"] and bool(r["judge"]["abstained"]) for r in unans) / len(unans), 3),
        "faithful_answerable": round(sum(bool(r["judge"]["faithful"]) for r in ans_rows) / len(ans_rows), 3),
        "citation_valid_all": round(sum(bool(r["judge"]["citation_valid"]) for r in rows) / len(rows), 3),
    }

    log_dir = HERE / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    with (log_dir / "answers.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps({"ts": now(), "id": r["id"], "question": r["question"], "retrieved": r["retrieved"],
                                "answer": r["answer"], "meta": r["answer_meta"]}, ensure_ascii=False) + "\n")
    with (log_dir / "judge.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps({"ts": now(), "id": r["id"], "judge": r["judge"], "meta": r["judge_meta"]}, ensure_ascii=False) + "\n")
    (HERE / "results.json").write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Đánh giá groundedness RAG", "",
        f"- Bộ câu hỏi: {len(rows)} câu ({len(ans_rows)} có đáp án, {len(unans)} không có đáp án trong tài liệu).",
        f"- Recall@k trung bình trên câu có đáp án: recall@1={summary['recall_at']['1']}, recall@3={summary['recall_at']['3']}, recall@5={summary['recall_at']['5']}.",
        f"- Độ bám nguồn (faithful và citation hợp lệ): {summary['grounded_all']:.3f} toàn bộ; {summary['grounded_answerable']:.3f} trên câu có đáp án.",
        f"- Trích dẫn trúng đoạn nhãn trên câu có đáp án: {summary['citation_hit_answerable']:.3f}; câu trả lời faithful trên câu có đáp án: {summary['faithful_answerable']:.3f}.",
        f"- Câu không có đáp án: tỷ lệ từ chối đúng cả exact phrase và judge abstained = {summary['abstention_unanswerable']:.3f}.",
        "", "| ID | Có đáp án | Recall@1 | Recall@3 | Recall@5 | Grounded | Nguồn trích dẫn | Câu trả lời tóm tắt |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        rec = "/".join(str(r["recall_at"][str(k)]) if r["recall_at"][str(k)] is not None else "-" for k in KS)
        ans = r["answer"].get("answer", "").replace("\n", " ").replace("|", "/")[:110]
        lines.append(f"| {r['id']} | {'có' if r['answerable'] else 'không'} | {rec.split('/')[0]} | {rec.split('/')[1]} | {rec.split('/')[2]} | {'đạt' if r['grounded'] else 'chưa'} | {', '.join(r['answer'].get('citations', [])) or '(không)'} | {ans} |")
    lines += ["", "Chi tiết câu trả lời và judge: `results.json`, `logs/answers.jsonl`, `logs/judge.jsonl`. Chạy lại: `python eval.py`.", ""]
    (HERE / "results.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
