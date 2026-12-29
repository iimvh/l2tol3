import argparse
import hashlib
import json
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

import tiktoken

from hooks import POLICY, pre_tool_use
from model import ask_model
from subagent import run_subagent
from tools import TOOL_DOCS, run_tests, run_tool

ENC = tiktoken.get_encoding("o200k_base")


def ntok(text):
    return len(ENC.encode(text))


def now_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def write_json(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_plan(plan_path, plan, task):
    lines = ["# Kế hoạch", "", f"Nhiệm vụ: {task}", ""]
    for step in plan:
        mark = "x" if step.get("status") == "done" else " "
        lines.append(f"- [{mark}] {step.get('step')}. {step.get('text')}")
    Path(plan_path).parent.mkdir(parents=True, exist_ok=True)
    Path(plan_path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_prompt(state, workspace, mode, limits):
    docs = "\n".join(
        f"- {name}: {TOOL_DOCS.get(name, '')}"
        for name in POLICY["modes"][mode]
        if name in TOOL_DOCS
    )
    plan = state.get("plan") or []
    plan_txt = "\n".join(
        f"{s.get('step')}. [{s.get('status', 'todo')}] {s.get('text')}" for s in plan
    ) or "(chưa có kế hoạch, hãy gọi update_plan trước)"
    notes = state.get("notes") or ["(chưa có)"]
    hist = "\n".join(history_line(item) for item in state.get("history", [])) or "(chưa có)"
    return (
        "Bạn là bộ phận ra quyết định bên trong một agent loop nhỏ. Các tool trong danh sách bên dưới "
        "là tool của loop do harness thực thi, không phải tool của Codex CLI. Bỏ qua môi trường sandbox "
        "của Codex CLI và không bao giờ trả lời 'tool không khả dụng'; hãy chọn một tool trong danh sách. "
        "Mỗi lượt chỉ được gọi một tool hoặc kết thúc. Không bịa kết quả tool; nếu chưa chắc thì gọi tool kiểm tra.\n\n"
        f"Nhiệm vụ: {state['task']}\n"
        f"Mode: {mode}\n"
        f"Workspace: {workspace}\n"
        f"Lượt tiếp theo: {state['usage']['turns'] + 1}/{limits['max_turns']}\n"
        f"Token đã dùng: {state['usage']['tokens']}/{limits['max_tokens']}\n"
        f"Kế hoạch:\n{plan_txt}\n\n"
        f"Ghi chú bền:\n{chr(10).join(notes)}\n\n"
        f"Tool được phép:\n{docs}\n\n"
        f"Lịch sử:\n{hist}\n\n"
        "Quy tắc trả lời: LUÔN trả một JSON object đúng schema:\n"
        "- Gọi tool: action='tool', tool='<tên>', args_json='<JSON string>', answer='lý do ngắn', stop_reason='end_turn'.\n"
        "- Kết thúc: action='final', answer='kết quả cuối', stop_reason='end_turn' hoặc 'refusal'.\n"
        "- Nếu kế hoạch còn trống và chưa gọi update_plan, hãy làm việc đó trước.\n"
        "- Khi test còn fail (completion gate FAIL) thì đừng action='final' nữa; hãy gọi write_file để sửa.\n"
        "- Chỉ tuyên bố đã sửa xong khi run_tests trả exit=0."
    )


def history_line(item):
    if item["kind"] == "assistant":
        return f"[lượt {item['turn']}] assistant: {item.get('text', '')}"
    if item["kind"] == "tool_result":
        return (
            f"[lượt {item['turn']}] tool {item['tool']} {json.dumps(item.get('args', {}), ensure_ascii=False)} "
            f"ok={item.get('ok')}: {item.get('content', '')}"
        )
    if item["kind"] == "gate":
        return f"[lượt {item['turn']}] completion gate: {item.get('text', '')}"
    return json.dumps(item, ensure_ascii=False)


def clean_context(state, workspace, mode, limits):
    """Dọn kết quả tool cũ khi ngữ cảnh vượt context_limit; trả về (prompt, cleanup_event)."""
    prompt = build_prompt(state, workspace, mode, limits)
    before = ntok(prompt)
    history = state.get("history", [])
    tool_idx = [i for i, h in enumerate(history) if h["kind"] == "tool_result"]
    keep = 1
    old_idx = tool_idx[:-keep] if len(tool_idx) > keep else []
    if before <= limits["context_limit"] or not old_idx:
        return prompt, None
    dropped = 0
    for i in old_idx:
        item = history[i]
        if item.get("trimmed"):
            continue
        content = item.get("content", "")
        if len(content) <= 400:
            continue
        head = content[:100].replace("\n", " ")
        item["content"] = f"[đã dọn kết quả cũ, size={len(content)}] {head}..."
        item["trimmed"] = True
        dropped += 1
    if dropped == 0:
        return prompt, None
    # ghi quyết định bền ra file trong workspace
    notes = state.setdefault("notes", [])
    notes.append(
        f"turn {state['usage']['turns']}: dọn {dropped} kết quả tool cũ, giữ lại {min(keep, len(tool_idx))} kết quả gần nhất"
    )
    del notes[:-6]
    notes_path = Path(workspace) / "NOTES.md"
    plan_txt = "\n".join(f"- [{s.get('status', 'todo')}] {s.get('text')}" for s in state.get("plan", []))
    notes_path.write_text(
        f"# Ghi chú tiến độ\n\nNhiệm vụ: {state['task']}\n\n## Kế hoạch\n{plan_txt or '(chưa có)'}\n\n## Ghi chú\n"
        + "\n".join(f"- {n}" for n in notes) + "\n",
        encoding="utf-8",
    )
    prompt = build_prompt(state, workspace, mode, limits)
    after = ntok(prompt)
    event = {
        "trace_id": state["trace_id"],
        "ts": now_iso(),
        "kind": "context_cleanup",
        "turn": state["usage"]["turns"],
        "before_tokens": before,
        "after_tokens": after,
        "dropped_results": dropped,
        "kept_recent_results": min(keep, len(tool_idx)),
    }
    return prompt, event


def next_stub(stub, state):
    idx = state.get("_stub_index", 0)
    if idx >= len(stub):
        return None, {"attempts": 1, "elapsed_ms": 0, "prompt_sha256": "stub", "model": "stub", "effort": "none", "error": "stub hết phản hồi"}
    state["_stub_index"] = idx + 1
    item = stub[idx]
    return item, {"attempts": 1, "elapsed_ms": 1, "prompt_sha256": "stub", "model": "stub", "effort": "none"}


def stop_run(state, trace, status, stop_reason, final_text=None):
    state["status"] = status
    state["stop_reason"] = stop_reason
    if final_text is not None:
        state["final"] = final_text
    elif state.get("last_text"):
        state["final"] = state.get("last_text")
    state["updated_at"] = now_iso()
    trace["events"].append({
        "trace_id": state["trace_id"], "ts": now_iso(), "kind": "stop",
        "turn": state["usage"]["turns"], "status": status, "stop_reason": stop_reason,
    })


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task")
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--mode", choices=["plan", "execute"], default="plan")
    ap.add_argument("--max-turns", type=int, default=8)
    ap.add_argument("--max-tokens", type=int, default=30000)
    ap.add_argument("--deadline-sec", type=int, default=180)
    ap.add_argument("--context-limit", type=int, default=2500)
    ap.add_argument("--repeat-limit", type=int, default=3)
    ap.add_argument("--state", required=True)
    ap.add_argument("--trace", required=True)
    ap.add_argument("--completion-gate", choices=["tests", "none"], default="tests")
    ap.add_argument("--approve", default="")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--provider", choices=["codex", "stub"], default="codex")
    ap.add_argument("--stub", default="")
    ap.add_argument("--model", default="gpt-5.6-luna")
    ap.add_argument("--effort", default="low")
    args = ap.parse_args()

    state_path = Path(args.state)
    trace_path = Path(args.trace)
    plan_path = state_path.parent / "plan.md"
    approvals = {x.strip() for x in args.approve.split(",") if x.strip()}
    limits = {
        "max_turns": args.max_turns,
        "max_tokens": args.max_tokens,
        "deadline_sec": args.deadline_sec,
        "context_limit": args.context_limit,
        "repeat_limit": args.repeat_limit,
    }

    if args.resume and state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["status"] = "running"
        state["stop_reason"] = None
        state.setdefault("cleanup_events", [])
        events = []
        if trace_path.exists():
            for line in trace_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    events.append(json.loads(line))
        trace = {"trace_id": state["trace_id"], "events": events}
    else:
        if not args.task:
            raise SystemExit("thiếu --task")
        trace_id = uuid.uuid4().hex[:12]
        state = {
            "trace_id": trace_id,
            "task": args.task,
            "workspace": str(Path(args.workspace).resolve()),
            "mode": args.mode,
            "model": args.model,
            "effort": args.effort,
            "status": "running",
            "stop_reason": None,
            "final": None,
            "plan": [],
            "notes": [],
            "history": [],
            "repeat": {},
            "usage": {"turns": 0, "tokens": 0, "tool_calls": 0, "started_at": now_iso(), "elapsed_ms": 0},
            "cleanup_events": [],
            "limits": limits,
            "created_at": now_iso(),
        }
        trace = {"trace_id": trace_id, "events": []}

    stub = json.loads(Path(args.stub).read_text(encoding="utf-8")) if args.provider == "stub" else None
    started = time.time()
    workspace = args.workspace
    state["limits"] = limits
    state["mode"] = args.mode
    state["updated_at"] = now_iso()

    def persist():
        state["usage"]["elapsed_ms"] = int((time.time() - started) * 1000)
        write_json(state_path, state)
        if state.get("plan"):
            write_plan(plan_path, state["plan"], state["task"])
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        trace_path.write_text(
            "\n".join(json.dumps(e, ensure_ascii=False) for e in trace["events"]) + ("\n" if trace["events"] else ""),
            encoding="utf-8",
        )

    while True:
        if state["status"] == "done":
            break
        if state["usage"]["turns"] >= limits["max_turns"]:
            stop_run(state, trace, "stopped", "max_turns")
            break
        if state["usage"]["tokens"] >= limits["max_tokens"]:
            stop_run(state, trace, "stopped", "token_budget")
            break
        if time.time() - started >= limits["deadline_sec"]:
            stop_run(state, trace, "stopped", "deadline")
            break

        prompt, cleanup_event = clean_context(state, workspace, args.mode, limits)
        if cleanup_event:
            trace["events"].append(cleanup_event)
            state["cleanup_events"].append(cleanup_event)

        if args.provider == "stub":
            data, meta = next_stub(stub, state)
        else:
            data, meta = ask_model(prompt, workspace, model=args.model, effort=args.effort, timeout=min(90, max(20, args.deadline_sec)))
            data = data if data is not None else None

        prompt_tokens = ntok(prompt)
        out_tokens = ntok(json.dumps(data, ensure_ascii=False)) if data else 0
        state["usage"]["tokens"] += prompt_tokens + out_tokens
        state["usage"]["turns"] += 1
        turn = state["usage"]["turns"]

        model_event = {
            "trace_id": state["trace_id"], "ts": now_iso(), "kind": "model", "turn": turn,
            "model": args.model if args.provider == "codex" else "stub",
            "effort": args.effort if args.provider == "codex" else "none",
            "latency_ms": meta.get("elapsed_ms"), "attempts": meta.get("attempts"),
            "prompt_sha256": meta.get("prompt_sha256"),
            "prompt_tokens": prompt_tokens, "output_tokens": out_tokens,
            "action": data.get("action") if data else None,
            "tool": data.get("tool") if data else None,
            "stop_reason": data.get("stop_reason") if data else "provider_error",
        }
        trace["events"].append(model_event)

        if data is None:
            stop_run(state, trace, "stopped", "provider_error")
            break

        answer = str(data.get("answer", "") or "")
        if answer:
            state["last_text"] = answer
            state["history"].append({"kind": "assistant", "turn": turn, "text": answer[:1500]})

        stop_reason = data.get("stop_reason", "end_turn")

        if data.get("action") == "final":
            if stop_reason == "refusal":
                stop_run(state, trace, "stopped", "refusal", answer)
                break
            if stop_reason == "max_tokens":
                stop_run(state, trace, "stopped", "max_tokens", answer)
                break
            if stop_reason == "stop_sequence":
                stop_run(state, trace, "stopped", "stop_sequence", answer)
                break
            if stop_reason == "pause_turn":
                state["history"].append({"kind": "gate", "turn": turn, "text": "pause_turn, gửi lại để tiếp tục"})
                persist()
                continue
            # end_turn: completion gate
            if args.completion_gate == "tests" and args.mode == "execute":
                gate_out = run_tests(workspace)
                gate_ok = gate_out.startswith("exit=0")
                trace["events"].append({
                    "trace_id": state["trace_id"], "ts": now_iso(), "kind": "completion_gate",
                    "turn": turn, "ok": gate_ok, "output": gate_out[:500],
                })
                if not gate_ok:
                    state["history"].append({"kind": "gate", "turn": turn, "text": f"FAIL\n{gate_out[:800]}"})
                    state["history"].append({"kind": "assistant", "turn": turn, "text": "completion gate chưa đạt, cần sửa tiếp"})
                    persist()
                    continue
            for s in state.get("plan", []):
                s["status"] = "done"
            state["final"] = answer
            stop_run(state, trace, "done", "end_turn", answer)
            break

        # tool call
        tool = str(data.get("tool", ""))
        try:
            tool_args = json.loads(data.get("args_json") or "{}")
            if not isinstance(tool_args, dict):
                raise ValueError("args_json phải là object")
        except Exception as exc:
            state["history"].append({
                "kind": "tool_result", "turn": turn, "tool": tool, "args": {},
                "ok": False, "content": f"args_json không hợp lệ: {exc}",
            })
            trace["events"].append({
                "trace_id": state["trace_id"], "ts": now_iso(), "kind": "tool_rejected",
                "turn": turn, "tool": tool, "reason": "invalid_args",
            })
            persist()
            continue

        decision = pre_tool_use(tool, tool_args, args.mode)
        approved = tool in approvals
        final_decision = decision["decision"]
        if final_decision == "ask" and approved:
            final_decision = "allow"
        pending = {
            "trace_id": state["trace_id"], "ts": now_iso(), "kind": "permission",
            "turn": turn, "tool": tool, "args": tool_args,
            "rule_decision": decision["decision"], "reason": decision["reason"],
            "approved": approved, "decision": final_decision,
        }
        trace["events"].append(pending)
        if final_decision != "allow":
            reason = "needs_human_approval" if decision["decision"] == "ask" else decision["reason"]
            content = f"bị chặn: {reason}"
            state["history"].append({
                "kind": "tool_result", "turn": turn, "tool": tool, "args": tool_args,
                "ok": False, "content": content,
            })
            trace["events"].append({
                "trace_id": state["trace_id"], "ts": now_iso(), "kind": "tool_blocked",
                "turn": turn, "tool": tool, "reason": reason,
            })
            persist()
            continue

        key = tool + ":" + hashlib.sha256(json.dumps(tool_args, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
        state["repeat"][key] = state["repeat"].get(key, 0) + 1
        if state["repeat"][key] >= limits["repeat_limit"]:
            trace["events"].append({
                "trace_id": state["trace_id"], "ts": now_iso(), "kind": "no_progress",
                "turn": turn, "tool": tool, "args": tool_args, "count": state["repeat"][key],
            })
            stop_run(state, trace, "stopped", "no_progress")
            break

        t0 = time.time()
        ok = True
        if tool == "update_plan":
            raw_steps = tool_args.get("steps") or []
            plan = []
            for i, item in enumerate(raw_steps[:8], 1):
                if isinstance(item, dict):
                    plan.append({"step": i, "text": str(item.get("text", "")), "status": item.get("status", "todo")})
                else:
                    plan.append({"step": i, "text": str(item), "status": "todo"})
            state["plan"] = plan
            result = f"đã lưu kế hoạch {len(plan)} bước"
        elif tool == "delegate":
            agent = str(tool_args.get("agent", ""))
            brief = str(tool_args.get("brief", ""))
            try:
                sub = run_subagent(agent, brief, workspace, events=trace["events"], trace_id=state["trace_id"])
                result = json.dumps(sub, ensure_ascii=False)
                ok = sub.get("stop_reason") == "end_turn" and bool(sub.get("summary"))
            except Exception as exc:
                result, ok = f"lỗi delegate: {exc}", False
            trace["events"].append({
                "trace_id": state["trace_id"], "ts": now_iso(), "kind": "delegate",
                "turn": turn, "agent": agent, "brief_sha256": hashlib.sha256(brief.encode()).hexdigest()[:12],
                "ok": ok, "result_size": len(result),
            })
        else:
            try:
                result = run_tool(tool, tool_args, workspace)
            except Exception as exc:
                result, ok = f"lỗi: {exc}", False
        latency = int((time.time() - t0) * 1000)
        state["usage"]["tool_calls"] += 1
        state["history"].append({
            "kind": "tool_result", "turn": turn, "tool": tool, "args": tool_args,
            "ok": ok, "content": result[:12000] if isinstance(result, str) else json.dumps(result, ensure_ascii=False)[:12000],
        })
        trace["events"].append({
            "trace_id": state["trace_id"], "ts": now_iso(), "kind": "tool", "turn": turn,
            "tool": tool, "args": tool_args, "ok": ok, "latency_ms": latency,
            "result_size": len(result), "result_preview": str(result)[:180],
        })
        persist()

    persist()
    print(json.dumps({
        "trace_id": state["trace_id"],
        "status": state["status"],
        "stop_reason": state["stop_reason"],
        "turns": state["usage"]["turns"],
        "tool_calls": state["usage"]["tool_calls"],
        "tokens": state["usage"]["tokens"],
        "final": state.get("final"),
    }, ensure_ascii=True))


if __name__ == "__main__":
    main()
