"""Captain Jack motion: the ambient/excursion gesture engine, live.

Implements the Motion & idle thread from docs/specification.md section
4.16(g), build step 7: runs whichever mode's gesture behavior is current
from gesture-catalog.yaml (spec 4.12) - the ambient gesture repeats
forever, excursions interrupt it at random intervals (Off Watch) or by
chance each breath (Asleep), and Off Watch also schedules idle clips
from the Wav Library (spec 4.10) into Playback. Entering Asleep via
fall_asleep() first plays the settle-to-sleep gesture, with a line from
the Asleep wav pool matching how sleep was entered (spec 4.10's "On
entering Asleep"). Sends primitive p/r/y/t/s
and b commands through serial_link.py's SerialWriter.send_head() - never
a named gesture, per Open Issues issue 7.

This ports exercise_hardware.py's already-hardware-validated gesture
logic (Baseline, resolve_move, play_gesture, the off_watch/asleep loops)
rather than redesigning it: that logic is what id-idle-breathing and
friends were tuned against (Open Issues issue 25), so behavior here
should look the same, just driven by mode changes instead of a blind
random timer, and over the real serial_link.py writer instead of a
blocking one. exercise_hardware.py has since been archived (2026-10-10,
docs/archive/exercise_hardware-2026-10-10.py); this module's own
standalone mode (below) replaces it as the hardware harness, and is the
same code the real Coordinator runs.

The Coordinator calls set_mode() on every transition; Motion picks up
the new mode at the top of its next loop iteration (gestures already in
flight finish first - preemption is still undesigned, Open Issues issue
24, same as it is for exercise_hardware.py).

On Watch runs ambient motion, plus reply-cued gestures: the Coordinator
calls play_cue() with the cue Haiku put on the reply's first line, when
that reply starts playing (spec 4.12). Facing the speaker: the Coordinator calls
turn_toward() once per utterance with doa.py's direction, which moves
the baseline yaw - so every later gesture, the squawk tilt included,
plays facing that way - until the next utterance or the end of the
conversation (spec 4.9). The wav-scheduling heuristic (one random wav per
excursion tick, Off Watch only) is a starting point, not measured.

Run standalone against the real Arduino for a quick check (no Playback,
so idle clips aren't exercised - see coordinator.py for the full thing):
    venv/bin/python motion.py [--port /dev/ttyUSB0] [--mode off_watch]
"""

import random
import threading
import time
from pathlib import Path

import yaml

import serial_link

CATALOG_PATH = Path(__file__).parent / "docs" / "gesture-catalog.yaml"
WAV_DIR = Path(__file__).parent / "wavFiles"

AXIS_RANGE = {"p": (0, 50), "r": (0, 47), "y": (0, 130)}   # match ServoControl.ino ranges
BEAK_RANGE = (0, serial_link.BEAK_RANGE)
REST_ON_STOP_MS = 1000   # Motion.stop()'s return to rest - slow enough not to jerk

ASLEEP_EXTRA_CHANCE = 0.125  # tunable; halved from 0.25 by ear, 2026-11-10 - spec 4.10
SETTLE_TO_SLEEP_ID = "sl-settle-to-sleep"
SQUAWK_TILT_ID = "fx-squawk-tilt"
STRETCH_ID = "id-neck-stretch"     # the boot greeting - see stretch()

# turn_toward() - starting values, judged by eye on the bird (2026-10-21).
MAX_TURN_DEG = 50   # furthest the head turns from center (yaw allows ~60-70)
TURN_MS = 600       # one smooth move; matches the squawk's lead-in silence
SIDE_DEG = 20       # the squawk cocks toward a speaker at least this far off center

# play_cue() - reply-cued On Watch gestures (spec 4.12, built 2026-12-08).
# A gesture with `mirror: toward|away` in the catalog plays on the side
# chosen from the speaker's direction; with no clear side (speaker within
# SIDE_DEG of center, or DoA unsure) it goes to his left - Chip's call at
# the 2026-12-08 audition for both curious tilt and skeptical lean, the
# side with the full roll range.
CENTERED_SIDE = "left"


def load_catalog() -> dict:
    return yaml.safe_load(CATALOG_PATH.read_text())


def find_gesture(catalog, lib, gesture_id):
    return next(g for g in catalog[lib] if g["id"] == gesture_id)


def find_gesture_anywhere(catalog, gesture_id):
    """A Wav's paired gesture can come from the dedicated wav_paired
    library or, as the existing Asleep examples do, directly from a mode
    library (e.g. sl-settle-to-sleep) - ids are unique across all of
    them (spec 4.12), so search each collection that could hold one."""
    for lib in ("wav_paired", "on_watch", "off_watch", "asleep"):
        for g in catalog.get(lib) or []:
            if g["id"] == gesture_id:
                return g
    raise KeyError(f"no gesture {gesture_id!r} in wav_paired or any mode library")


def cue_gestures(catalog) -> dict:
    """The On Watch gestures that carry a reply cue, as {cue: [gesture, ...]}."""
    cues = {}
    for g in catalog["on_watch"]:
        if "cue" in g:
            cues.setdefault(g["cue"], []).append(g)
    return cues


def speaker_side(toward):
    """'left'/'right' if the speaker (an angle as for turn_toward(), + = his
    right) is at least SIDE_DEG off center, else None."""
    if toward is None or abs(toward) < SIDE_DEG:
        return None
    return "right" if toward > 0 else "left"


def written_side(moves):
    """Which way a gesture tips as written: its first roll ('right' for + dr)."""
    for m in moves:
        if m.get("dr"):
            return "right" if m["dr"] > 0 else "left"
    return None


def wanted_side(mirror, toward):
    """The side a `mirror: toward|away` gesture should tip to."""
    side = speaker_side(toward)
    if side is None:
        return CENTERED_SIDE
    if mirror == "away":
        return "left" if side == "right" else "right"
    return side


def mirrored(moves):
    """Roll and yaw flipped - the same gesture on the other side."""
    return [{**m, **{k: -m[k] for k in ("dr", "dy") if k in m}} for m in moves]


def clamp(value, lo, hi):
    return max(lo, min(hi, value))


class Baseline:
    """Tracks the live pitch/roll/yaw center that gesture deltas resolve
    against - spec 4.12's "baseline," not a fixed constant."""

    def __init__(self, resting):
        self.pitch = resting["pitch"]
        self.roll = resting["roll"]
        self.yaw = resting["yaw"]


def resolve_move(move, baseline) -> str:
    """Compute the real wire command for one Move against the current
    baseline - spec 4.12: deltas resolve at send time, never baked in."""
    if "beak" in move and not any(k in move for k in ("dp", "dr", "dy", "t")):
        # Beak only (spec 4.12): a stepped close must not restart the head's ease.
        return f"b{clamp(int(move['beak']), *BEAK_RANGE)}"
    p = clamp(int(baseline.pitch + move.get("dp", 0)), *AXIS_RANGE["p"])
    r = clamp(int(baseline.roll + move.get("dr", 0)), *AXIS_RANGE["r"])
    y = clamp(int(baseline.yaw + move.get("dy", 0)), *AXIS_RANGE["y"])
    t = int(move.get("t", 100))

    cmd = ""
    if "beak" in move:
        b = clamp(int(move["beak"]), *BEAK_RANGE)
        cmd += f"b{b}"
    cmd += f"p{p}r{r}y{y}t{t}s"
    return cmd


class Motion:
    """Runs the current mode's ambient/excursion gesture loop and (Off
    Watch) schedules idle clips. set_mode() switches catalogs; takes
    effect at the top of the next loop iteration.
    """

    def __init__(self, serial_writer, player=None, catalog=None, on_send=None):
        self.serial_writer = serial_writer
        self.player = player
        self.catalog = catalog or load_catalog()
        self.baseline = Baseline(self.catalog["resting"])
        self.on_send = on_send   # testing hook: called with each resolved command
        self.mode = "off_watch"
        self._stop = threading.Event()
        self._thread = None
        self._next_excursion = 0.0
        self.excursions = True         # False: Off Watch runs ambient motion only (noise tests)
        self._last_excursion_id = None
        self._last_wav = None
        self._settle_pending = False   # set by fall_asleep(), consumed by _step_asleep()
        self._settle_context = None
        self.holding = False   # see hold()
        self._one_shot = threading.Lock()   # held while squawk_tilt() runs - see _run()
        self._cues = cue_gestures(self.catalog)
        self._last_cued = None

    def set_mode(self, mode):
        self._settle_pending = False   # a later transition cancels an unplayed settle
        self.holding = False           # a mode change always releases hold()
        if mode != "on_watch":         # the conversation's over - face front again
            self.baseline.yaw = self.catalog["resting"]["yaw"]
        if mode == "off_watch":        # a full interval before the first clip - see spec 4.10
            self._next_excursion = time.monotonic() + random.uniform(
                *self.catalog["excursion_interval_seconds"]["off_watch"])
        self.mode = mode

    def turn_toward(self, angle):
        """Face whoever just spoke: angle is Jack's own direction to them
        (doa.py's DoaTracker.direction(), + = to his right), capped at
        MAX_TURN_DEG. Moves the baseline, so it lasts - ambient motion
        and every gesture carry on around the new heading - and sends one
        TURN_MS move there now. Sent even while held, like squawk_tilt().
        Called mid-utterance too (an early turn, 2026-11-08) - coordinator.py
        keeps those moves to EARLY_STEP_DEG, which measured harmless to
        recognition (docs/log.md 4.9)."""
        turn = clamp(angle, -MAX_TURN_DEG, MAX_TURN_DEG)
        self.baseline.yaw = clamp(int(round(self.catalog["resting"]["yaw"] - turn)),
                                  *AXIS_RANGE["y"])   # yaw: + = turned left
        self._send(resolve_move({"t": TURN_MS}, self.baseline))

    def heading(self) -> int:
        """Where the head faces now, as a turn_toward() angle (+ = his right)."""
        return self.catalog["resting"]["yaw"] - self.baseline.yaw

    def hold(self, on: bool):
        """Hold the head still (on=True) until released or the mode
        changes - used while the mic is open in On Watch, since moving
        servos measurably drown out speech (docs/log.md's 4.2 history,
        2026-10-14). Takes effect between moves: a move already sent
        finishes first, since the Arduino has no "stop here" command."""
        self.holding = on

    def squawk_tilt(self, delay_s: float, squawk_s: float, toward=None):
        """Tilt the head up and cocked for the filler squawk: starts
        delay_s from now (the squawk's lead-in silence), holds for
        squawk_s, then settles back to the baseline. Runs on its own short
        thread and ignores hold() - the mic is already deaf while the
        squawk plays, so the noise costs nothing - while the main loop
        pauses its own gestures until it's done. Skipped if one is still
        running. Cocks toward the speaker when toward (their angle, as for
        turn_toward()) is at least SIDE_DEG to his left; otherwise the
        catalog's own way, to his right."""
        if not self._one_shot.acquire(blocking=False):
            return
        first, back = find_gesture_anywhere(self.catalog, SQUAWK_TILT_ID)["moves"]
        if toward is not None and toward <= -SIDE_DEG:
            first = {**first, "dr": -first.get("dr", 0)}   # roll: + = tipped right

        def run():
            try:
                if self._stop.wait(delay_s):
                    return
                self._send(resolve_move(first, self.baseline))
                time.sleep(max(first["t"] / 1000.0, squawk_s))
                self._send(resolve_move(back, self.baseline))
                time.sleep(back["wait_ms"] / 1000.0)
            finally:
                self._one_shot.release()

        threading.Thread(target=run, name="squawk-tilt", daemon=True).start()

    def stretch(self):
        """The neck stretch (id-neck-stretch) once, now, as a one-shot like
        squawk_tilt() - the boot greeting (CLAUDE.md item 11). The main
        loop's own motion, including a pending settle-to-sleep, waits until
        it's done. Skipped if another one-shot is running."""
        if not self._one_shot.acquire(blocking=False):
            return
        moves = find_gesture_anywhere(self.catalog, STRETCH_ID)["moves"]

        def run():
            try:
                for move in moves:
                    if self._stop.is_set():
                        return
                    self._send(resolve_move(move, self.baseline))
                    time.sleep(move["wait_ms"] / 1000.0)
            finally:
                self._one_shot.release()

        threading.Thread(target=run, name="stretch", daemon=True).start()

    def knows_cue(self, cue) -> bool:
        return cue in self._cues

    def pick_cued(self, cue, toward=None):
        """Choose the gesture for a reply cue: (gesture id, moves, mirrored),
        or None for a cue not in the catalog. Where a cue has several
        gestures, one at random, never the same one twice running. Head
        only - beak-sync owns the beak while Jack talks (spec 4.12)."""
        choices = self._cues.get(cue)
        if not choices:
            return None
        pick = random.choice([g for g in choices if g["id"] != self._last_cued] or choices)
        self._last_cued = pick["id"]
        moves = [{k: v for k, v in m.items() if k != "beak"} for m in pick["moves"]]
        flip = False
        if pick.get("mirror") in ("toward", "away"):
            flip = written_side(moves) not in (None, wanted_side(pick["mirror"], toward))
            if flip:
                moves = mirrored(moves)
        return pick["id"], moves, flip

    def play_cue(self, cue, toward=None) -> str:
        """Play a reply-cued gesture now (spec 4.12) as a one-shot, like
        squawk_tilt(), relative to the current baseline - so it layers on
        any turn toward the speaker already made. toward is the speaker's
        angle, for `mirror:` gestures. Returns a line for the journal."""
        picked = self.pick_cued(cue, toward)
        if picked is None:
            return f'unknown cue "{cue}" - not played'
        gesture_id, moves, flip = picked
        if not self._one_shot.acquire(blocking=False):
            return f"{cue} -> {gesture_id} - skipped, another one-shot running"

        def run():
            try:
                for move in moves:
                    if self._stop.is_set():
                        return
                    self._send(resolve_move(move, self.baseline))
                    time.sleep(move["wait_ms"] / 1000.0)
            finally:
                self._one_shot.release()

        threading.Thread(target=run, name="cued-gesture", daemon=True).start()
        return f"{cue} -> {gesture_id}{' (mirrored)' if flip else ''}"

    def fall_asleep(self, context=None):
        """Enter Asleep, settling in first (spec 4.10, "On entering
        Asleep"). context names how sleep was entered, picking the wav
        pool: "goodnight_phrase" (the "Goodnight, Jack" phrase),
        "idle_timeout" (Off Watch's 30-minute timeout), or None for
        Haiku's MODE: NAP - no wav then, since Jack's own live reply
        already said goodnight moments earlier."""
        self.set_mode("asleep")
        self._settle_context = context
        self._settle_pending = True

    def start(self):
        self._thread = threading.Thread(target=self._run, name="motion", daemon=True)
        self._thread.start()

    def stop(self):
        """Stop, then return the head and beak to rest. Closing the serial
        port used to reset the Arduino, which did this as a side effect;
        it no longer does (serial_link.py, 2026-10-15). Call before the
        SerialWriter's own stop(), which sends what's still queued."""
        self._stop.set()
        if self._thread:
            self._thread.join()
        resting = self.catalog["resting"]
        self._send(resolve_move({"beak": resting["beak"], "t": REST_ON_STOP_MS}, Baseline(resting)))

    # --- gesture playback ---

    def _send(self, cmd):
        if self.on_send:
            self.on_send(cmd)
        self.serial_writer.send_head(cmd)

    def play_gesture(self, gesture):
        for move in gesture["moves"]:
            # A one-shot (squawk tilt, cued gesture, stretch) owns the head
            # while it runs: stop here rather than send a move over it. The
            # ambient sway's moves are 2.5s apart, so checking only between
            # whole gestures (_run) let one land mid-one-shot (2026-12-08).
            if self.holding or self._one_shot.locked():
                return
            self._send(resolve_move(move, self.baseline))
            time.sleep(move["wait_ms"] / 1000.0)

    # --- idle wav scheduling (Off Watch only - spec 4.10) ---

    def play_random_wav(self, lib):
        wavs = self.catalog.get("wavs", {}).get(lib) or []
        if not wavs or self.player is None:
            return
        choices = [w for w in wavs if w["file"] != self._last_wav] or wavs
        pick = random.choice(choices)
        self._last_wav = pick["file"]
        path = WAV_DIR / pick["file"]
        if path.exists():
            self.player.play_file(path)
        gesture_id = pick.get("gesture")
        if gesture_id:
            self.play_gesture(find_gesture_anywhere(self.catalog, gesture_id))

    def settle_into_sleep(self, context):
        """The settle-to-sleep gesture, with one random existing wav
        from the Asleep pool for this context playing alongside it. A
        listed file that doesn't exist yet (e.g. SleepyMumble.wav, still
        to be recorded) is skipped rather than settling in silence."""
        pool = [w for w in self.catalog.get("wavs", {}).get("asleep") or []
                if context is not None and w.get("context") == context
                and (WAV_DIR / w["file"]).exists()]
        gesture_id = SETTLE_TO_SLEEP_ID
        if pool and self.player is not None:
            choices = [w for w in pool if w["file"] != self._last_wav] or pool
            pick = random.choice(choices)
            self._last_wav = pick["file"]
            self.player.play_file(WAV_DIR / pick["file"])
            gesture_id = pick.get("gesture", SETTLE_TO_SLEEP_ID)
        self.play_gesture(find_gesture_anywhere(self.catalog, gesture_id))

    # --- per-mode steps, one ambient cycle at a time so set_mode() is
    # noticed promptly between gestures ---

    def _step_on_watch(self):
        ambient = find_gesture(self.catalog, "on_watch", self.catalog["ambient"]["on_watch"])
        self.play_gesture(ambient)
        # Reply-cued gestures arrive as one-shots (play_cue()); DoA- or
        # emotion-triggered excursions of Motion's own: not implemented.

    def _step_off_watch(self):
        lib = "off_watch"
        ambient = find_gesture(self.catalog, lib, self.catalog["ambient"][lib])
        self.play_gesture(ambient)
        if self.mode != lib:
            return
        if self.excursions and time.monotonic() >= self._next_excursion:
            excursions = [g for g in self.catalog[lib] if g["id"] != ambient["id"]]
            choices = [g for g in excursions if g["id"] != self._last_excursion_id] or excursions
            pick = random.choice(choices)
            self.play_gesture(pick)
            self._last_excursion_id = pick["id"]
            lo, hi = self.catalog["excursion_interval_seconds"][lib]
            self._next_excursion = time.monotonic() + random.uniform(lo, hi)
            self.play_random_wav(lib)   # one clip per excursion tick - starting point, not measured

    def _step_asleep(self):
        lib = "asleep"
        if self._settle_pending:
            self._settle_pending = False
            self.settle_into_sleep(self._settle_context)
            if self.mode != lib:
                return
        ambient_id = self.catalog["ambient"][lib]
        ambient = find_gesture(self.catalog, lib, ambient_id)
        skip = {ambient_id, "sl-waking-up", "sl-settle-to-sleep"}
        extras = [g for g in self.catalog[lib] if g["id"] not in skip]
        self.play_gesture(ambient)
        if self.mode != lib:
            return
        if extras and random.random() < ASLEEP_EXTRA_CHANCE:
            choices = [g for g in extras if g["id"] != self._last_excursion_id] or extras
            pick = random.choice(choices)
            self.play_gesture(pick)
            self._last_excursion_id = pick["id"]

    def _run(self):
        while not self._stop.is_set():
            mode = self.mode
            if self.holding or self._one_shot.locked():
                time.sleep(0.05)
            elif mode == "on_watch":
                self._step_on_watch()
            elif mode == "off_watch":
                self._step_off_watch()
            elif mode == "asleep":
                self._step_asleep()
            else:
                time.sleep(0.2)


def main():
    import argparse

    import serial_link

    parser = argparse.ArgumentParser(description=__doc__,
                                      formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", default=serial_link.PORT)
    parser.add_argument("--mode", default="off_watch", choices=["on_watch", "off_watch", "asleep"])
    parser.add_argument("--seconds", type=float, default=30.0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    writer = serial_link.SerialWriter(now_fn=time.monotonic, port=args.port, dry_run=args.dry_run,
                                       on_send=lambda cmd: print(f"  -> {cmd}"))
    writer.start()
    motion = Motion(writer, on_send=lambda cmd: None)
    motion.set_mode(args.mode)
    print(f"Running {args.mode} motion for {args.seconds:g}s (no Playback - gestures only)...")
    motion.start()
    try:
        time.sleep(args.seconds)
    finally:
        motion.stop()
        writer.stop()


if __name__ == "__main__":
    main()
