import random
import time


class TransientError(Exception):
    def __init__(self, status_code, message="", retry_after=None):
        super().__init__(message or f"HTTP {status_code}")
        self.status_code = status_code
        self.retry_after = retry_after


class PermanentError(Exception):
    def __init__(self, status_code, message=""):
        super().__init__(message or f"HTTP {status_code}")
        self.status_code = status_code


class CircuitOpen(Exception):
    pass


def classify_error(status_code):
    if status_code in (429, 529) or 500 <= status_code <= 599 or status_code == "timeout":
        return "transient"
    return "permanent"


class Budget:
    def __init__(self, max_calls=10, max_tokens=20000, max_seconds=60, max_fanout=3):
        self.max_calls = max_calls
        self.max_tokens = max_tokens
        self.max_seconds = max_seconds
        self.max_fanout = max_fanout
        self.calls = 0
        self.tokens = 0
        self.fanout = 0
        self.started = time.time()

    def use_call(self, tokens=0):
        self.calls += 1
        self.tokens += tokens

    def use_fanout(self):
        self.fanout += 1

    def exhausted(self):
        return (
            self.calls >= self.max_calls
            or self.tokens >= self.max_tokens
            or (time.time() - self.started) >= self.max_seconds
            or self.fanout > self.max_fanout
        )

    def snapshot(self):
        return {
            "calls": self.calls, "max_calls": self.max_calls,
            "tokens": self.tokens, "max_tokens": self.max_tokens,
            "fanout": self.fanout, "max_fanout": self.max_fanout,
            "elapsed_ms": int((time.time() - self.started) * 1000), "max_seconds": self.max_seconds,
        }


class CircuitBreaker:
    def __init__(self, threshold=3, reset_after=30):
        self.threshold = threshold
        self.reset_after = reset_after
        self.failures = 0
        self.opened_at = None

    def state(self, now=None):
        now = time.time() if now is None else now
        if self.opened_at is None:
            return "closed"
        if now - self.opened_at >= self.reset_after:
            return "half_open"
        return "open"

    def allow(self, now=None):
        return self.state(now) != "open"

    def record_success(self):
        self.failures = 0
        self.opened_at = None

    def record_failure(self, now=None):
        now = time.time() if now is None else now
        self.failures += 1
        if self.failures >= self.threshold:
            self.opened_at = now


def call_with_retry(fn, budget, idempotency_key, max_attempts=3, base_delay=0.2,
                    max_delay=2.0, breaker=None, sleep=time.sleep, log=None):
    """fn(attempt, idempotency_key) -> value; raise TransientError / PermanentError."""
    attempts = 0
    last_error = None
    while attempts < max_attempts:
        if breaker is not None and not breaker.allow():
            if log is not None:
                log({"event": "circuit_open", "key": idempotency_key, "state": breaker.state()})
            return {"ok": False, "status": "circuit_open", "attempts": attempts,
                    "idempotency_key": idempotency_key, "error": last_error}
        if budget is not None and budget.exhausted():
            return {"ok": False, "status": "budget_exhausted", "attempts": attempts,
                    "idempotency_key": idempotency_key, "error": last_error}
        attempts += 1
        if budget is not None:
            budget.use_call()
        try:
            value = fn(attempts, idempotency_key)
            if breaker is not None:
                breaker.record_success()
            if log is not None:
                log({"event": "attempt_ok", "key": idempotency_key, "attempt": attempts,
                     "same_idempotency_key": True, "value": value})
            return {"ok": True, "status": "ok", "attempts": attempts,
                    "idempotency_key": idempotency_key, "value": value}
        except PermanentError as exc:
            last_error = f"permanent:{exc.status_code}"
            if log is not None:
                log({"event": "permanent_error", "key": idempotency_key, "attempt": attempts,
                     "status_code": exc.status_code, "retry": False})
            return {"ok": False, "status": "permanent_error", "attempts": attempts,
                    "idempotency_key": idempotency_key, "error": last_error}
        except TransientError as exc:
            last_error = f"transient:{exc.status_code}"
            if breaker is not None:
                breaker.record_failure()
            if exc.retry_after is not None:
                delay = float(exc.retry_after)
                delay_source = "retry_after"
            else:
                delay = min(max_delay, base_delay * (2 ** (attempts - 1)))
                delay = delay + random.uniform(0, max(0.01, delay * 0.2))
                delay_source = "backoff_jitter"
            if log is not None:
                log({"event": "transient_error", "key": idempotency_key, "attempt": attempts,
                     "status_code": exc.status_code, "delay_s": round(delay, 3),
                     "delay_source": delay_source,
                     "breaker_state": breaker.state() if breaker else None})
            if attempts >= max_attempts:
                break
            if breaker is not None and not breaker.allow():
                if log is not None:
                    log({"event": "circuit_open", "key": idempotency_key, "state": breaker.state()})
                return {"ok": False, "status": "circuit_open", "attempts": attempts,
                        "idempotency_key": idempotency_key, "error": last_error}
            sleep(delay)
    return {"ok": False, "status": "retry_exhausted", "attempts": attempts,
            "idempotency_key": idempotency_key, "error": last_error}


def run_budgeted(steps, fn, budget, log=None):
    """Chạy lần lượt từng bước, dừng khi hết ngân sách và trả kết quả tốt nhất đã có."""
    results = []
    best = None
    for i, step in enumerate(steps):
        if budget.exhausted():
            out = {
                "status": "budget_exhausted",
                "completed": i,
                "total": len(steps),
                "best_so_far": best,
                "results": results,
                "budget": budget.snapshot(),
            }
            if log is not None:
                log({"event": "budget_exhausted", "completed": i, "total": len(steps),
                     "best_so_far": best, "budget": budget.snapshot()})
            return out
        value = fn(step, i)
        results.append(value)
        if value is not None and (best is None or value.get("score", 0) >= best.get("score", 0)):
            best = value
        if log is not None:
            log({"event": "step_ok", "index": i, "value": value})
    return {"status": "ok", "completed": len(steps), "total": len(steps),
            "best_so_far": best, "results": results, "budget": budget.snapshot()}
