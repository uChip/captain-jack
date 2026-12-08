"""Re-runnable test for docs/tests.md: "Reply-cued gestures".

Automatic, no hardware, no API. Checks the pieces of spec 4.12's reply-cued
On Watch gestures (built 2026-12-08):
  - SpeechStreamer reads a leading `GESTURE: <cue>` line off in any chunk
    size, never speaks it, reports it as placed; a GESTURE line anywhere
    else is stripped and reported as misplaced, without ending speech; a
    second one in the same stretch is misplaced; after flush() (a tool
    call) a new stretch may carry its own; `GESTURE: NONE` is silent;
  - split_gesture_lines()/take_turn() strip every GESTURE line, so a
    misplaced one can't hide MEMORY:/MODE: or reach the spoken text, and
    Turn.gesture carries the first cue;
  - Motion.pick_cued(): one of a cue's gestures at random, never the same
    twice running; head only; `mirror: toward` tips toward the speaker's
    side and `mirror: away` away from it, both to his left when there's no
    clear side (Chip, 2026-12-08); unknown cues give None;
  - Motion.play_cue() sends the gesture against the current baseline (a
    DoA turn included) as a one-shot, and is skipped while another runs;
  - the ambient loop sends nothing while a one-shot holds the head;
  - the real catalog's cues are exactly the ones identity.md offers Haiku,
    none of their gestures moves the beak, and `mirror:` values are valid.

Run: venv/bin/python tests/test_gesture_cues.py
"""

import re
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent.parent))

import motion  # noqa: E402
from orchestrate import IDENTITY_PATH, SpeechStreamer, split_gesture_lines, take_turn  # noqa: E402


class FakeWriter:
    def __init__(self):
        self.sent = []

    def send_head(self, cmd):
        self.sent.append(cmd)


def stream(reply, size, lead=None):
    """Feed reply in chunks of size; returns (sentences, cues). lead: text
    streamed first, then a tool call (flush()), as in a home-automation turn."""
    said, cues = [], []
    s = SpeechStreamer(said.append, lambda c, placed: cues.append((c, placed)))
    for part in ([lead] if lead else []) + [reply]:
        for i in range(0, len(part), size):
            s.feed(part[i:i + size])
        if part is lead:
            s.flush()
    s.finish()
    return said, cues


def check_streamer():
    errors = []
    cases = [
        # (reply, sentences, cues)
        ("GESTURE: nod\nAye, that be right, Captain. A fine idea indeed!\nMODE: NONE\nMEMORY: NONE",
         ["Aye, that be right, Captain.", "A fine idea indeed!"], [("nod", True)]),
        ("gesture: Surprised!\n\nBlow me down, a talking toaster?\nMODE: NONE\nMEMORY: NONE",
         ["Blow me down, a talking toaster?"], [("surprised", True)]),
        ("Aye, that be a fine plan, matey.\nGESTURE: nod\nLet's set sail at dawn, then.\nMODE: NONE\nMEMORY: NONE",
         ["Aye, that be a fine plan, matey.", "Let's set sail at dawn, then."], [("nod", False)]),
        ("GESTURE: nod\nGESTURE: excited\nAye, a treasure map, Captain!\nMODE: NONE\nMEMORY: NONE",
         ["Aye, a treasure map, Captain!"], [("nod", True), ("excited", False)]),
        ("GESTURE: NONE\nJust chatting, Captain, nothing more.\nMODE: NONE\nMEMORY: NONE",
         ["Just chatting, Captain, nothing more."], []),
        ("Nothing to show here, just a plain reply, matey.\nMODE: NONE\nMEMORY: NONE",
         ["Nothing to show here, just a plain reply, matey."], []),
    ]
    for reply, want_said, want_cues in cases:
        for size in (1, 2, 3, 5, 8, 13, len(reply)):
            said, cues = stream(reply, size)
            if said != want_said or cues != want_cues:
                errors.append(f"streamer, chunk {size}, {reply[:30]!r}: said {said!r}, cues {cues!r}")
                break
    # A tool call: the cue for the result goes after the lead-in, in a new stretch.
    reply = "GESTURE: proud\nDone, the office light be shining bright!\nMODE: NONE\nMEMORY: NONE"
    for size in (1, 4, 7):
        said, cues = stream(reply, size, lead="Leave it to me, matey.")
        if cues != [("proud", True)] or "GESTURE" in " ".join(said) or len(said) != 2:
            errors.append(f"tool-turn cue, chunk {size}: said {said!r}, cues {cues!r}")
    # A GESTURE line that is the whole of what arrived (no newline before the end).
    said, cues = stream("GESTURE: thinking", 1)
    if said or cues != [("thinking", True)]:
        errors.append(f"bare GESTURE line at the end: said {said!r}, cues {cues!r}")
    return errors


class FakeClient:
    def __init__(self, reply):
        self.messages = SimpleNamespace(
            create=lambda **kw: SimpleNamespace(content=[SimpleNamespace(type="text", text=reply)]))


def check_whole_reply():
    errors = []
    rest, cues = split_gesture_lines("Aye matey.\nMODE: NAP\nMEMORY: NONE\nGESTURE: nod")
    if cues != ["nod"] or "GESTURE" in rest:
        errors.append(f"split_gesture_lines: {rest!r}, {cues!r}")
    import tempfile, shutil
    from orchestrate import TEMPLATE_DIR
    scratch = Path(tempfile.mkdtemp(prefix="jack-gesture-"))
    shutil.copy(TEMPLATE_DIR / "memory.md", scratch / "memory.md")
    shutil.copy(IDENTITY_PATH, scratch / "identity.md")
    for reply, want_cue, want_mode in [
        ("GESTURE: skeptical\nA parrot that can't fly? I doubt it, matey.\nMODE: NONE\nMEMORY: NONE",
         "skeptical", None),
        ("Off to me hammock, then.\nMODE: NAP\nMEMORY: NONE\nGESTURE: nod", "nod", "NAP"),
        ("Just a plain reply, Captain.\nMODE: NONE\nMEMORY: NONE", None, None),
        ("GESTURE: thinking\n\nSnow in Sun Lakes? Unlikely, Captain.\n\nMODE: NONE\nMEMORY: NONE",
         "thinking", None),
    ]:
        turn = take_turn(FakeClient(reply), [], "hello", memory_dir=scratch)
        if turn.gesture != want_cue or turn.mode != want_mode or "GESTURE" in turn.spoken \
                or turn.spoken != turn.spoken.strip() \
                or "MODE" in turn.spoken or "MEMORY" in turn.spoken:
            errors.append(f"take_turn on {reply[:30]!r}: {turn!r}")
    return errors


def check_pick_cued():
    errors = []
    m = motion.Motion(FakeWriter(), catalog=motion.load_catalog())
    if m.pick_cued("wink") is not None:
        errors.append("an unknown cue should pick nothing")
    picks = [m.pick_cued("nod")[0] for _ in range(20)]
    if any(a == b for a, b in zip(picks, picks[1:])) or set(picks) != {"em-affirmation-nod", "cv-agreement-motion"}:
        errors.append(f"nod should alternate between its two gestures: {picks!r}")
    # curious tilt is written tipping right (+dr): toward the speaker, left when centered.
    for toward, flip in [(40, False), (-40, True), (None, True), (5, True), (-5, True)]:
        gid, moves, mirrored = m.pick_cued("curious", toward)
        if gid != "em-curious-tilt" or mirrored != flip or (moves[0]["dr"] < 0) != flip:
            errors.append(f"curious toward {toward}: {gid} mirrored={mirrored} first={moves[0]}")
    # skeptical lean is written tipping left (-dr): away from the speaker, left when centered.
    for toward, flip in [(40, False), (-40, True), (None, False), (10, False)]:
        gid, moves, mirrored = m.pick_cued("skeptical", toward)
        if gid != "em-skeptical-lean" or mirrored != flip or (moves[0]["dr"] > 0) != flip:
            errors.append(f"skeptical toward {toward}: {gid} mirrored={mirrored} first={moves[0]}")
    # No mirror key: always as written.
    gid, moves, mirrored = m.pick_cued("shake", -40)
    if mirrored:
        errors.append("a gesture without mirror: should never be mirrored")
    return errors


TEST_CATALOG = {
    "resting": {"pitch": 35, "roll": 30, "yaw": 70, "beak": 48},
    "ambient": {"on_watch": "ow-amb", "off_watch": "amb", "asleep": "sl-amb"},
    "excursion_interval_seconds": {"off_watch": [0, 0]},
    "on_watch": [
        {"id": "ow-amb", "name": "Ambient", "moves": [{"dp": 3, "t": 10, "wait_ms": 30},
                                                       {"dp": -3, "t": 10, "wait_ms": 30}]},
        {"id": "cue-a", "name": "A", "cue": "nod", "moves": [{"dp": -10, "dr": 5, "beak": 0, "t": 10, "wait_ms": 1},
                                                            {"t": 10, "wait_ms": 1}]},
    ],
    "off_watch": [{"id": "amb", "name": "Ambient", "moves": [{"t": 10, "wait_ms": 1}]}],
    "asleep": [{"id": "sl-amb", "name": "Ambient", "moves": [{"t": 10, "wait_ms": 1}]}],
    "wav_paired": [],
    "wavs": {"on_watch": [], "off_watch": [], "asleep": []},
}


def wait_one_shot(m):
    start = time.monotonic()
    while m._one_shot.locked() and time.monotonic() - start < 2:
        time.sleep(0.01)


def check_play_cue():
    errors = []
    writer = FakeWriter()
    m = motion.Motion(writer, catalog=TEST_CATALOG)
    m.turn_toward(30)   # baseline yaw 70 -> 40
    writer.sent.clear()
    line = m.play_cue("nod", 30)
    wait_one_shot(m)
    want = ["p25r35y40t10s", "p35r30y40t10s"]   # head only: the gesture's beak value dropped
    if writer.sent != want or line != "nod -> cue-a":
        errors.append(f"play_cue sent {writer.sent!r} ({line!r}), want {want!r}")
    if m.play_cue("wink") != 'unknown cue "wink" - not played':
        errors.append("play_cue should report an unknown cue")
    m._one_shot.acquire()
    writer.sent.clear()
    line = m.play_cue("nod")
    m._one_shot.release()
    if writer.sent or "skipped" not in line:
        errors.append(f"play_cue while a one-shot runs should skip: {line!r}, sent {writer.sent!r}")
    return errors


def check_ambient_yields():
    """play_gesture() sends nothing while a one-shot holds the head."""
    errors = []
    writer = FakeWriter()
    m = motion.Motion(writer, catalog=TEST_CATALOG)
    m._one_shot.acquire()
    m.play_gesture(motion.find_gesture(TEST_CATALOG, "on_watch", "ow-amb"))
    m._one_shot.release()
    if writer.sent:
        errors.append(f"ambient moves sent over a one-shot: {writer.sent!r}")
    # And mid-gesture: a one-shot starting between ambient moves stops the rest.
    writer.sent.clear()
    t = threading.Timer(0.01, m._one_shot.acquire)
    t.start()
    m.play_gesture(motion.find_gesture(TEST_CATALOG, "on_watch", "ow-amb"))
    t.join()
    m._one_shot.release()
    if len(writer.sent) != 1:
        errors.append(f"ambient should stop once a one-shot starts mid-gesture: {writer.sent!r}")
    return errors


def check_real_catalog():
    errors = []
    catalog = motion.load_catalog()
    cues = motion.cue_gestures(catalog)
    section = IDENTITY_PATH.read_text().split("## Showing a feeling", 1)[1].split("\n## ", 1)[0]
    offered = set(re.findall(r"^- `(\w+)` — ", section, re.MULTILINE))
    if set(cues) != offered:
        errors.append(f"catalog cues {sorted(cues)} != identity.md's {sorted(offered)}")
    for cue, gestures in cues.items():
        for g in gestures:
            if any("beak" in mv for mv in g["moves"]):
                errors.append(f"{g['id']} (cue {cue}) moves the beak - beak-sync owns it while Jack talks")
            if "mirror" in g and g["mirror"] not in ("toward", "away"):
                errors.append(f"{g['id']}: mirror must be toward or away, not {g['mirror']!r}")
            if "mirror" in g and motion.written_side(g["moves"]) is None:
                errors.append(f"{g['id']}: mirror set but the gesture has no roll to mirror")
    for lib in ("off_watch", "asleep", "wav_paired"):
        for g in catalog.get(lib, []):
            if "cue" in g:
                errors.append(f"{g['id']} in {lib} has a cue - cues are On Watch only")
    return errors


if __name__ == "__main__":
    errors = (check_streamer() + check_whole_reply() + check_pick_cued() + check_play_cue()
              + check_ambient_yields() + check_real_catalog())
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        sys.exit(1)
    print("PASS: GESTURE lines are read off and never spoken (placed, misplaced, NONE, tool-turn "
          "stretches, any chunk size); whole-reply stripping keeps MODE:/MEMORY: intact; cues pick "
          "their gestures without repeats, head only, mirrored toward/away the speaker (left when "
          "centered); play_cue layers on the baseline and skips while a one-shot runs; ambient "
          "yields to one-shots; catalog cues match identity.md")
