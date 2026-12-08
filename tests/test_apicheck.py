"""Re-runnable test for docs/tests.md: "API key problems".

Automatic, no hardware, no API (spec 4.17, built 2026-12-08). Checks:
  - apicheck.classify(): 401/403 are "key", a 400 about the credit balance
    is "credit", everything else (no network, 5xx, overloaded, rate limit,
    other 400s) is "transient";
  - check_key() reports each through the free model-list call;
  - KeyWatch checks once at start, and seconds_until() aims the daily
    re-check at the next CHECK_HOUR;
  - a failed turn speaks KEY_LINE / CREDIT_LINE (with a marked [api]
    journal line) for those, and OFFLINE_LINE for a network failure;
  - a key-check result is journaled always, spoken only in Off Watch
    outside quiet hours, and a later "ok" is journaled as recovered.

Run: venv/bin/python tests/test_apicheck.py
"""

import sys
import time
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import anthropic
import httpx2 as httpx   # what this anthropic SDK version uses

sys.path.insert(0, str(Path(__file__).parent.parent))

import apicheck  # noqa: E402
import coordinator  # noqa: E402
from test_coordinator import load_clip  # noqa: E402

REQ = httpx.Request("POST", "https://api.anthropic.com/v1/messages")


def status_error(cls, code, message):
    return cls(message, response=httpx.Response(code, request=REQ), body=None)


ERRORS = {
    "key 401": (status_error(anthropic.AuthenticationError, 401, "invalid x-api-key"), "key"),
    "key 403": (status_error(anthropic.PermissionDeniedError, 403, "not allowed"), "key"),
    "credit": (status_error(anthropic.BadRequestError, 400,
                            "Your credit balance is too low to access the Anthropic API."), "credit"),
    "other 400": (status_error(anthropic.BadRequestError, 400, "messages: field required"), "transient"),
    "overloaded": (status_error(anthropic.InternalServerError, 529, "Overloaded"), "transient"),
    "rate limit": (status_error(anthropic.RateLimitError, 429, "rate limited"), "transient"),
    "no network": (anthropic.APIConnectionError(request=REQ), "transient"),
}


class RaisingClient:
    """Fails every call with exc (or succeeds with exc=None)."""

    def __init__(self, exc=None):
        self.exc = exc
        self.models = SimpleNamespace(list=self._call)
        self.messages = SimpleNamespace(create=self._call, stream=self._call)

    def _call(self, **kwargs):
        if self.exc:
            raise self.exc
        return SimpleNamespace(data=[])


def check_classify():
    errors = []
    for name, (exc, want) in ERRORS.items():
        if apicheck.classify(exc) != want:
            errors.append(f"classify({name}) = {apicheck.classify(exc)!r}, want {want!r}")
        kind, detail = apicheck.check_key(RaisingClient(exc))
        if kind != want or not detail:
            errors.append(f"check_key({name}) = {(kind, detail)!r}")
    if apicheck.check_key(RaisingClient()) != ("ok", ""):
        errors.append("check_key with a good key should be ok")
    return errors


def check_watch():
    errors = []
    got = []
    w = apicheck.KeyWatch(RaisingClient(ERRORS["key 401"][0]), lambda k, d: got.append(k))
    w.start()
    start = time.monotonic()
    while not got and time.monotonic() - start < 2:
        time.sleep(0.01)
    w.stop()
    if got != ["key"]:
        errors.append(f"KeyWatch should check once at start: {got!r}")
    s = apicheck.seconds_until(10, datetime(2026, 12, 8, 9, 30))
    if s != 30 * 60:
        errors.append(f"seconds_until 10:00 from 9:30 = {s}")
    s = apicheck.seconds_until(10, datetime(2026, 12, 8, 10, 0))
    if s != 24 * 3600:
        errors.append(f"seconds_until 10:00 from 10:00 should be a full day, got {s}")
    return errors


def queued(coord):
    return [item[0] for item in list(coord.tts._queue.queue) if item]


def check_failed_turn():
    errors = []
    for name, want_line, flag in [("key 401", coordinator.KEY_LINE, "[api] KEY REJECTED (401)"),
                                  ("credit", coordinator.CREDIT_LINE, "[api] OUT OF CREDIT (400)"),
                                  ("no network", coordinator.OFFLINE_LINE, "[error reaching Haiku")]:
        out = []
        coord = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                         client=RaisingClient(ERRORS[name][0]), out=out.append, filler=False)
        coord.start_session()
        coord.handle_utterance(load_clip())
        if " ".join(queued(coord)) != want_line:   # speak() queues sentence by sentence
            errors.append(f"{name}: spoke {queued(coord)!r}, want {want_line!r}")
        if not any(flag in line for line in out):
            errors.append(f"{name}: no {flag!r} journal line in {out!r}")
    return errors


def check_key_check_result():
    errors = []

    def new(mode):
        out = []
        coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=RaisingClient(),
                                         out=out.append, filler=False)
        coord.mode = mode
        return coord, out

    coord, out = new("off_watch")
    coord.api_checked("key", "(401) invalid x-api-key", hour=14)
    if queued(coord) != [coordinator.KEY_LINE] or not any("[api] KEY REJECTED" in l for l in out):
        errors.append(f"Off Watch daytime: should journal and speak: {queued(coord)!r} {out!r}")
    coord.api_checked("ok", "", hour=14)
    if not any("key accepted again" in l for l in out) or coord.api_state != "ok":
        errors.append(f"recovery not journaled: {out!r}")
    for mode, hour in [("off_watch", 23), ("off_watch", 3), ("asleep", 14), ("on_watch", 14)]:
        coord, out = new(mode)
        coord.api_checked("credit", "(400) credit balance too low", hour=hour)
        if queued(coord):
            errors.append(f"{mode} at {hour}:00 should not speak: {queued(coord)!r}")
        if not any("[api] OUT OF CREDIT" in l for l in out):
            errors.append(f"{mode} at {hour}:00 should still journal: {out!r}")
    coord, out = new("off_watch")
    coord.api_checked("transient", "Connection error.", hour=14)
    if queued(coord) or coord.api_state != "ok":
        errors.append("a network failure in the key check should neither speak nor mark the key bad")
    return errors


if __name__ == "__main__":
    errors = check_classify() + check_watch() + check_failed_turn() + check_key_check_result()
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        sys.exit(1)
    print("PASS: key/credit/transient errors classified; check_key and KeyWatch report them; a failed "
          "turn speaks the matching line with a marked [api] journal line; key-check results are "
          "journaled always and spoken only in Off Watch outside quiet hours; recovery journaled")
