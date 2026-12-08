"""Re-runnable test for docs/tests.md: "Coordinator turn".

Part 1 (automatic, no hardware, no API): builds a Coordinator on a
scratch copy of memory/ with a fake Haiku client, then feeds it the
recorded utterance tests/data/quick_brown_fox_ch1.wav as if the Listener
had just heard it. Checks:
  - wake starts an On Watch session; the timeout ends it;
  - the utterance is transcribed and sent to Haiku as the user turn;
  - Jack's reply is output with its MEMORY: line split off, and the
    proposed memory is saved to the scratch copy, never the real file;
  - noise is answered with "didn't catch that" and never sent to Haiku;
  - the Whisper spelling hint names the household members.

Part 2 (--live, real Haiku API, a fraction of a cent): the same
utterance through the real API, still on scratch memory. Checks Jack
replies with something non-empty.

Run: venv/bin/python tests/test_coordinator.py [--live]
"""

import sys
import wave
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
import coordinator  # noqa: E402
from orchestrate import MEMORY_PATH, TEMPLATE_DIR  # noqa: E402

CLIP = Path(__file__).parent / "data" / "quick_brown_fox_ch1.wav"


class FakeStream:
    """Stands in for anthropic's MessageStream: yields the canned reply
    one character at a time, the strictest test of boundary-detection
    across chunks - a real streamed reply can split anywhere."""

    def __init__(self, reply):
        self.reply = reply

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    @property
    def text_stream(self):
        return iter(self.reply)

    def get_final_text(self):
        return self.reply


class FakeClient:
    """Stands in for anthropic.Anthropic(): records requests, returns a canned reply."""

    def __init__(self, reply):
        self.reply = reply
        self.requests = []
        self.messages = SimpleNamespace(create=self._create, stream=self._stream)

    def _create(self, **kwargs):
        self.requests.append(kwargs)
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=self.reply)])

    def _stream(self, **kwargs):
        self.requests.append(kwargs)
        return FakeStream(self.reply)


def load_clip():
    with wave.open(str(CLIP)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)


def check_offline():
    errors = []
    real = [p for p in (MEMORY_PATH, TEMPLATE_DIR / "memory.md") if p.exists()]
    real_before = [p.read_text() for p in real]
    scratch = coordinator.scratch_memory_copy()
    out = []
    client = FakeClient("Arr, a nimble fox indeed!\nMEMORY: [joke] Test fox fact (coordinator test)")
    coord = coordinator.Coordinator(scratch, client=client, out=out.append)

    names = coord.stt.prompt or ""
    for name in ("Chip", "Kath", "Liz"):
        if name not in names:
            errors.append(f"Whisper spelling hint missing {name}: {names!r}")

    coord.start_session()
    if coord.mode != "on_watch":
        errors.append("start_session() didn't enter On Watch")

    coord.handle_utterance(load_clip())
    if len(client.requests) != 1:
        errors.append(f"expected 1 Haiku call, got {len(client.requests)}")
    else:
        sent = client.requests[0]["messages"][0]["content"].lower()
        if "lazy dog" not in sent:
            errors.append(f"Haiku was sent {sent!r}, not the transcript")
    text = "\n".join(out)
    if "Jack: Arr, a nimble fox indeed!" not in text or "MEMORY:" in text.split("Jack:")[-1].split("\n")[0]:
        errors.append(f"reply not output cleanly: {text!r}")
    if "Test fox fact (coordinator test)" not in (scratch / "memory.md").read_text():
        errors.append("memory not saved to the scratch copy")
    if [p.read_text() for p in real] != real_before:
        errors.append("the REAL memory.md was modified")

    noise = np.tile(load_clip()[:int(0.55 * 16000)], 4)     # room noise before speech
    coord.handle_utterance(noise)
    if len(client.requests) != 1:
        errors.append("noise was sent to Haiku")
    if coordinator.DIDNT_CATCH not in out[-1]:
        errors.append(f"noise not answered with didn't-catch-that: {out[-1]!r}")

    coord.end_session("test")
    if coord.mode != "off_watch":
        errors.append("end_session() didn't return to Off Watch")
    return errors


def check_state_machine():
    """Exercises the Sleep-Mode State Machine (spec 4.11) end to end
    through _handle_event()/_handle_timeout() - the same dispatch run()
    uses - without starting any real audio threads."""
    errors = []

    def new_coord(reply):
        client = FakeClient(reply)
        return coordinator.Coordinator(coordinator.scratch_memory_copy(), client=client,
                                        out=lambda *a: None)

    # MODE: END_SESSION, applied once the reply "finishes playing" (reply_done).
    coord = new_coord("Fair winds, matey!\nMODE: END_SESSION\nMEMORY: NONE")
    coord.start_session()
    coord.handle_utterance(load_clip())
    if coord.mode != "on_watch":
        errors.append("handle_utterance shouldn't switch mode before reply_done")
    coord._handle_event("reply_done", None)
    if coord.mode != "off_watch":
        errors.append(f"MODE: END_SESSION should end the session, got mode={coord.mode!r}")
    if coord.deadline is None:
        errors.append("Off Watch should start its 30-minute nap timeout")

    # MODE: NAP, same mechanism, -> Asleep instead.
    coord = new_coord("Sleepy now, goodnight!\nMODE: NAP\nMEMORY: NONE")
    coord.start_session()
    coord.handle_utterance(load_clip())
    coord._handle_event("reply_done", None)
    if coord.mode != "asleep":
        errors.append(f"MODE: NAP should start a nap, got mode={coord.mode!r}")
    if coord.deadline is not None:
        errors.append("Asleep should have no timeout deadline")

    # Waking from Asleep goes straight to On Watch, never through Off Watch.
    coord._handle_event("wake", None)
    if coord.mode != "on_watch":
        errors.append(f"wake from Asleep should enter On Watch directly, got mode={coord.mode!r}")

    # No MODE: tag -> the ordinary 2-minute On Watch timer, mode unchanged.
    coord = new_coord("Just chatting, Captain.\nMODE: NONE\nMEMORY: NONE")
    coord.start_session()
    coord.handle_utterance(load_clip())
    coord._handle_event("reply_done", None)
    if coord.mode != "on_watch":
        errors.append("MODE: NONE shouldn't change mode")
    if coord.deadline is None:
        errors.append("MODE: NONE should still (re)start the 2-minute timer")

    # The sleep-phrase stand-in only takes effect from Off Watch...
    coord._handle_event("reply_done", None)   # already on_watch/no pending mode - harmless
    coord.end_session("test")                 # -> off_watch
    coord._handle_event("sleep_phrase", None)
    if coord.mode != "asleep":
        errors.append("sleep-phrase stand-in from Off Watch should start a nap")

    # ...not from On Watch or Asleep (the local spotter never listens for it there).
    coord = new_coord("Just chatting, Captain.\nMODE: NONE\nMEMORY: NONE")
    coord.start_session()
    coord._handle_event("sleep_phrase", None)
    if coord.mode != "on_watch":
        errors.append("sleep-phrase stand-in should be ignored while On Watch")

    # Timeouts: On Watch -> Off Watch, Off Watch -> Asleep.
    coord = new_coord("Just chatting, Captain.\nMODE: NONE\nMEMORY: NONE")
    coord.start_session()
    coord._handle_timeout()
    if coord.mode != "off_watch":
        errors.append("On Watch timeout should end the session")
    coord._handle_timeout()
    if coord.mode != "asleep":
        errors.append("Off Watch timeout should start a nap")

    return errors


class FakeMotion:
    """Records what the Coordinator asks Motion to do."""

    def __init__(self):
        self.calls = []
        self.facing = 0

    def heading(self):
        return self.facing

    def set_mode(self, mode):
        self.calls.append(("set_mode", mode))

    def fall_asleep(self, context=None):
        self.calls.append(("fall_asleep", context))

    def hold(self, on):
        self.calls.append(("hold", on))

    def squawk_tilt(self, delay_s, squawk_s, toward=None):
        self.calls.append(("squawk_tilt", delay_s, squawk_s, toward))

    def stretch(self):
        self.calls.append(("stretch",))

    def turn_toward(self, angle):
        self.calls.append(("turn_toward", angle))
        self.facing = max(-50, min(50, angle))

    def play_cue(self, cue, toward=None):
        self.calls.append(("play_cue", cue, toward))
        return f"{cue} -> fake"


def check_asleep_entry_context():
    """Each way into Asleep tells Motion which settle-in line to play
    (spec 4.10): the sleep phrase -> goodnight_phrase, Off Watch's
    timeout -> idle_timeout, MODE: NAP -> none."""
    errors = []
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                     client=FakeClient("Sleepy now!\nMODE: NAP\nMEMORY: NONE"),
                                     out=lambda *a: None)
    coord.motion = FakeMotion()

    coord.end_session("test")
    coord._handle_event("sleep_phrase", None)
    coord._handle_event("wake", None)
    coord.end_session("test")
    coord._handle_timeout()
    coord._handle_event("wake", None)
    coord.handle_utterance(load_clip())
    coord._handle_event("reply_done", None)

    got = [c for c in coord.motion.calls if c[0] == "fall_asleep"]
    want = [("fall_asleep", "goodnight_phrase"), ("fall_asleep", "idle_timeout"), ("fall_asleep", None)]
    if got != want:
        errors.append(f"expected Motion entry contexts {want}, got {got}")
    return errors


def check_mid_reply_sentence_gap():
    """A multi-sentence reply shouldn't reopen the mic between its own
    sentences - only once the whole reply is done - or a stray sound in
    that gap can clobber _first_tag/_last_tag and silently drop the
    MODE: tag (see docs/log.md's 4.16 history, "Goodnight, Jack" live
    test, 2026-10-07)."""
    errors = []
    client = FakeClient("Aye, sweet dreams to ye, Matey. Fair winds and following seas till "
                         "morning!\nMODE: NAP\nMEMORY: NONE")
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=client,
                                     out=lambda *a: None)
    coord.start_session()
    coord.handle_utterance(load_clip())
    first, last = coord._first_tag, coord._last_tag
    if first == last:
        errors.append(f"test reply didn't split into 2+ sentences: {first!r} == {last!r}")

    def pump():
        while not coord.events.empty():
            coord._handle_event(*coord.events.get())

    coord._on_playback("started", first, 0.0)
    coord._on_playback("finished", first, 1.0)   # first sentence done, more still queued
    pump()
    if coord.listener._ignore_until != float("inf"):
        errors.append("mic reopened between sentences of the same reply, not just after it")
    if coord.mode == "asleep":
        errors.append("reply_done fired early, from a mid-reply sentence boundary")

    coord._on_playback("started", last, 1.0)
    coord._on_playback("finished", last, 2.0)    # the reply's actual last sentence
    pump()
    if coord.listener._ignore_until == float("inf"):
        errors.append("mic never reopened after the whole reply finished")
    if coord.mode != "asleep":
        errors.append(f"MODE: NAP should apply once the real last sentence finishes, got {coord.mode!r}")

    return errors


def check_nonreply_clip_reopens_mic():
    """A standalone clip (Motion's own idle/excursion/settle-in wavs,
    tagged with their filename, not a (reply, i) tuple) must reopen the
    mic/spotter as soon as IT finishes, same as the reply case above -
    found live, 2026-10-11: the old check only recognized a reply's true
    last sentence or LISTEN_TAG, so the mic went permanently deaf after
    the first such clip played in Off Watch/Asleep and the real
    WakeSpotter never heard the wake phrase again for the rest of that
    mode (see docs/log.md's 4.11/4.16 history)."""
    errors = []
    client = FakeClient("shouldn't be called")
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=client,
                                     out=lambda *a: None)

    coord._on_playback("started", "SomeIdleClip.wav", 0.0)
    if coord.spotter._ignore_until != float("inf"):
        errors.append("spotter should go deaf once the clip starts playing")
    coord._on_playback("finished", "SomeIdleClip.wav", 1.0)
    if coord.listener._ignore_until == float("inf"):
        errors.append("mic never reopened after a non-reply clip finished (listener)")
    if coord.spotter._ignore_until == float("inf"):
        errors.append("spotter never reopened after a non-reply clip finished - "
                       "the real bug this test was written for")

    return errors


def check_late_last_sentence_race():
    """Streaming (coordinator.py's handle_utterance(), 2026-10-12) opens
    a race that couldn't happen with the old all-at-once speak(): a
    reply's sentences are queued to TTS as Haiku's text streams in, so
    the true last one isn't known until the full reply (tags included)
    has arrived - by which point, if TTS/Playback happen to be faster
    than the rest of the network round-trip, that last sentence's own
    "finished" playback event may already have come and gone while
    _last_tag still pointed at the previous reply, never matching.
    _finish_reply() must catch up immediately rather than silently
    dropping the mic reopen/reply_done - see its own comment."""
    errors = []
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                     client=FakeClient("shouldn't be called"),
                                     out=lambda *a: None)
    coord.start_session()

    reply = coord._begin_reply()
    coord._queue_sentence(reply, 0, "First sentence spoken here now.")
    coord._queue_sentence(reply, 1, "Second and last sentence spoken too.")
    # Both sentences' playback finishes before _finish_reply ever runs -
    # _last_tag is still None, so neither "finished" call below can match it.
    coord._on_playback("started", (reply, 0), 0.0)
    coord._on_playback("finished", (reply, 0), 1.0)
    coord._on_playback("started", (reply, 1), 1.0)
    coord._on_playback("finished", (reply, 1), 2.0)
    if coord.listener._ignore_until == float("inf"):
        pass   # expected so far - nothing has told _on_playback which tag is last yet

    coord._pending_mode = "END_SESSION"
    coord._finish_reply(reply, 2)   # learns the count only now, after both already finished

    while not coord.events.empty():
        coord._handle_event(*coord.events.get())

    if coord.listener._ignore_until == float("inf"):
        errors.append("mic never reopened - the race-finalized reply_done was dropped")
    if coord.mode != "off_watch":
        errors.append(f"MODE: END_SESSION should still apply after the race, got mode={coord.mode!r}")

    return errors


def check_head_held_while_mic_open():
    """On Watch holds the head still for exactly as long as the mic is
    open (servo noise drowns out speech - docs/log.md's 4.2 history,
    2026-10-14): held at session start, released when the reply starts
    playing (mic closes), held again once it's done (mic reopens), and
    held after a Haiku error that never spoke (mic never closed)."""
    errors = []
    client = FakeClient("Aye, a fine morning it be, Matey.\nMODE: NONE\nMEMORY: NONE")
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=client,
                                     out=lambda *a: None, hold=True)
    coord.motion = FakeMotion()

    def holds():
        return [c[1] for c in coord.motion.calls if c[0] == "hold"]

    coord.start_session()
    if holds() != [True]:
        errors.append(f"session start should hold the head, got {holds()!r}")
    coord.handle_utterance(load_clip())
    if holds() != [True]:
        errors.append(f"head released before Jack started talking: {holds()!r}")
    coord._on_playback("started", coord._first_tag, 0.0)
    if holds() != [True, False]:
        errors.append(f"reply starting should release the head, got {holds()!r}")
    coord._on_playback("finished", coord._last_tag, 1.0)
    while not coord.events.empty():
        coord._handle_event(*coord.events.get())
    if holds() != [True, False, True]:
        errors.append(f"reply done (mic reopens) should hold again, got {holds()!r}")

    reply = coord._begin_reply()
    coord._finish_reply(reply, 0)   # the Haiku-error path: nothing spoken, mic never closed
    if holds()[-1] is not True:
        errors.append(f"zero-sentence reply should leave the head held, got {holds()!r}")
    return errors


def check_no_hold():
    """By default (no --hold) the head is never held - the soft mount
    removed the servo noise the hold was for (2026-10-21)."""
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=FakeClient("Aye.\nMODE: NONE\nMEMORY: NONE"),
                                     out=lambda *a: None)
    coord.motion = FakeMotion()
    coord.start_session()
    coord.handle_utterance(load_clip())
    held = [c for c in coord.motion.calls if c[0] == "hold"]
    return [f"the default should never hold the head, got {held!r}"] if held else []


def check_boot_greeting():
    """--boot (CLAUDE.md item 11): in quiet hours (22:00-06:00) or with the
    clock unsynced, Jack comes up Asleep with a silent stretch (the
    settle-in after it, no wav); otherwise Off Watch with a squawk at
    BOOT_SQUAWK_DB and a stretch."""
    errors = []
    for hour, synced, want_mode in ((23, True, "asleep"), (3, True, "asleep"), (5, True, "asleep"),
                                    (12, False, "asleep"), (6, True, "off_watch"), (21, True, "off_watch")):
        coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=FakeClient("Aye."),
                                         out=lambda *a: None)
        coord.motion = FakeMotion()
        coord._handle_event("boot", (hour, synced))
        queued = []
        while not coord.player._queue.empty():
            queued.append(coord.player._queue.get_nowait())
        label = f"boot at {hour}:00{'' if synced else ' (unsynced)'}"
        if coord.mode != want_mode:
            errors.append(f"{label}: mode {coord.mode}, want {want_mode}")
        if want_mode == "asleep":
            if coord.motion.calls != [("stretch",), ("fall_asleep", None)]:
                errors.append(f"{label}: motion {coord.motion.calls}, want stretch then a silent settle-in")
            if queued:
                errors.append(f"{label}: should be silent, queued {[t for t, _ in queued]}")
        else:
            if coord.motion.calls != [("stretch",)]:
                errors.append(f"{label}: motion {coord.motion.calls}, want one stretch")
            if [t for t, _ in queued] != ["boot squawk"]:
                errors.append(f"{label}: queued {[t for t, _ in queued]}, want one boot squawk")
            else:
                full = coord.fillers[coord._last_filler]
                ratio = np.abs(queued[0][1]).max() / np.abs(full).max()
                want = 10 ** (coordinator.BOOT_SQUAWK_DB / 20)
                if abs(ratio - want) > 0.01:
                    errors.append(f"{label}: squawk at {ratio:.3f} of full, want {want:.3f}")
            if coord.deadline is None:
                errors.append(f"{label}: Off Watch's 30-minute timeout not running")
    return errors


def check_offline_line():
    """Haiku unreachable with nothing spoken yet: Jack says OFFLINE_LINE
    rather than going silent, and stays On Watch."""
    import anthropic

    class DownClient(FakeClient):
        def _stream(self, **kwargs):
            raise anthropic.APIConnectionError(request=None)

    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=DownClient(""),
                                     out=lambda *a: None)
    spoken = []
    coord.speak = spoken.append
    coord.start_session()
    coord.handle_utterance(load_clip())
    errors = []
    if spoken != [coordinator.OFFLINE_LINE]:
        errors.append(f"with Haiku unreachable, spoke {spoken}, want the offline line")
    if coord.mode != "on_watch":
        errors.append(f"with Haiku unreachable, mode became {coord.mode}")
    return errors


def check_filler():
    """A squawk filler is queued the moment an utterance is handed over -
    ahead of the reply's first sentence, and before Haiku is even called
    - rotating so the same one never plays twice running. It's a
    standalone clip, so its finishing reopens the mic but never fires
    reply_done. Motion gets a squawk_tilt timed to it. filler=False
    (--no-filler) plays none."""
    errors = []
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                     client=FakeClient("Aye, that it is.\nMODE: NONE\nMEMORY: NONE"),
                                     out=lambda *a: None)
    if len(coord.fillers) < 2:
        return [f"expected 2+ filler clips in {coordinator.FILLER_DIR}, got {list(coord.fillers)}"]
    coord.start_session()
    tag, cue = coord.player._queue.get_nowait()   # waking plays a squawk, not a beep
    if tag != coordinator.LISTEN_TAG or len(cue) not in {len(v) for v in coord.fillers.values()}:
        errors.append(f"waking should queue a squawk as the listening cue, got {tag!r}, {len(cue)} samples")
    played = []
    for _ in range(6):
        coord.handle_utterance(load_clip())
        tag, _samples = coord.player._queue.get_nowait()
        if tag not in coord.fillers:
            errors.append(f"first thing queued after an utterance should be a filler, got {tag!r}")
            break
        played.append(tag)
        lead = int(coordinator.FILLER_DELAY_S * coordinator.RATE)
        if _samples[:lead].any() or len(_samples) != lead + len(coord.fillers[tag]):
            errors.append(f"filler should be {coordinator.FILLER_DELAY_S}s of silence, then the squawk")
            break
    if any(a == b for a, b in zip(played, played[1:])):
        errors.append(f"same filler played twice in a row: {played}")

    coord.motion = FakeMotion()
    coord.play_filler()
    tag, _samples = coord.player._queue.get_nowait()
    want = ("squawk_tilt", coordinator.FILLER_DELAY_S, len(coord.fillers[tag]) / coordinator.RATE, None)
    if coord.motion.calls != [want]:
        errors.append(f"filler should ask Motion for {want!r}, got {coord.motion.calls!r}")
    coord.motion = None

    coord._on_playback("started", played[-1], 0.0)
    coord._on_playback("finished", played[-1], 0.4)
    if coord.listener._ignore_until == float("inf"):
        errors.append("mic never reopened after the filler finished")
    if any(kind == "reply_done" for kind, _ in list(coord.events.queue)):
        errors.append("filler finishing fired reply_done")

    quiet = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                     client=FakeClient("Aye.\nMODE: NONE\nMEMORY: NONE"),
                                     out=lambda *a: None, filler=False)
    quiet.start_session()
    quiet.player._queue.get_nowait()   # no squawks under --no-filler: still a beep
    quiet.handle_utterance(load_clip())
    if not quiet.player._queue.empty():
        errors.append("filler=False still queued audio on Playback after an utterance")
    return errors


def check_first_sentence_split():
    """A reply's long first sentence reaches TTS as two pieces (tts.
    split_first_sentence, 2026-10-15), later sentences whole; the pieces
    are ordinary tagged sentences, so _last_tag still counts them all."""
    errors = []
    reply = ("Aye, oatmeal be honest fare — seeds and grain, the way nature intended! "
             "Fills the belly proper, matey, and keeps a bird spry.\nMODE: NONE\nMEMORY: NONE")
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=FakeClient(reply),
                                     out=lambda *a: None, filler=False)
    coord.start_session()
    coord.handle_utterance(load_clip())
    queued = [item[0] for item in list(coord.tts._queue.queue) if item]
    want = ["Aye, oatmeal be honest fare —", "seeds and grain, the way nature intended!",
            "Fills the belly proper, matey, and keeps a bird spry."]
    if queued != want:
        errors.append(f"expected TTS queue {want!r}, got {queued!r}")
    if coord._last_tag != (coord._reply, 2):
        errors.append(f"_last_tag should be the third queued piece, got {coord._last_tag!r}")
    return errors


class FakeSpeakerID:
    """Stands in for speaker_id.SpeakerID: returns canned Matches in turn."""

    def __init__(self, *matches):
        self.matches = list(matches)
        self.heard = []

    def identify(self, samples):
        self.heard.append(len(samples))
        return self.matches.pop(0)


def check_speaker_id():
    """A confident voice match reaches Haiku as a "[voice: Name]" note
    ahead of the transcript, an unsure one as "[voice: unknown]" (never
    a guess), and both show in the console stats."""
    from speaker_id import Match
    errors = []
    client = FakeClient("Aye.\nMODE: NONE\nMEMORY: NONE")
    out = []
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=client, out=out.append,
                                     filler=False,
                                     speaker_id=FakeSpeakerID(
                                         Match("Kath", 0.74, 0.16, {"Chip": 0.16, "Kath": 0.74}),
                                         Match(None, 0.40, 0.34, {"Chip": 0.40, "Kath": 0.34},
                                               "too close to call")))
    coord.start_session()
    clip = load_clip()
    for _ in range(2):
        coord.handle_utterance(clip)
    sent = [m["content"] for m in coord.history if m["role"] == "user"]
    if len(sent) != 2:
        return [f"expected 2 Haiku calls, got {len(sent)}"]
    if not sent[0].startswith("[voice: Kath] ") or "lazy dog" not in sent[0].lower():
        errors.append(f"confident match not sent as a voice note: {sent[0]!r}")
    if not sent[1].startswith("[voice: unknown] "):
        errors.append(f"unsure match not sent as [voice: unknown]: {sent[1]!r}")
    if coord.speaker_id.heard != [len(clip)] * 2:
        errors.append(f"speaker-ID wasn't given each utterance: {coord.speaker_id.heard}")
    you = [line for line in out if line.startswith("You:")]
    if len(you) != 2 or "voice Kath 0.74" not in you[0] or "too close to call" not in you[1]:
        errors.append(f"voice result missing from console stats: {you!r}")
    return errors


class FakeDoa:
    """Stands in for doa.DoaTracker: canned directions in turn."""

    def __init__(self, *angles, early=None):
        self.angles = list(angles)
        self.jack_dones = 0
        self.early = early
        self.on_early = None
        self.speech_starts = 0
        self.jack_starts = 0

    def take_early(self):
        early, self.early = self.early, None
        return early

    def speech_started(self):
        self.speech_starts += 1

    def jack_started(self):
        self.jack_starts += 1

    def direction(self, utterance_s):
        return self.angles.pop(0)

    def recent(self, seconds):
        return [(1.5, 347, True), (0.2, 347, False)]

    def jack_done(self):
        self.jack_dones += 1


def check_face_speaker():
    """Each utterance turns the head toward its speaker before the squawk,
    which cocks their way; an unsure direction leaves the head alone. The
    angle shows in the console stats, and --save logs the readings."""
    import tempfile
    errors = []
    out = []
    save = Path(tempfile.mkdtemp(prefix="jack-save-"))
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                     client=FakeClient("Aye.\nMODE: NONE\nMEMORY: NONE"),
                                     out=out.append, doa=FakeDoa(-40, None), save_dir=save)
    coord.motion = FakeMotion()
    coord.start_session()
    for _ in range(2):
        coord.handle_utterance(load_clip())
    calls = [c for c in coord.motion.calls if c[0] in ("turn_toward", "squawk_tilt")]
    if [c[0] for c in calls] != ["turn_toward", "squawk_tilt", "squawk_tilt"]:
        errors.append(f"expected a turn then a squawk, then just a squawk: {calls!r}")
    else:
        if calls[0] != ("turn_toward", -40) or calls[1][3] != -40 or calls[2][3] is not None:
            errors.append(f"turn/squawk not aimed at the speaker: {calls!r}")
    you = [line for line in out if line.startswith("You:")]
    if len(you) != 2 or "doa -40" not in you[0] or "doa -" not in you[1]:
        errors.append(f"DoA angle missing from console stats: {you!r}")
    before = coord.doa.jack_dones
    coord._on_playback("started", coordinator.LISTEN_TAG, 0.0)
    coord._on_playback("finished", coordinator.LISTEN_TAG, 0.1)
    if coord.doa.jack_dones != before + 1:
        errors.append("the mic reopening after Jack's own sound didn't tell DoA (jack_done)")
    log = save / "utt01_doa.csv"
    if not log.exists() or log.read_text().splitlines()[1:] != ["1.5,347,1", "0.2,347,0"]:
        errors.append(f"--save didn't log the utterance's DoA readings: {log.read_text() if log.exists() else 'missing'}")
    return errors


def check_early_turn():
    """Mid-utterance, DoA's early direction turns the head at once, by at
    most EARLY_STEP_DEG, and not at all if he already faces that way;
    face_speaker() finishes the turn after. Speech start arms DoA only in
    On Watch, and Jack's own sound disarms it."""
    errors = []
    out = []
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                     client=FakeClient("Aye.\nMODE: NONE\nMEMORY: NONE"),
                                     out=out.append, doa=FakeDoa(90, early=90))
    coord.motion = FakeMotion()
    if coord.doa.on_early != coord._on_early_turn:
        errors.append("Coordinator didn't hand DoA its early-turn callback")
    coord._on_speech_start()
    if coord.doa.speech_starts != 0:
        errors.append("speech start armed DoA outside On Watch")
    coord.start_session()
    coord._on_speech_start()
    if coord.doa.speech_starts != 1:
        errors.append("speech start in On Watch didn't arm DoA")
    coord.motion.facing = -50                     # turned to someone on his left...
    coord._on_early_turn(90)                      # ...a new talker on his right
    coord._on_early_turn(-45)                     # now facing 0: a talker front-left
    turns = [c for c in coord.motion.calls if c[0] == "turn_toward"]
    if turns[:1] != [("turn_toward", 0)]:
        errors.append(f"early turn from -50 toward +90 should step 50 to 0: {turns!r}")
    if len(turns) != 2 or turns[1] != ("turn_toward", -45):
        errors.append(f"a second early direction should still turn (by <= 50): {turns!r}")
    coord.motion.facing = 40
    coord._on_early_turn(48)
    if len([c for c in coord.motion.calls if c[0] == "turn_toward"]) != 2:
        errors.append("early turn within EARLY_MIN_DEG of the heading should not move")
    coord.handle_utterance(load_clip())
    turns = [c for c in coord.motion.calls if c[0] == "turn_toward"]
    if turns[-1] != ("turn_toward", 90):
        errors.append(f"face_speaker() should finish the turn at +90: {turns!r}")
    you = [line for line in out if line.startswith("You:")]
    if not you or "doa +90 (early +90)" not in you[0]:
        errors.append(f"early angle missing from console stats: {you!r}")
    coord._on_playback("started", coordinator.LISTEN_TAG, 0.0)
    if coord.doa.jack_starts != 1:
        errors.append("Jack's own sound starting didn't tell DoA (jack_started)")
    coord.mode = "off_watch"
    n = len(coord.motion.calls)
    coord._on_early_turn(-90)
    if len(coord.motion.calls) != n:
        errors.append("early turn moved the head outside On Watch")
    return errors


def check_turn_back_on_noise():
    """A line STT rejects (noise) turns the head back to where it faced when
    the line started, early turn and end-of-line turn both undone; an
    accepted line keeps its turn."""
    errors = []
    out = []
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                     client=FakeClient("Aye.\nMODE: NONE\nMEMORY: NONE"),
                                     out=out.append, doa=FakeDoa(-43, 40, early=-43))
    coord.motion = FakeMotion()
    coord.start_session()
    coord.motion.facing = 10
    coord._on_speech_start()
    coord._on_early_turn(-43)
    noise = np.zeros(16000, dtype=np.int16)          # STT rejects silence
    coord.handle_utterance(noise)
    turns = [c for c in coord.motion.calls if c[0] == "turn_toward"]
    if turns[-1] != ("turn_toward", 10):
        errors.append(f"a rejected line should turn the head back to 10: {turns!r}")
    if not any("turned back to +10" in line for line in out):
        errors.append(f"turn-back missing from console stats: {out!r}")
    coord.handle_utterance(load_clip())
    turns = [c for c in coord.motion.calls if c[0] == "turn_toward"]
    if turns[-1] != ("turn_toward", 40):
        errors.append(f"an accepted line should keep its turn (40): {turns!r}")

    # A rejected line in a known voice was a real person STT failed on:
    # keep facing them (session27 utt01).
    from speaker_id import Match
    out = []
    coord = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                     client=FakeClient("Aye.\nMODE: NONE\nMEMORY: NONE"),
                                     out=out.append, doa=FakeDoa(-43, early=-43),
                                     speaker_id=FakeSpeakerID(Match("Chip", 0.59, 0.30, {"Chip": 0.59})))
    coord.motion = FakeMotion()
    coord.start_session()
    coord.motion.facing = 10
    coord._on_speech_start()
    coord._on_early_turn(-43)
    coord.handle_utterance(noise)
    turns = [c for c in coord.motion.calls if c[0] == "turn_toward"]
    if ("turn_toward", 10) in turns or any("turned back" in line for line in out):
        errors.append(f"a rejected line in a known voice shouldn't turn back: {turns!r} {out!r}")
    return errors


def check_voice_shutdown():
    """Voice shutdown: Haiku asks (MODE: SHUTDOWN_ASK) and, on the very next
    reply, confirms (MODE: SHUTDOWN); the coordinator shuts down (Stop
    "voice") once that reply has played - but only if the asking line
    was a recognized voice, and only right after the ask. A line STT
    rejects in between doesn't break the exchange."""
    from speaker_id import Match
    chip = Match("Chip", 0.6, 0.3, {"Chip": 0.6})
    nobody = Match(None, 0.2, 0.1, {"Chip": 0.2}, "below threshold")
    ask = "Power down, Captain? Are ye sure?\nMODE: SHUTDOWN_ASK\nMEMORY: NONE"
    yes = "Fair winds, matey!\nMODE: SHUTDOWN\nMEMORY: NONE"
    chat = "Aye, a fine day.\nMODE: NONE\nMEMORY: NONE"
    noise = np.zeros(16000, dtype=np.int16)
    clip = load_clip()
    cases = [
        # (name, [(reply, voice, audio)], should shut down)
        ("recognized voice, ask then yes", [(ask, chip, clip), (yes, nobody, clip)], True),
        ("noise between ask and yes", [(ask, chip, clip), (None, nobody, noise), (yes, chip, clip)], True),
        ("unrecognized voice asks", [(ask, nobody, clip), (yes, chip, clip)], False),
        ("yes without an ask", [(yes, chip, clip)], False),
        ("something else between", [(ask, chip, clip), (chat, chip, clip), (yes, chip, clip)], False),
    ]
    errors = []
    for name, steps, want in cases:
        client = FakeClient(chat)
        coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=client,
                                         out=lambda *a: None, filler=False,
                                         speaker_id=FakeSpeakerID(*[v for _, v, _ in steps]))
        coord.start_session()
        stopped = None
        try:
            for reply, _, audio in steps:
                if reply:
                    client.reply = reply
                coord.handle_utterance(audio)
                coord._handle_event("reply_done", None)
        except coordinator.Stop as e:
            stopped = str(e)
        if want and stopped != "voice":
            errors.append(f"{name}: should have shut down (Stop voice), got {stopped!r}")
        if not want and stopped is not None:
            errors.append(f"{name}: shouldn't have shut down, got Stop({stopped})")
        if not want and coord.mode != "on_watch":
            errors.append(f"{name}: should still be On Watch, got {coord.mode}")
    return errors


class FakePlayer:
    """Records clear()/play() for the shutdown check."""

    def __init__(self):
        self.calls = []

    def clear(self):
        self.calls.append(("clear",))

    def play(self, samples, tag=None):
        self.calls.append(("play", tag))

    def wait_played(self, timeout=None):
        self.calls.append(("wait_played",))
        return True


def check_long_press():
    """The shutdown button's long press, from any mode: cuts off what's
    playing, sends the head to rest (Motion.stop), plays the squawk +
    farewell after the cut, and the main thread waits for it and raises
    Stop("button"). Nothing from TTS or a filler plays after; a second
    long press does nothing more."""
    errors = []
    coordinator.SHUTDOWN_FALLBACK_S = 3600     # don't let the safety exit end the test run
    for mode in ("on_watch", "off_watch", "asleep"):
        coord = coordinator.Coordinator(coordinator.scratch_memory_copy(),
                                         client=FakeClient("Aye.\nMODE: NONE\nMEMORY: NONE"),
                                         out=lambda *a: None)
        coord.motion = FakeMotion()
        coord.motion.stop = lambda m=coord.motion: m.calls.append(("stop",))
        coord.player = FakePlayer()
        coord.mode = mode
        coord.long_press()
        coord.long_press()
        coord._on_tts_audio(np.zeros(10, dtype=np.int16), (1, 0))
        coord.play_filler()
        p = coord.player.calls
        if p != [("clear",), ("play", coordinator.SHUTDOWN_TAG)]:
            errors.append(f"{mode}: player calls {p}, expected clear then the farewell, once")
        if ("stop",) not in coord.motion.calls:
            errors.append(f"{mode}: head not sent to rest (Motion.stop)")
        try:
            kind, data = coord.events.get_nowait()
            coord._handle_event(kind, data)
            errors.append(f"{mode}: shutdown event didn't stop the run loop")
        except coordinator.Stop as e:
            if str(e) != "button":
                errors.append(f"{mode}: Stop({e!s}), expected Stop(button)")
            if p[-1] != ("wait_played",):
                errors.append(f"{mode}: stopped without waiting for the farewell")
        except Exception as e:
            errors.append(f"{mode}: {e!r}")
    audio = coordinator.farewell_audio()
    if not 2 * coordinator.RATE < len(audio) < 12 * coordinator.RATE:
        errors.append(f"farewell is {len(audio) / coordinator.RATE:.1f}s, expected a few seconds")
    return errors


def check_gesture_cue():
    """A leading GESTURE: line (spec 4.12) is never spoken or printed as
    speech; the cue goes to Motion, with the speaker's angle, when the
    reply's first sentence starts playing - once, not on later sentences.
    Unknown and misplaced cues are journaled on a marked line, not played."""
    errors = []
    cases = [
        ("GESTURE: nod\nAye, a fine fox that be, Captain! Quick as a cannonball.\nMODE: NONE\nMEMORY: NONE",
         [("play_cue", "nod", -40)], "[gesture] nod -> fake"),
        ("GESTURE: wink\nAye, a fine fox that be, Captain!\nMODE: NONE\nMEMORY: NONE",
         [], '[gesture] unknown cue "wink" - not played'),
        ("Aye, a fine fox that be, Captain!\nGESTURE: nod\nQuick as a cannonball.\nMODE: NONE\nMEMORY: NONE",
         [], '[gesture] misplaced "nod" - not played'),
    ]
    for reply, want_calls, want_line in cases:
        out = []
        coord = coordinator.Coordinator(coordinator.scratch_memory_copy(), client=FakeClient(reply),
                                         out=out.append, doa=FakeDoa(-40), filler=False)
        coord.motion = FakeMotion()
        coord.start_session()
        coord.handle_utterance(load_clip())
        if any(c[0] == "play_cue" for c in coord.motion.calls):
            errors.append(f"cue played before the reply started playing: {reply[:25]!r}")
        for i in range(2):
            coord._on_playback("started", (coord._reply, i), 0.0)
        calls = [c for c in coord.motion.calls if c[0] == "play_cue"]
        if calls != want_calls:
            errors.append(f"{reply[:25]!r}: Motion got {calls!r}, want {want_calls!r}")
        if not any(want_line in line for line in out):
            errors.append(f"{reply[:25]!r}: no {want_line!r} line in {out!r}")
        jack = [line for line in out if line.startswith("Jack:")]
        if not jack or "GESTURE" in jack[0]:
            errors.append(f"GESTURE line reached Jack's printed reply: {jack!r}")
        queued = " ".join(item[0] for item in list(coord.tts._queue.queue) if item)
        if "GESTURE" in queued or "nod" in queued.lower():
            errors.append(f"GESTURE line reached TTS: {queued!r}")
    return errors


def check_live():
    scratch = coordinator.scratch_memory_copy()
    out = []
    coord = coordinator.Coordinator(scratch, out=out.append)
    coord.start_session()
    coord.handle_utterance(load_clip())
    print("  " + "\n  ".join(out))
    reply = [line for line in out if line.startswith("Jack: ")]
    if not reply or len(reply[0]) < 10:
        return [f"no reply from live Haiku: {out!r}"]
    return []


if __name__ == "__main__":
    errors = (check_offline() + check_state_machine() + check_asleep_entry_context()
              + check_mid_reply_sentence_gap() + check_nonreply_clip_reopens_mic()
              + check_late_last_sentence_race() + check_head_held_while_mic_open()
              + check_no_hold() + check_filler() + check_first_sentence_split()
              + check_speaker_id() + check_face_speaker() + check_early_turn()
              + check_turn_back_on_noise() + check_long_press() + check_voice_shutdown()
              + check_boot_greeting() + check_offline_line() + check_gesture_cue())
    live = "--live" in sys.argv[1:]
    if live and not errors:
        errors = check_live()
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        sys.exit(1)
    print("PASS: coordinator transcribes, calls Haiku, saves memory to scratch only, rejects noise, "
          "the Sleep-Mode State Machine transitions correctly (telling Motion how Asleep was "
          "entered), the mic stays deaf across a "
          "multi-sentence reply's own sentence gaps but reopens after, a standalone "
          "clip (Motion's idle/excursion/settle-in wavs) reopens the mic and spotter too, and a "
          "streamed reply's own last sentence finishing before it's known to be last still "
          "reopens the mic/fires reply_done correctly, and the head holds still exactly while "
          "the mic is open, and a rotating squawk filler plays the moment an utterance ends, and a long first sentence is split in two, "
          "and Haiku gets a [voice: Name] note for a confident voice match, [voice: unknown] otherwise, "
          "and the head turns toward each utterance's speaker (DoA) before the squawk, "
          "and turns early, mid-utterance, by at most 50 degrees, and turns back when STT rejects the line (not for a known voice), and a long press of the shutdown button cuts Jack off, plays the farewell and stops, and voice shutdown needs a recognized voice and a yes right after Jack asks, and --boot starts Asleep (silent stretch) in quiet hours or unsynced, otherwise Off Watch with a quiet squawk and stretch, and an unreachable Haiku gets the offline line, not silence, and a reply's GESTURE: cue reaches Motion as its first sentence starts (unknown/misplaced cues journaled, never spoken)"
          + (", live Haiku replied" if live else ""))
