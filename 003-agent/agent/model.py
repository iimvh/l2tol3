import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).parent
SCHEMA = HERE / "turn.schema.json"
CODEX = shutil.which("codex")


def ask_model(prompt, workdir, model="gpt-5.6-luna", effort="low", timeout=90):
    out_file = Path(workdir) / f".turn-{time.time_ns()}.json"
    cmd = [
        CODEX, "exec", "-m", model, "--effort", effort, "-s", "read-only",
        "-c", "approval_policy=never", "--ephemeral", "--skip-git-repo-check",
        "--output-schema", str(SCHEMA), "-C", str(workdir), "-o", str(out_file), "-",
    ]
    t0 = time.time()
    last = ""
    for attempt in range(1, 4):
        if out_file.exists():
            out_file.unlink()
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            p.communicate(prompt.encode("utf-8"), timeout=timeout)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            try:
                p.communicate(timeout=5)
            except Exception:
                pass
            rc = None
        raw = out_file.read_text(encoding="utf-8").strip() if out_file.exists() else ""
        if out_file.exists():
            out_file.unlink()
        if raw:
            try:
                data = json.loads(raw)
                meta = {
                    "attempts": attempt,
                    "elapsed_ms": int((time.time() - t0) * 1000),
                    "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16],
                    "model": model,
                    "effort": effort,
                }
                return data, meta
            except Exception as exc:
                last = f"json: {exc}"
        else:
            last = f"empty output rc={rc}"
    meta = {
        "attempts": 3,
        "elapsed_ms": int((time.time() - t0) * 1000),
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16],
        "model": model,
        "effort": effort,
        "error": last,
    }
    return None, meta
