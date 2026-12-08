"""Re-runnable test for docs/tests.md: "On Watch gesture audition".

Manual, on the real bird, Chip watching. Written 2026-12-08 for spec 4.12
"Before building", step 2: the 11 gestures that will carry reply cues
have never been watched on the bird. Each is run from rest and from a DoA
turn to each side (where On Watch gestures really start), with the test
number, gesture and starting side announced aloud. Tune what's seen in
docs/gesture-catalog.yaml and rerun with --only.

Needs the serial port and audio device, so stop the service first:
    sudo systemctl stop captain-jack

Run: venv/bin/python tests/audition_on_watch.py
         [--port /dev/ttyUSB0] [--lead-in 10] [--reps 2] [--gap 1.5]
         [--only 3,em-negation-shake] [--sides center,left,right]
         [--mirror] [--list]

--mirror plays each gesture with roll and yaw flipped (spec 4.12's
`mirror: true`), to judge the other side by eye; checklist item 2.
--list prints each gesture's serial commands per starting side, marks any
move cut off at a servo limit, and touches no hardware.
"""

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import motion as motion_mod  # noqa: E402
import serial_link  # noqa: E402
from motion import AXIS_RANGE, MAX_TURN_DEG, TURN_MS, Baseline, find_gesture, load_catalog, resolve_move  # noqa: E402

# Spec 4.12's cue vocabulary, in that order: (cue, gesture id, spoken name).
CUED = [
    ("nod", "em-affirmation-nod", "affirmation nod"),
    ("nod", "cv-agreement-motion", "agreement motion"),
    ("shake", "em-negation-shake", "negation shake"),
    ("shake", "cv-disagreement-motion", "disagreement motion"),
    ("curious", "em-curious-tilt", "curious tilt"),
    ("curious", "ex-head-cock", "head cock"),
    ("skeptical", "em-skeptical-lean", "skeptical lean"),
    ("excited", "em-excited-bob", "excited bob"),
    ("thinking", "em-thinking-sway", "thinking sway"),
    ("proud", "ex-showmanship-bob", "showmanship bob"),
    ("surprised", "em-alert-perk", "alert perk"),
]

# Starting sides, as a turn_toward() angle (+ = speaker on Jack's right).
SIDES = {"center": 0, "left": -MAX_TURN_DEG, "right": MAX_TURN_DEG}
SIDE_WORDS = {"center": "from center", "left": "turned to his left", "right": "turned to his right"}

BOOT_S = 6.0      # SerialWriter waits out the Arduino's boot before sending
TURN_SETTLE_S = 1.0   # after the DoA-style turn finishes, before the gesture


def mirrored(moves):
    return [{**m, **{k: -m[k] for k in ("dr", "dy") if k in m}} for m in moves]


def baseline_for(resting, side):
    """The baseline Motion.turn_toward() would leave for this side."""
    b = Baseline(resting)
    b.yaw = motion_mod.clamp(int(round(resting["yaw"] - SIDES[side])), *AXIS_RANGE["y"])
    return b


def clipped(move, base):
    """Axes this move asks for beyond a servo limit, as 'p55->50' notes."""
    notes = []
    for axis, key, center in (("p", "dp", base.pitch), ("r", "dr", base.roll), ("y", "dy", base.yaw)):
        want = center + move.get(key, 0)
        lo, hi = AXIS_RANGE[axis]
        if not lo <= want <= hi:
            notes.append(f"{axis}{want}->{motion_mod.clamp(want, lo, hi)}")
    return notes


def pick(only):
    tests = list(enumerate(CUED, 1))
    if not only:
        return tests
    wanted = set(only.split(","))
    return [t for t in tests if str(t[0]) in wanted or t[1][1] in wanted]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", default=serial_link.PORT)
    ap.add_argument("--lead-in", type=float, default=10.0)
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--gap", type=float, default=1.5)
    ap.add_argument("--only", help="comma-separated test numbers or gesture ids")
    ap.add_argument("--sides", default="center,left,right")
    ap.add_argument("--mirror", action="store_true")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    catalog = load_catalog()
    resting = catalog["resting"]
    sides = args.sides.split(",")
    for s in sides:
        if s not in SIDES:
            ap.error(f"unknown side {s!r} (use center, left, right)")
    tests = pick(args.only)
    moves_of = {}
    for _, (_, gid, _) in tests:
        moves = find_gesture(catalog, "on_watch", gid)["moves"]
        moves_of[gid] = mirrored(moves) if args.mirror else moves

    if args.list:
        for i, (cue, gid, _) in tests:
            print(f"{i:2d} {gid} (cue: {cue}){' MIRRORED' if args.mirror else ''}")
            for s in sides:
                base = baseline_for(resting, s)
                cells = []
                for m in moves_of[gid]:
                    note = clipped(m, base)
                    cells.append(resolve_move(m, base) + (f" [CUT {' '.join(note)}]" if note else ""))
                print(f"     {s:6s} " + "  ".join(cells))
        return

    # Imported here so --list needs no audio libraries or models.
    from playback import Playback
    from tts import TTS

    print("Rendering spoken labels...", flush=True)
    tts = TTS(on_audio=lambda *a, **k: None)
    extra = ", mirrored" if args.mirror else ""
    labels = {i: tts.synthesize(f"Test {i}. {name}{extra}.") for i, (_, _, name) in tests}
    side_labels = {s: tts.synthesize(SIDE_WORDS[s].capitalize() + ".") for s in sides}

    print(f"Starting in {args.lead_in:g}s...", flush=True)
    time.sleep(args.lead_in)

    player = Playback()
    writer = serial_link.SerialWriter(now_fn=time.monotonic, port=args.port)
    writer.start()
    bird = motion_mod.Motion(writer, catalog=catalog, on_send=lambda c: None)
    player.start()
    time.sleep(BOOT_S)

    def say(clip):
        player.play(clip)
        player.wait_played(timeout=15)

    try:
        for i, (cue, gid, _) in tests:
            print(f"{i:2d} {gid} (cue: {cue})", flush=True)
            say(labels[i])
            for s in sides:
                base = baseline_for(resting, s)
                writer.send_head(resolve_move({"t": TURN_MS}, base))
                say(side_labels[s])
                time.sleep(TURN_SETTLE_S)
                cut = sorted({n for m in moves_of[gid] for n in clipped(m, base)})
                print(f"     {s}" + (f"  (cut off: {' '.join(cut)})" if cut else ""), flush=True)
                for _ in range(args.reps):
                    for m in moves_of[gid]:
                        writer.send_head(resolve_move(m, base))
                        time.sleep(m["wait_ms"] / 1000.0)
                    time.sleep(args.gap)
            writer.send_head(resolve_move({"t": TURN_MS}, Baseline(resting)))
            time.sleep(TURN_MS / 1000.0 + 0.5)
    finally:
        bird.stop()
        player.stop()
        writer.stop()


if __name__ == "__main__":
    main()
