import fnmatch
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
POLICY = json.loads((HERE / "permissions.json").read_text(encoding="utf-8"))


def _protected(path):
    name = path.replace("\\", "/")
    base = name.rsplit("/", 1)[-1]
    for pattern in POLICY["protected_paths"]:
        if fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(base, pattern) or name.startswith(pattern + "/"):
            return True
    return False


def pre_tool_use(name, args, mode):
    """Trả decision allow / ask / deny. Deny thắng ask, ask thắng allow."""
    if name not in POLICY["tools"]:
        return {"decision": "deny", "reason": "unknown_tool"}
    if name not in POLICY["modes"].get(mode, []):
        return {"decision": "deny", "reason": "plan_mode_read_only" if mode == "plan" else "tool_not_in_mode"}
    path = str(args.get("path", ""))
    if name in ("write_file", "delete_file"):
        if ".." in path.replace("\\", "/").split("/") or Path(path).is_absolute():
            return {"decision": "deny", "reason": "path_outside_workspace"}
        if _protected(path):
            return {"decision": "deny", "reason": "protected_path"}
    if name == "run_shell":
        command = str(args.get("command", "")).strip()
        low = command.lower()
        for pat in POLICY["shell_deny_patterns"]:
            if pat in low:
                return {"decision": "deny", "reason": f"shell_deny_pattern:{pat}"}
        if not any(low.startswith(s) for s in POLICY["shell_allow"]):
            return {"decision": "deny", "reason": "shell_not_allowlisted"}
    mode_rule = POLICY["tools"][name]
    if mode_rule == "deny":
        return {"decision": "deny", "reason": "tool_denied"}
    if name == "write_file" and args.get("content") and len(str(args["content"])) > 20000:
        return {"decision": "deny", "reason": "write_too_large"}
    if mode_rule == "ask":
        return {"decision": "ask", "reason": "needs_human_approval"}
    return {"decision": "allow", "reason": "policy_allow"}


def check_command_allowlist(command):
    low = command.strip().lower()
    return any(low.startswith(s) for s in POLICY["shell_allow"]) and not any(
        p in low for p in POLICY["shell_deny_patterns"]
    )
