import argparse
import json
import re
import shutil
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
CODEX = shutil.which("codex")
SEVERITY_RANK = {"low": 1, "medium": 2, "high": 3, "critical": 4}
LOG_LOCK = threading.Lock()


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def kill_tree(pid):
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)


def ask_json(prompt, schema_path, timeout):
    with tempfile.TemporaryDirectory() as tmp:
        out_file = Path(tmp) / "out.json"
        cmd = [
            CODEX, "exec", "-m", "gpt-5.6-luna", "--effort", "low", "-s", "read-only",
            "-c", "approval_policy=never", "--ephemeral", "--skip-git-repo-check",
            "--json", "--output-schema", str(schema_path), "-C", str(HERE),
            "-o", str(out_file), "-",
        ]
        t0 = time.time()
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            stdout, stderr = p.communicate(input=prompt.encode("utf-8"), timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_tree(p.pid)
            try:
                p.communicate(timeout=5)
            except Exception:
                pass
            return None, {"timeout": True, "elapsed_ms": int((time.time() - t0) * 1000), "timeout_s": timeout}
        elapsed = int((time.time() - t0) * 1000)
        raw = out_file.read_text(encoding="utf-8", errors="replace").strip() if out_file.exists() else ""
        usage = {}
        for line in (stdout or b"").decode("utf-8", errors="replace").splitlines():
            try:
                ev = json.loads(line)
            except Exception:
                continue
            if ev.get("type") == "turn.completed":
                usage = ev.get("usage", {})
        if p.returncode != 0 or not raw:
            return None, {"timeout": False, "elapsed_ms": elapsed, "error": f"codex rc={p.returncode}: {(stderr or b'').decode('utf-8', 'replace')[-300:]}"}
        try:
            data = json.loads(raw)
        except Exception as exc:
            return None, {"timeout": False, "elapsed_ms": elapsed, "error": f"json lỗi: {exc}"}
        return data, {
            "timeout": False, "elapsed_ms": elapsed, "model": "gpt-5.6-luna", "effort": "low",
            "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens"),
        }


def emit(log_path, event):
    line = json.dumps({"ts": now(), **event}, ensure_ascii=False) + "\n"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with LOG_LOCK:
        with log_path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(line)


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 3}


def similar_issue(a, b):
    wa, wb = words(a), words(b)
    if not wa or not wb:
        return False
    union = wa | wb
    return len(wa & wb) / len(union) >= 0.5


def cross_check(test_res, sec_res, test_meta, sec_meta):
    branches = {"test": test_res, "security": sec_res}
    missing = [name for name, res in branches.items() if res is None]
    all_findings = []
    for name, res in branches.items():
        if not res:
            continue
        for f in res.get("findings", []):
            all_findings.append({**f, "branch": name})
    groups = []
    covered = set()
    for i, f in enumerate(all_findings):
        if i in covered:
            continue
        group = [f]
        covered.add(i)
        for j in range(i + 1, len(all_findings)):
            if j in covered or all_findings[j]["branch"] == f["branch"]:
                continue
            g = all_findings[j]
            if g["file"].lower() == f["file"].lower() and similar_issue(f["issue"], g["issue"]):
                group.append(g)
                covered.add(j)
        groups.append(group)
    overlaps = [g for g in groups if len({x["branch"] for x in g}) > 1]
    same_location = []
    for i, f in enumerate(all_findings):
        for g in all_findings[i + 1:]:
            if g["branch"] != f["branch"] and g["file"].lower() == f["file"].lower() and abs(g["line"] - f["line"]) <= 2:
                same_location.append({"file": f["file"], "line": f["line"], "branches": sorted([f["branch"], g["branch"]]),
                                      "issues": [f["issue"], g["issue"]], "duplicate": similar_issue(f["issue"], g["issue"])})
    conflicts = []
    if missing:
        conflicts.append("thiếu kết quả nhánh: " + ", ".join(missing))
    for name, res in branches.items():
        if not res:
            continue
        other = "security" if name == "test" else "test"
        other_res = branches[other]
        if res.get("verdict") == "pass" and other_res and other_res.get("findings"):
            conflicts.append(f"nhánh {name} verdict pass nhưng nhánh {other} có {len(other_res['findings'])} finding")
    merged = []
    for g in groups:
        top = max(g, key=lambda x: SEVERITY_RANK.get(x["severity"], 0))
        sources = sorted({x["branch"] for x in g})
        merged.append({
            "severity": top["severity"], "file": top["file"], "line": top["line"],
            "issue": top["issue"], "suggestion": top["suggestion"],
            "sources": sources, "corroborated": len(sources) > 1,
        })
    merged.sort(key=lambda x: (-SEVERITY_RANK.get(x["severity"], 0), x["file"], x["line"]))
    comparison = {
        "missing_branches": missing,
        "counts": {name: len((res or {}).get("findings", [])) for name, res in branches.items()},
        "verdicts": {name: (res or {}).get("verdict", "missing") for name, res in branches.items()},
        "overlap_groups": [[{"branch": x["branch"], "id": x["id"], "file": x["file"], "line": x["line"], "issue": x["issue"]} for x in g] for g in overlaps],
        "same_location_cross_branch": same_location,
        "unique_high_or_critical": {
            name: len([f for f in (res or {}).get("findings", []) if f["severity"] in ("high", "critical")]) for name, res in branches.items()
        },
        "conflicts_detected": conflicts,
        "cost": {
            "test": {k: test_meta.get(k) for k in ("elapsed_ms", "input_tokens", "output_tokens", "timeout")},
            "security": {k: sec_meta.get(k) for k in ("elapsed_ms", "input_tokens", "output_tokens", "timeout")},
            "total_elapsed_ms": (test_meta.get("elapsed_ms") or 0) + (sec_meta.get("elapsed_ms") or 0),
        },
    }
    return comparison, merged, conflicts


def render_md(out):
    ev = out["evaluator"]
    lines = [
        "# Kết quả gộp review song song", "",
        f"- Nhánh test: {out['branch_results'].get('test', {}).get('verdict', 'timeout/lỗi') if out['branch_results'].get('test') else 'timeout/lỗi'}",
        f"- Nhánh bảo mật: {out['branch_results'].get('security', {}).get('verdict', 'timeout/lỗi') if out['branch_results'].get('security') else 'timeout/lỗi'}",
        f"- Điểm rubric: {ev['total']}/10; quyết định: {ev['decision']}",
        f"- Thời gian hai nhánh: {out['comparison']['cost']['total_elapsed_ms']} ms",
        "", "## Finding sau khi gộp", "",
    ]
    for f in out["merged_findings"]:
        src = "+".join(f["sources"])
        lines.append(f"- [{f['severity']}] {f['file']}:{f['line']} ({src}): {f['issue']}")
    if not out["merged_findings"]:
        lines.append("- (không có)")
    lines += ["", "## Đối chiếu", ""]
    lines.append(f"- Finding gộp trùng: {len(out['comparison']['overlap_groups'])} nhóm")
    lines.append(f"- Cùng vị trí khác nội dung: {len(out['comparison']['same_location_cross_branch'])} cặp")
    lines.append(f"- Nhánh thiếu: {', '.join(out['comparison']['missing_branches']) or 'không'}")
    lines.append(f"- Xung đột phát hiện: {'; '.join(out['comparison']['conflicts_detected']) or 'không'}")
    lines += ["", "## Nhận xét của evaluator", "", ev["rationale"], ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="normal")
    ap.add_argument("--test-timeout", type=int, default=120)
    ap.add_argument("--security-timeout", type=int, default=120)
    ap.add_argument("--out-dir", type=Path, default=HERE / "results")
    args = ap.parse_args()
    out_dir = args.out_dir / args.label
    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = HERE / "logs" / f"{args.label}.jsonl"
    if log_path.exists():
        log_path.unlink()
    diff = (HERE / "sample" / "change.diff").read_text(encoding="utf-8")
    code = (HERE / "sample" / "refund.py").read_text(encoding="utf-8")
    schema = HERE / "schemas" / "branch.schema.json"
    prompts = {
        "test": (HERE / "prompts" / "test-review.md").read_text(encoding="utf-8").replace("{diff}", diff).replace("{code}", code),
        "security": (HERE / "prompts" / "security-review.md").read_text(encoding="utf-8").replace("{diff}", diff).replace("{code}", code),
    }
    timeouts = {"test": args.test_timeout, "security": args.security_timeout}
    emit(log_path, {"event": "run_start", "label": args.label, "timeouts": timeouts})

    def branch(name):
        emit(log_path, {"event": "branch_start", "branch": name, "timeout_s": timeouts[name]})
        res, meta = ask_json(prompts[name], schema, timeouts[name])
        emit(log_path, {"event": "branch_done", "branch": name, "ok": res is not None, "verdict": (res or {}).get("verdict"), "findings": len((res or {}).get("findings", [])), "meta": meta})
        return res, meta

    with ThreadPoolExecutor(max_workers=2) as ex:
        ft = ex.submit(branch, "test")
        fs = ex.submit(branch, "security")
        test_res, test_meta = ft.result()
        sec_res, sec_meta = fs.result()

    comparison, merged, conflicts = cross_check(test_res, sec_res, test_meta, sec_meta)
    emit(log_path, {"event": "cross_check", "comparison": comparison})
    rubric = (HERE / "rubric.md").read_text(encoding="utf-8")
    ev_prompt = (HERE / "prompts" / "evaluator.md").read_text(encoding="utf-8")
    ev_prompt = ev_prompt.replace("{rubric}", rubric)
    ev_prompt = ev_prompt.replace("{branch_results}", json.dumps({"test": test_res, "security": sec_res}, ensure_ascii=False))
    ev_prompt = ev_prompt.replace("{comparison}", json.dumps(comparison, ensure_ascii=False))
    ev_prompt = ev_prompt.replace("{merged_findings}", json.dumps(merged, ensure_ascii=False))
    evaluator, ev_meta = ask_json(ev_prompt, HERE / "schemas" / "evaluator.schema.json", 120)
    if evaluator is None:
        raise SystemExit(f"evaluator lỗi: {ev_meta}")
    emit(log_path, {"event": "evaluator", "evaluator": evaluator, "meta": ev_meta})
    out = {
        "run_at": now(), "label": args.label,
        "branch_results": {"test": test_res, "security": sec_res},
        "branch_meta": {"test": test_meta, "security": sec_meta},
        "comparison": comparison, "merged_findings": merged, "evaluator": evaluator,
    }
    (out_dir / "merged.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = render_md(out)
    (out_dir / "merged.md").write_text(md, encoding="utf-8")
    emit(log_path, {"event": "done", "decision": evaluator["decision"], "total": evaluator["total"]})
    print(json.dumps({"label": args.label, "decision": evaluator["decision"], "total": evaluator["total"], "findings": len(merged)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
