"""Telling a bad API key apart from a network blip (spec 4.17, Chip 2026-12-08).

Every failed Haiku call used to get the same "try me again in a bit" line,
which is wrong for an expired or revoked key or an empty account: retrying
never helps, and nobody learns that Chip has to act. classify() sorts an
anthropic exception into:
  "key"       - the key is rejected (401) or lacks permission (403)
  "credit"    - the account is out of credit (a 400 saying so)
  "transient" - anything else: no network, overloaded, rate-limited, 5xx
check_key() asks the API for its model list - costs nothing, and fails the
same way a reply would on a bad key - and returns "ok" or one of the above.
KeyWatch runs check_key() at startup and then daily at CHECK_HOUR, reporting
each result through a callback (the Coordinator turns bad ones into a line
spoken in character). Anthropic already emails before a key expires; this
is the in-persona backup.
"""

import threading
import time
from datetime import datetime, timedelta

import anthropic

CHECK_HOUR = 10   # daily re-check, local time: outside quiet hours, people about


def classify(exc) -> str:
    if isinstance(exc, (anthropic.AuthenticationError, anthropic.PermissionDeniedError)):
        return "key"
    if isinstance(exc, anthropic.BadRequestError) and "credit balance" in str(exc).lower():
        return "credit"
    return "transient"


def describe(exc) -> str:
    """Short detail for the journal: status code (if any) and message."""
    code = getattr(exc, "status_code", None)
    msg = getattr(exc, "message", None) or str(exc)
    return f"({code}) {msg}" if code else msg


def check_key(client) -> tuple[str, str]:
    """("ok", "") or (kind, detail) - see classify()."""
    try:
        client.models.list(limit=1)
    except anthropic.APIError as e:
        return classify(e), describe(e)
    return "ok", ""


def seconds_until(hour: int, now: datetime) -> float:
    """Seconds from now until the next hour:00 local time."""
    nxt = now.replace(hour=hour, minute=0, second=0, microsecond=0)
    if nxt <= now:
        nxt += timedelta(days=1)
    return (nxt - now).total_seconds()


class KeyWatch:
    """Checks the key once now, then every day at CHECK_HOUR; calls
    on_result(kind, detail) from its own thread after each check."""

    def __init__(self, client, on_result, hour=CHECK_HOUR):
        self.client = client
        self.on_result = on_result
        self.hour = hour
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        self._thread = threading.Thread(target=self._run, name="key-watch", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()

    def _run(self):
        while not self._stop.is_set():
            self.on_result(*check_key(self.client))
            if self._stop.wait(seconds_until(self.hour, datetime.now())):
                return
            time.sleep(1)   # past the hour mark, so the next wait is a full day
