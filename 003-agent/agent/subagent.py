import json
import time
from pathlib import Path

from hooks import pre_tool_use
from model import ask_model
from tools import TOOL_DOCS, run_tool

HERE = Path(__file__).parent
SUBAGENTS = HERE / "subagents"


def _load(name):
    path = SUBAGENTS / f"{name}.md"
    if not path.exists():
        raise FileNotFoundError(f"không có subagent {name}")
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    if text.startswith("---"):
        parts = text.split("---", 2)
        for line in parts[1].strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = parts[2].strip()
    meta["tools"] = [x.strip() for x in meta.get("tools", "list_files, read_file").split(",") if x.strip()]
    meta["body"] = body
    meta["name"] = meta.get("name", name)
    return meta


def _prompt(defn, brief, workspace, history, turn, max_turns):
    docs = "\n".join(f"- {t}: {TOOL_DOCS[t]}" for t in defn["tools"] if t in TOOL_DOCS)
    hist = "\n".join(history[-8:]) if history else "(chưa có)"
    return (
        f"{defn['body']}\n\n"
        f"Nhiệm vụ được giao:\n{brief}\n\n"
        f"Workspace: {workspace}\nLượt: {turn}/{max_turns}\n"
        f"Tool được phép:\n{docs}\n\n"
        f"Lịch sử các lượt trước:\n{hist}\n\n"
        "Trả JSON đúng schema: nếu cần tool thì action='tool', tool, args_json; "
        "khi đủ thông tin thì action='final', answer là bản tóm tắt ngắn gọn kèm dẫn chứng."
    )


def run_subagent(name, brief, workspace, events=None, trace_id=None, max_turns=4):
    defn = _load(name)
    history, tool_calls = [], []
    for turn in range(1, max_turns + 1):
        prompt = _prompt(defn, brief, workspace, history, turn, max_turns)
        data, meta = ask_model(prompt, workspace, model=defn.get("model", "gpt-5.6-luna"),
                               effort=defn.get("effort", "low"), timeout=90)
        if events is not None:
            events.append({
                "span": "subagent", "trace_id": trace_id, "agent": defn["name"], "turn": turn,
                "kind": "model", "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "latency_ms": meta.get("elapsed_ms"), "prompt_sha256": meta.get("prompt_sha256"),
            })
        if data is None:
            return {"agent": defn["name"], "summary": "", "error": meta.get("error"), "turns": turn, "tool_calls": tool_calls}
        if data["action"] == "final":
            if events is not None:
                events.append({
                    "span": "subagent", "trace_id": trace_id, "agent": defn["name"], "turn": turn,
                    "kind": "result", "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                    "answer": data.get("answer", ""), "stop_reason": data.get("stop_reason", "end_turn"),
                })
            return {
                "agent": defn["name"], "summary": data.get("answer", ""),
                "stop_reason": data.get("stop_reason", "end_turn"), "turns": turn, "tool_calls": tool_calls,
            }
        tool = data.get("tool", "")
        try:
            args = json.loads(data.get("args_json") or "{}")
        except Exception:
            args = None
        if args is None or tool not in defn["tools"]:
            history.append(f"turn {turn}: model gọi tool không hợp lệ: {tool}")
            if events is not None:
                events.append({
                    "span": "subagent", "trace_id": trace_id, "agent": defn["name"], "turn": turn,
                    "kind": "tool_rejected", "tool": tool, "reason": "unknown_or_disallowed_tool",
                })
            continue
        decision = pre_tool_use(tool, args, "plan")
        if decision["decision"] == "deny":
            history.append(f"turn {turn}: {tool} bị từ chối: {decision['reason']}")
            if events is not None:
                events.append({
                    "span": "subagent", "trace_id": trace_id, "agent": defn["name"], "turn": turn,
                    "kind": "tool_denied", "tool": tool, "args": args, "reason": decision["reason"],
                })
            continue
        try:
            result = run_tool(tool, args, workspace)
            ok = True
        except Exception as exc:
            result, ok = f"lỗi: {exc}", False
        tool_calls.append({"turn": turn, "tool": tool, "args": args, "ok": ok, "result_size": len(result)})
        history.append(f"turn {turn}: {tool}({json.dumps(args, ensure_ascii=False)}) -> {result[:1200]}")
        if events is not None:
            events.append({
                "span": "subagent", "trace_id": trace_id, "agent": defn["name"], "turn": turn,
                "kind": "tool", "tool": tool, "args": args, "ok": ok, "result_size": len(result),
            })
    return {"agent": defn["name"], "summary": "", "error": "max_turns", "turns": max_turns, "tool_calls": tool_calls}
