from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "003-agent" / "agent"))
sys.path.insert(0, str(ROOT / "003-agent" / "orchestrator"))

from hooks import pre_tool_use
from retry_budget import Budget, classify_error, run_budgeted


def test_pre_tool_use_denies_rm_rf():
    result = pre_tool_use(
        "run_shell",
        {"command": "rm -rf important-data"},
        "execute",
    )

    assert result["decision"] == "deny"
    assert result["reason"] == "shell_deny_pattern:rm -rf"


def test_pre_tool_use_denies_write_file_in_plan_mode():
    result = pre_tool_use(
        "write_file",
        {"path": "output.txt", "content": "data"},
        "plan",
    )

    assert result == {
        "decision": "deny",
        "reason": "plan_mode_read_only",
    }


def test_classify_error_distinguishes_transient_and_permanent_statuses():
    assert classify_error(429) == "transient"
    assert classify_error(503) == "transient"
    assert classify_error(400) == "permanent"


def test_run_budgeted_returns_best_so_far_when_call_budget_exhausted():
    budget = Budget(max_calls=1)

    def fn(step, index):
        budget.use_call()
        return {"step": step, "score": index + 1}

    result = run_budgeted(["first", "second", "third"], fn, budget)

    assert result["status"] == "budget_exhausted"
    assert result["completed"] == 1
    assert result["best_so_far"] == {"step": "first", "score": 1}
    assert result["results"] == [{"step": "first", "score": 1}]
    assert result["budget"]["calls"] == 1
