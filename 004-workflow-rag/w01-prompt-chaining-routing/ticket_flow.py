import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
CODEX = shutil.which("codex")
THRESHOLD = 0.7
PROCEED = {"bug", "feature"}
CATEGORIES = {"bug", "feature", "question", "other"}


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def ask_json(prompt, schema_path, timeout=90):
    with tempfile.TemporaryDirectory() as tmp:
        out_file = Path(tmp) / "out.json"
        cmd = [
            CODEX, "exec", "-m", "gpt-5.6-luna", "--effort", "low", "-s", "read-only",
            "-c", "approval_policy=never", "--ephemeral", "--skip-git-repo-check",
            "--json", "--output-schema", str(schema_path), "-C", str(HERE),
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
        raise RuntimeError(f"codex lỗi rc={p.returncode}: {p.stderr.decode('utf-8', 'replace')[-300:]}")
    return json.loads(raw), {
        "elapsed_ms": elapsed, "model": "gpt-5.6-luna", "effort": "low",
        "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens"),
    }


def gate_router(data):
    if not isinstance(data, dict):
        return "router output không phải object"
    for key in ("category", "confidence", "reason"):
        if key not in data:
            return f"router thiếu field {key}"
    if data["category"] not in CATEGORIES:
        return f"category lạ: {data['category']}"
    if not isinstance(data["confidence"], (int, float)) or not 0 <= data["confidence"] <= 1:
        return "confidence ngoài khoảng 0..1"
    if not isinstance(data["reason"], str) or not data["reason"].strip():
        return "reason rỗng"
    return None


def gate_tests(data, category):
    if not isinstance(data, dict):
        return "tests output không phải object"
    if data.get("category") != category:
        return "category của tests không khớp router"
    tests = data.get("tests")
    if not isinstance(tests, list) or not tests:
        return "tests rỗng"
    for i, tc in enumerate(tests, 1):
        if not isinstance(tc.get("id"), str) or not tc.get("id", "").startswith("TC-"):
            return f"test {i} id sai"
        if not isinstance(tc.get("title"), str) or not tc["title"].strip():
            return f"test {i} thiếu title"
        if not isinstance(tc.get("steps"), list) or not tc["steps"]:
            return f"test {i} thiếu steps"
        if not isinstance(tc.get("expected"), str) or not tc["expected"].strip():
            return f"test {i} thiếu expected"
    return None


def emit(log_path, event):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"ts": now(), **event}, ensure_ascii=False) + "\n")


def run(ticket, log_path, router_output=None):
    prompt = (HERE / "prompts" / "router.md").read_text(encoding="utf-8").replace("{ticket}", ticket)
    if router_output is not None:
        route = router_output
        meta = {"cached": True}
    else:
        route, meta = ask_json(prompt, HERE / "schemas" / "router.schema.json")
        emit(log_path, {"step": "router", "ok": True, "route": route, "meta": meta})
    err = gate_router(route)
    if err:
        emit(log_path, {"step": "gate_router", "ok": False, "error": err, "route": route})
        return {"status": "stopped", "stopped_at": "gate_router", "error": err, "route": route}

    category = route["category"]
    if category not in PROCEED or route["confidence"] < THRESHOLD:
        reason = "category ngoài bug/feature" if category not in PROCEED else f"confidence {route['confidence']} < {THRESHOLD}"
        emit(log_path, {"step": "route_decision", "action": "escalate", "reason": reason})
        return {"status": "escalated", "stopped_at": "router", "route": route, "reason": reason}

    emit(log_path, {"step": "route_decision", "action": "continue", "route": route})
    test_prompt = (HERE / "prompts" / "test-writer.md").read_text(encoding="utf-8")
    test_prompt = test_prompt.replace("{ticket}", ticket).replace("{route}", json.dumps(route, ensure_ascii=False))
    tests, tmeta = ask_json(test_prompt, HERE / "schemas" / "tests.schema.json")
    terr = gate_tests(tests, category)
    emit(log_path, {"step": "test_writer", "ok": terr is None, "error": terr, "tests": tests, "meta": tmeta})
    if terr:
        return {"status": "stopped", "stopped_at": "gate_tests", "error": terr, "route": route}
    emit(log_path, {"step": "done", "status": "ok", "test_count": len(tests["tests"])})
    return {"status": "ok", "route": route, "tests": tests}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticket-file")
    ap.add_argument("--ticket")
    ap.add_argument("--router-json", type=Path)
    ap.add_argument("--log", type=Path, default=HERE / "logs" / "runs.jsonl")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    ticket = args.ticket if args.ticket is not None else args.ticket_file and Path(args.ticket_file).read_text(encoding="utf-8").strip()
    if not ticket:
        raise SystemExit("cần --ticket hoặc --ticket-file")
    cached = json.loads(args.router_json.read_text(encoding="utf-8")) if args.router_json else None
    result = run(ticket, args.log, cached)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
