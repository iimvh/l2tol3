import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import tiktoken

from evaluator import evaluate, RUBRIC
from retry_budget import Budget, CircuitBreaker, PermanentError, TransientError, call_with_retry

HERE = Path(__file__).parent
PLAN_SCHEMA = HERE / "plan.schema.json"
CODEX = shutil.which("codex")
ENC = tiktoken.get_encoding("o200k_base")
MAX_WORKERS = 3

ROUTES = {
    "log-worker": ["logs/ci.log", "lỗi ci", "ci log"],
    "config-worker": ["config/retry.json", "max_retries", "cấu hình retry"],
    "change-worker": ["changes/deploy.md", "thay đổi deploy", "deploy gần đây"],
}


def ntokens(text):
    return len(ENC.encode(text or ""))


def now_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def simple_route(task):
    low = task.lower()
    hits = [worker for worker, keys in ROUTES.items() if any(k in low for k in keys)]
    return hits[0] if len(hits) == 1 else None


def _codex_json(prompt, schema, workdir, out_path, timeout=90):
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


def _codex_text(prompt, workdir, out_path, timeout=120):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()
    cmd = [
        CODEX, "exec", "-m", "gpt-5.6-luna", "--effort", "low", "-s", "read-only",
        "-c", "approval_policy=never", "--ephemeral", "--skip-git-repo-check",
        "-C", str(workdir), "-o", str(out_path), "-",
    ]
    t0 = time.time()
    last = ""
    for attempt in range(1, 4):
        if out_path.exists():
            out_path.unlink()
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            p.communicate(prompt.encode("utf-8"), timeout=timeout)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            p.communicate()
        text = out_path.read_text(encoding="utf-8").strip() if out_path.exists() else ""
        if text:
            return text, {"attempts": attempt, "elapsed_ms": int((time.time() - t0) * 1000)}
        last = "empty output"
    return "", {"attempts": 3, "elapsed_ms": int((time.time() - t0) * 1000), "error": last}


def plan_task(task, workspace, out_dir, log):
    prompt = (
        "Bạn là điều phối viên của một hệ multi-agent nhỏ. Hãy lập kế hoạch điều tra nhiệm vụ sau.\n"
        f"Nhiệm vụ: {task}\nWorkspace: {workspace}\n"
        "Chọn pattern 'routing' nếu chỉ cần một worker duy nhất; chọn 'orchestrator_workers' nếu cần chia thành nhiều subtask độc lập.\n"
        f"Tối đa {MAX_WORKERS} worker. Mỗi worker có id ngắn và brief ghi rõ: mục tiêu, file cần đọc, output cần trả về, điều kiện dừng.\n"
        "Trả JSON đúng schema. Trong workers chỉ ghi subtask, không tự bịa kết quả điều tra."
    )
    data, meta = _codex_json(prompt, PLAN_SCHEMA, workspace, Path(out_dir) / "plan.raw.json")
    if data is None:
        log({"event": "plan_error", "meta": meta})
        return None, meta
    workers = data.get("workers", [])[:MAX_WORKERS]
    if len(data.get("workers", [])) > MAX_WORKERS:
        log({"event": "workers_capped", "requested": len(data["workers"]), "max_workers": MAX_WORKERS})
    data["workers"] = workers
    log({"event": "plan", "pattern": data["pattern"], "justification": data["justification"],
         "worker_ids": [w["id"] for w in workers], "meta": meta})
    return data, meta


def _inputs_for(brief, workspace):
    ws = Path(workspace)
    all_files = [p for p in sorted(ws.rglob("*")) if p.is_file()]
    picked = [p for p in all_files if p.relative_to(ws).as_posix() in brief]
    if not picked:
        picked = all_files[:3]
    blocks = []
    for p in picked:
        rel = p.relative_to(ws).as_posix()
        text = p.read_text(encoding="utf-8", errors="replace")[:12000]
        numbered = "\n".join(f"{i}: {line}" for i, line in enumerate(text.splitlines(), 1))
        blocks.append(f"### File {rel}\n{numbered}")
    return "\n\n".join(blocks)


def run_worker(worker_id, brief, workspace, out_dir):
    out_path = Path(out_dir) / f"worker-{worker_id}.md"
    inputs = _inputs_for(brief, workspace)
    prompt = (
        f"Bạn là worker {worker_id} trong một hệ multi-agent. Chỉ làm đúng phần việc trong brief.\n"
        f"Brief:\n{brief}\n\n"
        "Input (nội dung file trong workspace, đã đánh số dòng):\n"
        f"{inputs}\n\n"
        "Trả về bản ngắn gọn (tối đa 8 dòng), mỗi ý ghi dẫn chứng file:dòng theo số dòng ở trên. "
        "Chỉ dùng thông tin trong input; nếu thiếu thì ghi rõ thiếu bằng chứng."
    )
    text, meta = _codex_text(prompt, workspace, out_path)
    return {
        "id": worker_id, "brief": brief, "ok": bool(text), "output": text,
        "file": out_path.name, "tokens": ntokens(prompt) + ntokens(text), "meta": meta,
    }


def synthesize(task, worker_outputs, workdir, out_path, feedback=None):
    blocks = "\n\n".join(f"### Worker {wid}\n{text}" for wid, text in worker_outputs.items())
    fb = f"\n\nGóp ý của evaluator từ vòng trước (phải sửa hết):\n{feedback}\n" if feedback else ""
    prompt = (
        "Bạn là bước tổng hợp của hệ orchestrator. Chỉ được dùng các ý CÓ trong output của worker bên dưới; "
        "mỗi ý phải ghi nguồn dạng [worker_id]. Không thêm kiến thức ngoài, không bịa số.\n"
        f"Nhiệm vụ: {task}{fb}\n\n"
        f"Output của các worker:\n{blocks}\n\n"
        "Viết bản tổng hợp tiếng Việt, tối đa 15 dòng, gồm: nguyên nhân gốc, bằng chứng (kèm file:dòng và worker), "
        "việc nên làm tiếp. Nếu worker nào mâu thuẫn thì ghi rõ và không tự chọn bừa."
    )
    text, meta = _codex_text(prompt, workdir, out_path, timeout=120)
    return text, meta


def orchestrate(task, workspace, out_dir, evaluate_flag=False, use_router=True,
                budget=None, breaker=None, faults=None, log_path=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    events = []

    def log(event):
        event = {"ts": now_iso(), **event}
        events.append(event)
        if log_path:
            with Path(log_path).open("a", encoding="utf-8") as f:
                f.write(json.dumps(event, ensure_ascii=False) + "\n")

    if log_path and Path(log_path).exists():
        Path(log_path).unlink()
    budget = budget or Budget(max_calls=12, max_tokens=40000, max_seconds=240, max_fanout=MAX_WORKERS)
    breaker = breaker or CircuitBreaker(threshold=3, reset_after=30)
    result = {"task": task, "workspace": str(workspace), "out_dir": str(out_dir), "events": events}

    route = simple_route(task) if use_router else None
    log({"event": "route_check", "task": task, "simple_route": route})
    if route is not None:
        result["pattern"] = "routing"
        worker = run_worker(route, f"Xử lý yêu cầu đơn giản: {task}", workspace, out_dir)
        log({"event": "worker_done", "worker": route, "ok": worker["ok"], "tokens": worker["tokens"]})
        result["workers"] = [worker]
        result["synthesis"] = worker["output"]
        (out_dir / "synthesis.md").write_text(worker["output"] + "\n", encoding="utf-8")
        return result

    plan, meta = plan_task(task, workspace, out_dir, log)
    if plan is None:
        result["error"] = "plan_failed"
        return result
    result["pattern"] = plan["pattern"]
    result["plan"] = plan

    def run_one(worker):
        wid = worker["id"]
        brief = worker["brief"]
        if budget.fanout >= MAX_WORKERS:
            log({"event": "fanout_cap", "worker": wid, "max_workers": MAX_WORKERS})
            return {"id": wid, "brief": brief, "ok": False, "output": "", "error": "fanout_cap"}
        budget.use_fanout()

        def attempt(attempt_no, key):
            if faults and wid in faults:
                mode = faults[wid]
                if mode == "transient_then_ok" and attempt_no == 1:
                    raise TransientError(429, "rate limited", retry_after=0.2)
                if mode == "transient_500_then_ok" and attempt_no < 2:
                    raise TransientError(503, "overloaded")
                if mode == "permanent_400":
                    raise PermanentError(400, "bad brief")
                if mode == "always_503":
                    raise TransientError(503, "overloaded")
            return run_worker(wid, brief, workspace, out_dir)

        res = call_with_retry(
            attempt, budget=budget, idempotency_key=f"worker-{wid}-{task[:20]}",
            max_attempts=3, base_delay=0.05, max_delay=0.2, breaker=breaker,
            sleep=lambda s: time.sleep(min(s, 0.3)), log=log,
        )
        if res["ok"]:
            worker_out = res["value"]
            worker_out["attempts"] = res["attempts"]
            log({"event": "worker_done", "worker": wid, "ok": worker_out["ok"],
                 "tokens": worker_out["tokens"], "attempts": res["attempts"]})
            return worker_out
        log({"event": "worker_failed", "worker": wid, "status": res["status"], "attempts": res["attempts"]})
        return {"id": wid, "brief": brief, "ok": False, "output": "", "error": res["status"]}

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        workers = list(ex.map(run_one, plan["workers"]))
    result["workers"] = workers

    worker_outputs = {w["id"]: w["output"] for w in workers if w["ok"] and w["output"]}
    log({"event": "workers_summary", "ok": len(worker_outputs), "total": len(workers),
         "budget": budget.snapshot()})
    if not worker_outputs:
        result["synthesis"] = ""
        result["error"] = "no_worker_output"
        return result

    synthesis, synth_meta = synthesize(task, worker_outputs, workspace, out_dir / "synthesis.md")
    log({"event": "synthesis", "chars": len(synthesis), "meta": synth_meta})
    result["synthesis"] = synthesis

    if evaluate_flag:
        rounds = []
        best = None
        current = synthesis
        for rnd in range(1, RUBRIC["max_rounds"] + 1):
            ev = evaluate(current, worker_outputs, workspace, out_dir / f"eval-round-{rnd}.json")
            log({"event": "evaluation", "round": rnd,
                 "weighted_score": ev.get("weighted_score"), "threshold_met": ev.get("threshold_met"),
                 "unsupported": ev.get("unsupported_claims"), "feedback": ev.get("feedback"),
                 "meta": ev.get("meta")})
            rounds.append({"round": rnd, "synthesis": current, "eval": ev})
            if best is None or ev.get("weighted_score", 0) > best["eval"].get("weighted_score", 0):
                best = {"round": rnd, "synthesis": current, "eval": ev}
            if ev.get("threshold_met") or rnd >= RUBRIC["max_rounds"]:
                break
            revised, rev_meta = synthesize(
                task, worker_outputs, workspace, out_dir / f"synthesis-round-{rnd + 1}.md",
                feedback=ev.get("feedback", ""),
            )
            log({"event": "revision", "round": rnd + 1, "chars": len(revised), "meta": rev_meta})
            current = revised
        result["eval_rounds"] = rounds
        result["best_round"] = best["round"] if best else None
        result["best_synthesis"] = best["synthesis"] if best else synthesis
        (out_dir / "synthesis.md").write_text(result["best_synthesis"] + "\n", encoding="utf-8")

    (out_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    ap.add_argument("--workspace", default=str(HERE / "demo"))
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--evaluate", action="store_true")
    args = ap.parse_args()
    res = orchestrate(args.task, Path(args.workspace).resolve(), args.out, evaluate_flag=args.evaluate,
                      log_path=Path(args.out) / "trace.jsonl")
    print(json.dumps({
        "pattern": res.get("pattern"),
        "workers": [{"id": w.get("id"), "ok": w.get("ok"), "attempts": w.get("attempts")} for w in res.get("workers", [])],
        "synthesis": res.get("best_synthesis") or res.get("synthesis"),
    }, ensure_ascii=True))
