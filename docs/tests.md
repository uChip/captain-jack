# Captain Jack — Tests

Per the **testing philosophy** in
[specification.md](specification.md#1-goals-and-objectives): at least one
test per use case and per hardware/software functional block, developed
alongside each block as it's implemented — not an exhaustive or
product-grade suite. This file is the index; per-test scripts (and any
input data they need) live in `../tests/`, named after the test.

**Convention**: whenever a test is written ad hoc during a session (to
verify something just built or changed), it gets promoted here rather
than discarded once the session ends — a scratch verification that
disappears when the terminal closes doesn't help future sessions or
regression-check later changes.

Each entry: what it covers, how to run it, what passing looks like, and
when it was last confirmed passing.

## Memory Subsystem

### Live memory outside the repo

- **Covers**: [Memory Subsystem](specification.md#45-memory-subsystem)'s
  "Where it lives" (`datadir.py`, `orchestrate.py`, 2026-11-09).
- **Script**: [`../tests/test_live_memory.py`](../tests/test_live_memory.py)
- **Run**: `venv/bin/python tests/test_live_memory.py`
- **Expected**: prints `PASS: live memory seeds once from the template
  ...` and exits 0. Runs against a temp `JACK_DATA`, never `~/jack-data`:
  seeding copies the template once and never overwrites; a save leaves
  no temp file, and a save that fails at the rename leaves the old file
  intact; the repo `identity.md` is used unless the memory dir has its
  own; voiceprints default under `JACK_DATA`.
- **Last confirmed passing**: 2026-11-09.

### Daily data backup

- **Covers**: [Running at Boot](specification.md#417-running-at-boot)'s
  "Backups" (`deploy/backup-jack-data.sh`, 2026-11-09).
- **Script**: [`../tests/test_backup_jack_data.py`](../tests/test_backup_jack_data.py)
- **Run**: `venv/bin/python tests/test_backup_jack_data.py`
- **Expected**: prints `PASS: backup snapshots only on change ...` and
  exits 0. Runs against a temp `JACK_DATA`, never `~/jack-data`: the
  first run copies `memory.md` and `voiceprints/` but not `jack.env`; an
  unchanged run writes nothing; a changed memory or voiceprint writes a
  new snapshot; only the newest `KEEP` survive; a leftover `.tmp-*` is
  cleared; an empty data dir fails instead of writing an empty snapshot.
- **Last confirmed passing**: 2026-11-09.

### `home` tag save path

- **Covers**: [Memory Subsystem](specification.md#45-memory-subsystem) /
  [Use Case 2.3](specification.md#23-environmental-and-self-awareness) —
  the `[home]` memory tag added to resolve former
  [Open Issue 4](specification.md#5-open-issues).
- **Script**: [`../tests/test_home_memory_save.py`](../tests/test_home_memory_save.py)
- **Run**: `venv/bin/python tests/test_home_memory_save.py`
- **Expected**: prints `PASS: [home] tag parses, saves, and dedups
  correctly; every memory decision is reported` and exits 0. Checks, against a scratch copy of
  `memory/memory.md` (the real file is never touched):
  - `parse_memory_proposal("[home] Sun Lakes, Arizona")` returns
    `("home", None, "Sun Lakes, Arizona")`.
  - `save_memory` appends a new `[home]` fact under the `## Home` heading.
  - A second, identical `save_memory` call is skipped as a duplicate.
- **Last confirmed passing**: 2026-09-14.
- **Not covered**: the live Haiku API path (whether Haiku actually
  proposes `[home]` correctly in conversation) - this only tests the
  deterministic parse/save code, same scope limit as the joke/automation
  tags' existing live-API testing noted in
  [captain-jack-memory-design.md](captain-jack-memory-design.md).

### `MODE:` end-session/nap tag

- **Covers**: [Sleep-Mode State Machine](specification.md#411-sleep-mode-state-machine)
  — the `MODE:` meta-tag `orchestrate.py` reads from Haiku's own reply
  (mirroring the `MEMORY:` line's mechanism) to signal `END_SESSION` or
  `NAP`, parsed by `split_mode_line()`/`split_memory_line()` and combined
  order-independently by `split_tags()`, threaded through `take_turn()`
  into `Turn.mode`.
- **Script**: [`../tests/test_mode_tag.py`](../tests/test_mode_tag.py)
- **Run**: `venv/bin/python tests/test_mode_tag.py` (automatic, no
  hardware, no real API — a fake Haiku client).
- **Expected**: prints `PASS: MODE: tag splits correctly (in either
  relative order with MEMORY:) and take_turn() wires it into Turn.mode`
  and exits 0. Checks `split_mode_line()` splits `END_SESSION`/`NAP`/
  `NONE` correctly, normalizes case, and fails closed to `None` on a
  missing or malformed line (e.g. an older reply with no `MODE:` line at
  all); checks `take_turn()` strips both the `MODE:` and `MEMORY:` lines
  from the spoken reply and surfaces `END_SESSION` correctly in
  `Turn.mode`, with explicit `MODE: NONE` and a missing `MODE:` line both
  surfacing as `Turn.mode is None`; and (added 2026-10-11, after a live
  test caught `MEMORY: NONE` leaking into speech) that both tags still
  get stripped and `Turn.mode` still comes through correctly when Haiku
  puts `MEMORY:` before `MODE:` instead of the documented order.
- **Last confirmed passing**: 2026-10-11.
- **Not covered**: the live Haiku API path's full range of tag-ordering/
  formatting variance beyond the one reversed-order case caught so far
  (e.g. a fence wrapping both tags together, not just `MEMORY:` alone -
  theoretical, not yet observed), and `coordinator.py` acting on
  `Turn.mode` (that part is covered by `test_coordinator.py` instead).

## Gesture Engine and Catalog

### `gesture-catalog.yaml` sanity checks

- **Covers**: [Gesture Engine and Catalog](specification.md#412-gesture-engine-and-catalog)
  — the delta-encoded Gesture/Move structure in
  [`gesture-catalog.yaml`](gesture-catalog.yaml) (second pass, 2026-09-20:
  gestures store deltas from a live baseline, not resolved servo values —
  see the catalog's own header comments and specification.md 4.10/4.12).
- **Script**: [`../tests/test_gesture_catalog_bounds.py`](../tests/test_gesture_catalog_bounds.py)
- **Run**: `venv/bin/python tests/test_gesture_catalog_bounds.py`
- **Expected**: prints `PASS: gesture-catalog.yaml deltas/beak values
  sane, ids unique, ambient gestures exist` and exits 0. Checks every
  Move's `dp`/`dr`/`dy` against each axis's total travel from
  `arduino/ServoControl/ServoControl.ino` (a loose sanity bound, since
  real validity now depends on the runtime baseline this test can't
  know), any absolute `beak` value against 0-48, every `t`/`wait_ms` is
  positive, no gesture `id` is duplicated, each mode's `ambient` entry
  actually names a gesture that exists in that mode's list, and every
  Wav's `gesture` reference (e.g. `sl-settle-to-sleep`'s wav pools)
  resolves to a real gesture id.
- **Last confirmed passing**: 2026-09-20.
- **Not covered**: whether any gesture actually looks right on the real
  bird, whether baseline/DoA tracking or the ambient/excursion engine
  behave correctly (none of that is implemented yet), or the
  `NEEDS-RUNTIME-PARAM` entry's fallback values, which are known
  placeholders, not real behavior.

### Motion engine

- **Covers**: [Runtime Integration](specification.md#416-runtime-integration-end-to-end-turn)
  build step 7's Motion & idle thread — `motion.py`'s `resolve_move()`
  (baseline-relative deltas → absolute servo command, with clamping and
  beak handling), `find_gesture_anywhere()` (cross-library gesture
  lookup for wav-paired gestures), and the Off Watch/Asleep/On Watch
  per-mode step logic (ambient, due excursions, idle wav scheduling),
  and `fall_asleep()`'s Asleep entry (spec 4.10: settle gesture first,
  with a wav from the pool matching how sleep was entered) —
  a faithful port of `exercise_hardware.py`'s already hardware-validated
  gesture logic into a real long-lived thread with `set_mode()`.
  Also that `stop()` returns head and beak to the catalog's resting
  pose and `SerialWriter.stop()` sends still-queued head commands
  before closing (2026-10-15: closing the port no longer resets the
  Arduino to rest - spec 4.13 "Connection and reset").
- **Script**: [`../tests/test_motion.py`](../tests/test_motion.py)
- **Run**: `venv/bin/python tests/test_motion.py` (automatic, no
  hardware — a small synthetic catalog, not the real
  `gesture-catalog.yaml`, to avoid its real `wait_ms` timings).
- **Expected**: prints `PASS: resolve_move clamping, cross-library
  gesture lookup, and ambient/excursion/wav scheduling and Asleep
  settle-in correct` and
  exits 0. Checks delta clamping against each axis's range, that beak is
  absolute (not baseline-relative) and leads the command, that omitting
  beak emits no `b<N>` token, that `find_gesture_anywhere()` finds a
  gesture living in `wav_paired` or directly in a mode library (and
  raises `KeyError` for an unknown id), and that a single Off Watch step
  plays the ambient gesture, fires a due excursion, and schedules the
  one off_watch wav (with Asleep's wav-paired-gesture beak move firing
  alongside its clip, and On Watch using its own ambient). For Asleep
  entry: the settle gesture plays first and only once; `goodnight_phrase`
  and `idle_timeout` each pick only from their own pool; `None` (MODE:
  NAP) plays no wav; a listed-but-missing file is never picked; and a
  mode change before Motion reaches the settle cancels it. Also that
  `hold(True)` stops gestures between moves, and `hold(False)` or any
  `set_mode()` releases it (On Watch's listening hold, 2026-10-14). And
  that `squawk_tilt()` waits out its delay, moves even while held, holds
  for the squawk's length, returns to baseline, and skips a second call
  while one is running (2026-10-15). And that `turn_toward()` moves the
  baseline yaw toward the speaker, capped at `MAX_TURN_DEG`, in one
  `TURN_MS` move even while held; the squawk then cocks toward a speaker
  on the left; leaving On Watch faces front again (2026-10-21).
- **Last confirmed passing**: 2026-10-21.
- **First live watch, 2026-10-07** (`motion.py --mode off_watch
  --dry-run --seconds 15` against the real bird, Chip watching): clean
  output, no crash, correct asymmetric breathing swing from
  [Open Issue 25](specification.md#5-open-issues) plus an excursion;
  Chip confirmed the bird moved correctly.
- **Not covered**: DoA-based yaw tracking (`read_doa_azimuth()` is still
  a stub), On Watch excursions (not implemented — conversation/emotion-
  triggered, per spec 4.12), `sl-waking-up` on wake from Asleep (not
  implemented yet), and `Motion` inside the live `coordinator.py` loop
  (wired 2026-10-07 and checked live by hand, see log.md 4.16 — this
  test only exercises `motion.py` on its own).

### Yaw exercise (manual, watching)

- **Covers**: the yaw mechanism's reliability under repeated motion,
  after the first yaw servo went limp in session23 and the mechanism was
  rebuilt (replacement B11DLS, thrust bearing, 5.5V servo supply,
  2026-10-30). Start small, widen `--swing` once a run is clean.
- **Script**: [`../tests/exercise_yaw.py`](../tests/exercise_yaw.py)
- **Run**: `venv/bin/python tests/exercise_yaw.py [--swing 20]
  [--sweep-ms 1000] [--dwell-ms 100] [--cycles 30] [--hold SECONDS]
  [--roll N] [--port ...] [--lead-in 10] [--dry-run]`. **Needs the real
  bird, Chip watching.** Holds center 4s first, then swings yaw only
  (pitch at rest) left/right of center; Ctrl+C stops early, head returns
  to rest. `--hold N` instead steps center/left/center/right/center, N
  seconds each, for measuring where the head points. `--roll N` keeps
  the head tipped N degrees (+ = right) throughout, to check wire
  clearance.
- **Expected**: center faces straight ahead; every sweep smooth and
  equal on both sides, no stutter, buzzing or straining at the ends, and
  the servo not hot afterwards. Refuses a swing past the nominal yaw
  range (at most 60 from the resting 70).
- **Last run**: 2026-11-29, reprinted head: `--roll 20` and `--roll -30`
  at +-40 and +-50, 30 round trips each - all clean, no rubbing; full right
  at +-50 at the stops, so roll max 50 -> 47, rerun `--roll 17 --swing 50`
  clean. Earlier, 2026-10-30: +-20 to +-50, 30 and 100 round trips each,
  roll at rest - pass (smooth, quiet; slight noise at far left of +-50).
  Held ends at +-50: 45mm right / 47mm left on the 318mm circumference
  (target 44). `--roll -10` +-40 pass; `--roll 10` +-40 **fail** -
  head caught and jerked free (wire snag), stopped at 14 round trips.

### Servo motion noise at the mic (manual, measurement)

- **Covers**: how much the head servos' movement raises the noise heard
  by [STT](specification.md#42-speech-to-text-stt) and the
  [wake-word spotter](specification.md#41-wake-word-detection), per
  Motion mode — found 2026-10-14 to be the cause of degraded
  recognition (see log.md 4.2 history).
- **Script**: [`../tests/measure_servo_noise.py`](../tests/measure_servo_noise.py)
- **Run**: `venv/bin/python tests/measure_servo_noise.py [--port ...]
  [--lead-in 10] [--excursions] [--phases still:15,off_watch:20,on_watch:20,still:15]`.
  **Needs the real bird, a quiet room, and nobody talking.** Off Watch
  excursions are off unless `--excursions` is given. `--catalog FILE`
  measures a scratch copy of `docs/gesture-catalog.yaml` - a gesture
  change before committing to it.
- **Expected**: prints per-phase mic levels (median/p10/p90/max of
  100ms slices, dBFS) and saves each phase's audio. No pass/fail - for
  comparison: normal speech at the bird is about −15 to −20 dBFS.

### Asleep gesture audition (manual, listening)

- **Covers**: which Asleep gesture or beak close makes noise, with each
  gesture split into beak-only and head-only, plus candidate softer beak
  closes. Written 2026-11-10 for the Asleep beak clack (log.md 4.12).
- **Script**: [`../tests/audition_asleep.py`](../tests/audition_asleep.py)
- **Run**: `sudo systemctl stop captain-jack`, then
  `venv/bin/python tests/audition_asleep.py [--port ...] [--only 3,5]
  [--reps 3] [--lead-in 10]`. `--list` prints each test's serial commands
  without touching hardware. **Needs the real bird and a quiet room.**
- **Expected**: each test announced aloud, then a report of the loudest
  10ms slice and highest sample per repeat, and each test's audio saved.
  No pass/fail - judged by ear.

### On Watch gesture audition (manual, watching)

- **Covers**: the 11 gestures planned to carry reply cues (spec 4.12
  "Before building", step 2), each from rest and from a 50 deg DoA-style
  turn to either side, optionally mirrored. Written 2026-12-08.
- **Script**: [`../tests/audition_on_watch.py`](../tests/audition_on_watch.py)
- **Run**: `sudo systemctl stop captain-jack`, then
  `venv/bin/python tests/audition_on_watch.py [--only 3,em-head-cock]
  [--sides center,left,right] [--mirror] [--reps 2] [--lead-in 10]`.
  `--list` prints each gesture's serial commands per starting side and
  marks moves cut off at a servo limit, without touching hardware.
  **Needs the real bird.**
- **Expected**: each gesture and starting side announced aloud, then the
  gesture played `--reps` times. No pass/fail - judged by eye against
  spec 4.12's audition checklist.

### Asleep sequence, live wiring (manual, listening)

- **Covers**: Asleep run the way `coordinator.py` runs it - Playback's
  stream open with beak-sync wired to the Serial writer, Motion in Asleep -
  with the mic recorded and every loud moment listed against the gesture
  playing at the time. Written 2026-11-13; found the Asleep clack's cause
  (beak-sync overriding gesture beak moves, log.md 4.8), which
  `audition_asleep.py` couldn't, since it runs no Playback.
- **Script**: [`../tests/asleep_sequence.py`](../tests/asleep_sequence.py)
- **Run**: `sudo systemctl stop captain-jack`, then
  `venv/bin/python tests/asleep_sequence.py [--seconds 180]
  [--extra-chance 0.5] [--old-beak-sync] [--threshold 15]`.
  `--old-beak-sync` puts the pre-fix behavior back, to compare.
  **Needs the real bird and a quiet room.**
- **Expected**: each gesture printed as it starts, then the loud moments
  (dB over the quiet room) with the gesture and offset, and the audio
  saved. Judged by ear. 2026-11-13: old beak-sync, snort/snore/settle
  peaks +40 to +46 dB and Chip heard the live clack; fixed, +28 to +33
  and no clacks.

### Bench servo noise at the mic (manual, measurement)

- **Covers**: airborne noise of a single loose servo on the bench (no
  mechanical path into the mic array), for comparing candidate quieter
  head servos against the current AGFRC B11DLS (see log.md 4.2 history).
- **Script**: [`../tests/measure_bench_servo.py`](../tests/measure_bench_servo.py)
- **Run**: `venv/bin/python tests/measure_bench_servo.py [--port ...]
  [--lead-in 10] [--out stt_samples/bench_servo] [--baseline-only]`. **Needs the test servo
  plugged into the roll channel (pin 5) in place of the bird's roll
  servo, a quiet room, and nobody talking.** Drives only `r` moves.
- **Expected**: prints mic levels while moving and holding at several
  sway sizes/speeds, plus band shares, and saves each segment's audio.
  No pass/fail - compare against the baseline segment and against
  `measure_servo_noise.py`'s in-bird numbers.
- **Last run**: 2026-10-14 (ad hoc first version, one Off Watch
  excursion accidentally included): still −47.8 median; On Watch ±3°
  sway −32.4; Off Watch 41° breathing −23.3 (two excursion bursts to
  −3/−9); still afterwards decayed from about −35 to −43 over ~10s.
- **Not covered**: excursion or speech-driven gestures (only each
  mode's ambient gesture, by default), and beak motion.

## Idle and Ambient Audio Player

### `wavFiles/` clip format

- **Covers**: [Idle and Ambient Audio Player](specification.md#410-idle-and-ambient-audio-player)
  / [TTS](specification.md#47-text-to-speech-tts)'s canonical format —
  every stored clip is plain PCM, 16kHz, 16-bit, **mono** (the 2-channel
  duplication the XVF3800 needs happens at playback, not on disk).
- **Script**: [`../tests/test_wavfiles_format.py`](../tests/test_wavfiles_format.py)
- **Run**: `venv/bin/python tests/test_wavfiles_format.py`
- **Expected**: prints `PASS: all N wavFiles/ clips are 16kHz/16-bit/mono
  PCM` and exits 0. Otherwise prints one `FAIL:` line per mismatched
  field per clip and exits 1. Parses the RIFF headers directly; doesn't
  touch hardware.
- **Last confirmed passing**: 2026-09-25 (19 clips), after
  `IAmIronman.wav` was converted to mono — the test's first run caught it
  as 2-channel.
- **Not covered**: audio content or loudness — peak level is what matters
  for [Open Issue 26](specification.md#5-open-issues), and it's checked
  by ear, not here.

## Seeed reSpeaker XVF3800 / Speaker
### STT rejection rules

- **Covers**: [STT](specification.md#42-speech-to-text-stt)'s rejection
  of retry loops, gibberish echoes, and very low confidence —
  `stt.rejection_reason()` — plus (added 2026-10-12) that `STT` builds a
  fresh whisper.cpp Model per `transcribe()` call rather than reusing one
  for the process's life, that a repeat-loop hallucination triggered
  by the household-names `initial_prompt` is recovered by one no-prompt
  retry rather than surfacing as a reject, and that a single word
  repeated rapidly (too short an utterance for the 2/3-word rules to
  ever fire) is still caught (all real bugs found live — see log.md's
  4.2 history).
- **Script**: [`../tests/test_stt.py`](../tests/test_stt.py)
- **Run**: `venv/bin/python tests/test_stt.py` (automatic, no hardware;
  `check_fresh_model_per_transcribe` and `check_prompt_repetition_retried`
  load the real tiny.en model, the latter against a committed real
  recording, `tests/data/thank_you_jack_ch1.wav`).
- **Expected**: prints `PASS: 11 real transcripts accepted, 8
  loops/gibberish rejected, STT builds a fresh Model per transcribe()
  call, and a prompt-triggered repeat-loop is recovered by retrying
  without the prompt` and exits 0. Inputs are real transcripts and
  probabilities from the 2026-09-25 and 2026-10-12 live runs: Chip's
  clear speech (including a long utterance that legitimately reuses a
  short phrase once, far apart, and one using "the" four times) must
  pass; the "Where is the anchor?" x5 loop, two echoed gibberish guesses,
  "P" (0.02), a genuine back-to-back repeat ("That's all for now,
  Jack." x2), and a hallucinated single-word storm ("No? No? No? No?
  No?") must be rejected; three `transcribe()` calls through one `STT`
  must construct three real `Model` instances, not one; and the real
  recording (clean with no prompt, a repeat-loop with the household-names
  prompt active) must come back accepted.
- **Last confirmed passing**: 2026-10-12 (confirmed via `git stash` that
  the adjacency-aware repetition check, the fresh-Model-per-call fix,
  the no-prompt retry, and the single-word rule are each independently
  necessary — the Preamble case, the Model-count check, the real
  recording, and the "No?" case each fail without their respective fix).
- **Not covered**: gibberish that comes out as a single plausible,
  confident sentence ("is good word") — no local rule catches that yet
  (this is what hallucinated "Can you tell her to say?" out of ambient
  noise, 2026-10-12 - a known, accepted gap, not a repetition-rule
  miss); `no_speech_thold`/`logprob_thold`/`entropy_thold` calibration
  against real household audio (spec 4.2's still-deferred numbers).

### STT model comparison (manual, diagnostic)

- **Covers**: the tiny-vs-base choice
  ([STT](specification.md#42-speech-to-text-stt)) — `compare_stt.py`, not
  part of the automatic suite (no pass/fail verdict, needs a human who
  knows what was actually said).
- **Script**: [`../compare_stt.py`](../compare_stt.py)
- **Run**: `venv/bin/python coordinator.py --scratch-memory --save
  stt_samples/SESSION` to record real utterances (gitignored — real
  household voices), then `venv/bin/python compare_stt.py
  stt_samples/SESSION [--models tiny.en,base.en]`.
- **Expected**: prints each utterance's audio length, then each named
  model's confidence, time, and transcript/rejection side by side.
- **Last confirmed passing**: 2026-10-12, live — a 7-utterance recorded
  session (`stt_samples/session1`, not committed) showed tiny.en and
  base.en agreeing almost everywhere once both the Model-reuse and
  repetition-adjacency bugs above were fixed, tiny.en at 2-2.5x the
  speed — settled the tiny-vs-base question for real, noisy-room audio.
- **Not covered**: anything beyond manual eyeballing — this tool makes no
  accept/reject decision of its own.

### TTS thread

- **Covers**: [Runtime Integration](specification.md#416-runtime-integration-end-to-end-turn)
  build step 5 and [TTS](specification.md#47-text-to-speech-tts) —
  `tts.py`'s sentence splitting, first-sentence splitting
  (`split_first_sentence()`, 2026-10-15), markdown clean-up, 24→16kHz
  resampling, and kokoro-pi synthesis.
- **Script**: [`../tests/test_tts.py`](../tests/test_tts.py)
- **Run**: `venv/bin/python tests/test_tts.py` (automatic, no hardware,
  no model) or add `--live` to synthesize with kokoro-pi (needs the
  models built in `models/kokoro-pi`, see CLAUDE.md).
- **Expected**: prints `PASS: sentence split, first-sentence split, clean-up, and 24k->16k
  resampling correct` (plus `, kokoro-pi synthesizes faster than real
  time`) and exits 0.
- **Last confirmed passing**: 2026-09-25, including `--live` (0.37x
  real time).
- **Not covered**: how the voice sounds (judged by ear:
  `venv/bin/python tts.py --audition`), and the spoken conversation as a
  whole (checked live by hand with `coordinator.py --scratch-memory
  --wake-after 10 --save DIR`, see log.md 4.16).

### Coordinator turn

- **Covers**: [Runtime Integration](specification.md#416-runtime-integration-end-to-end-turn)
  build step 4, the [Conversation Orchestrator](specification.md#43-conversation-orchestrator)'s
  `stream_turn()` (2026-10-12; was `take_turn()`) — utterance → Whisper
  → Haiku → reply + memory save, session start/end, noise rejection —
  and the [Sleep-Mode State Machine](specification.md#411-sleep-mode-state-machine)'s
  transitions (`MODE: END_SESSION`/`NAP`, wake from Asleep, the
  sleep-phrase stand-in's Off-Watch-only gating, both timeouts, and
  which Asleep-entry context each path hands Motion), driven
  directly through `_handle_event()`/`_handle_timeout()` without
  starting real audio threads. Also covers three real races found live:
  a multi-sentence reply must keep the mic deaf across its own internal
  sentence gaps, not just after the whole reply ends, or a stray sound
  there can clobber the in-flight reply's tag tracking and silently
  drop a pending `MODE:` tag (log.md 4.16, "Goodnight, Jack" live test,
  2026-10-07); a standalone clip (Motion's idle/excursion/settle-in
  wavs, tagged with their own filename, not a reply-sentence tuple) must
  reopen the mic/spotter as soon as *it* finishes too, or the mic (and,
  once wired in, the real `WakeSpotter`) goes permanently deaf after the
  first one plays in Off Watch/Asleep (log.md 4.11/4.16, found wiring in
  `WakeSpotter`, 2026-10-11); and, once replies started streaming in
  (2026-10-12), a reply's true last sentence can finish playing before
  Haiku's full text is even known to have ended, if TTS/Playback happen
  to be faster than the network - `_finish_reply()` must catch up
  immediately rather than drop the mic reopen/`reply_done` (log.md 4.3).
  Also that On Watch holds the head still exactly while the mic is
  open - held at session start and after each reply (and after a Haiku
  error that never spoke), released when a reply starts playing
  (log.md 4.2, servo noise, 2026-10-14). And that a squawk filler
  (`wavFiles/fillers/`, 2026-10-15) is queued the moment an utterance is
  handed over, ahead of the reply, never the same one twice running;
  that its finishing reopens the mic without firing `reply_done`; that
  Motion is asked for a `squawk_tilt` timed to it; and that
  `filler=False` (`--no-filler`) plays none.
- **Script**: [`../tests/test_coordinator.py`](../tests/test_coordinator.py),
  with fixture `../tests/data/quick_brown_fox_ch1.wav`.
- **Run**: `venv/bin/python tests/test_coordinator.py` (automatic, no
  hardware, no API — a fake Haiku client, now also standing in for
  `.messages.stream()`) or add `--live` for one real Haiku call (needs
  `ANTHROPIC_API_KEY`; a fraction of a cent).
- **Expected**: prints `PASS: coordinator transcribes, calls Haiku, saves
  memory to scratch only, rejects noise, the Sleep-Mode State Machine
  transitions correctly (telling Motion how Asleep was entered), the mic
  stays deaf across a multi-sentence reply's own sentence gaps but
  reopens after, a standalone clip (Motion's idle/excursion/settle-in
  wavs) reopens the mic and spotter too, and a streamed reply's own last
  sentence finishing before it's known to be last still reopens the
  mic/fires reply_done correctly, and the head holds still exactly while
  the mic is open, ... and Haiku gets a [voice: Name] note for a
  confident voice match, [voice: unknown] otherwise` (plus `, live
  Haiku replied`; it also checks the head turns toward each
  utterance's speaker before the squawk, from a fake DoA) and
  exits 0. Everything runs on a scratch copy of `memory/`; the test
  fails if the real `memory.md` changes.
- **Last confirmed passing**: 2026-10-21 (speaker-ID check added).
- **Not covered**: the keyboard wake and the timeouts firing in real
  time (logic checked directly, not the timer); beak-sync/motion
  together with a live reply (checked live by hand against the real
  bird, see log.md 4.16); a real live-device latency measurement for
  streaming (see the new "Streamed Haiku replies" entry below - blocked
  this session on an expired `ANTHROPIC_API_KEY`, not a code issue).
- **Live-watched as wired in, 2026-10-11**: the real `WakeSpotter`
  (`_on_frame`/`_on_playback`, not just `test_wakeword.py`'s mechanism
  checks) against the real bird - wake from Off Watch, sleep phrase
  from Off Watch, and wake from Asleep all fired correctly and
  repeatedly by voice, cycling through the full state machine several
  times. See log.md 4.16 for the full story, including a false alarm
  (0/3 from "Asleep" that turned out to be a session stuck On Watch by
  unrelated STT failures, not a real Asleep-wake bug).

### Clean stop on SIGTERM/SIGHUP

- **Covers**: `coordinator.py`'s `install_stop_signals()` (2026-11-09,
  CLAUDE.md item 11, boot straight into Jack): SIGTERM (systemd stopping
  the service, `sudo poweroff`, `kill`) and SIGHUP (a dropped SSH
  session) raise `Stop` in the main thread, even while it's blocked
  waiting on the event queue, so `run()`'s finally does the same clean
  stop as Ctrl+C. A second signal during that stop is ignored.
- **Script**: [`../tests/test_stop_signal.py`](../tests/test_stop_signal.py)
- **Run**: `venv/bin/python tests/test_stop_signal.py` (automatic, no
  hardware).
- **Expected**: `PASS: SIGTERM and SIGHUP each raise Stop in the main
  thread, even mid-wait, and a second signal during the clean stop is
  ignored`.
- **Last run**: 2026-11-09, pass. Also checked by hand the same day with
  the real program: `coordinator.py --scratch-memory --dry-run --no-home
  --save DIR < /dev/null &`, then `kill -TERM <pid>` after start-up: it
  printed "Stopped (SIGTERM) - clean stop done.", exited 0, and the last
  line of `DIR/serial.log` was the rest move (`b48p35r30y70t1000s`).
- **Not covered**: the real head move (dry-run), and a stop that hangs
  (left to systemd's stop timeout).

### Boot greeting and offline line

- **Covers**: [Running at Boot](specification.md#417-running-at-boot)
  (`coordinator.py --boot`, `OFFLINE_LINE`, 2026-11-09).
- **Script**: part of [`../tests/test_coordinator.py`](../tests/test_coordinator.py)
  (`check_boot_greeting`, `check_offline_line`).
- **Run**: `venv/bin/python tests/test_coordinator.py`
- **Expected**: the overall `PASS:` line. Boot at 23:00, 03:00, 05:00 or
  with the clock unsynced: Asleep, stretch then a silent settle-in,
  nothing played. Boot at 06:00 or 21:00: Off Watch with the 30-minute
  timeout running, one stretch, one squawk at `BOOT_SQUAWK_DB`. Haiku
  unreachable with nothing spoken: the offline line, still On Watch.
- **Last confirmed passing**: 2026-11-09.

### Shutdown button (simulated pin)

- **Covers**: `button.py` (2026-11-09, CLAUDE.md item 11): the
  back-panel button, GPIO26 to ground, not debounced. `LongPress` fed a
  simulated pin that bounces like a real switch: a 5s hold fires once,
  about 5s in; bounce on press/release and a 3s press never fire; a 20ms
  glitch mid-hold doesn't restart the hold, a real 0.5s release does; a
  20s hold fires once; two long presses fire twice; a press held from
  start doesn't count until the button has been released once. Plus the
  `ShutdownButton` polling thread on a fake pin and clock. The
  coordinator side (cut-off, head to rest, farewell, `Stop("button")`,
  from all three modes) is in `test_coordinator.py`'s
  `check_long_press`, and `Playback.clear()` in `test_playback.py`.
- **Script**: [`../tests/test_button.py`](../tests/test_button.py)
- **Run**: `venv/bin/python tests/test_button.py` (automatic, no
  hardware). By hand on the real pin, once wired: `venv/bin/python
  button.py` prints each press/release and "LONG PRESS" (shuts nothing
  down; Jack must be stopped, as he holds the pin).
- **Expected**: `PASS: a 5s press fires once; bounce, short presses and
  mid-hold glitches don't; a real release restarts the hold; a press held
  from start needs a release first; the polling thread calls back once`.
- **Last run**: 2026-11-09, pass (button not yet wired). The whole path
  also checked on the real bird the same day, with SIGUSR1 standing in
  for the press: `coordinator.py --scratch-memory --port /dev/ttyUSB0
  --no-home --save DIR < /dev/null &`, then `kill -USR1 <pid>`: printed
  "[Button held - shutting down]", sent the rest move, played the
  squawk and farewell, and exited 42 about 9s after the signal.
- **Not covered**: the real switch's bounce (watch `button.py` once
  it's wired), and the power-off itself (exit 42 -> the systemd service,
  step 5).

### API key problems

- **Covers**: `apicheck.py` (spec 4.17, 2026-12-08): 401/403 vs. empty
  account vs. transient failures told apart; a failed turn speaks
  `KEY_LINE`/`CREDIT_LINE` with a marked `[api]` journal line (network
  failures keep `OFFLINE_LINE`); the startup/daily key check journals a
  bad key always, speaks it only in Off Watch outside quiet hours, and
  journals recovery.
- **Script**: [`../tests/test_apicheck.py`](../tests/test_apicheck.py)
- **Run**: `venv/bin/python tests/test_apicheck.py`
- **Expected**: `PASS: ...`. No hardware, no API.

### Gesture cues with live Haiku

- **Covers**: Haiku's use of the `GESTURE:` line through the real prompt:
  only ever first (also after a tool result, with a fake light), only the
  eight cues, `MODE:`/`MEMORY:` undisturbed (hard checks); how often
  feeling vs. neutral lines get a cue, and which (reported). Written
  2026-12-08.
- **Script**: [`../tests/gesture_cue_haiku.py`](../tests/gesture_cue_haiku.py)
- **Run**: `venv/bin/python tests/gesture_cue_haiku.py [--repeat 2] [--show]`.
  **Costs real API calls** (a few cents).
- **Expected**: every reply well-formed; few neutral lines cued.

### Reply-cued gestures

- **Covers**: spec 4.12's reply-cued On Watch gestures (built 2026-12-08):
  `SpeechStreamer` reading a leading `GESTURE: <cue>` line off (placed,
  misplaced, `NONE`, tool-turn stretches, any chunk size), whole-reply
  stripping that keeps `MODE:`/`MEMORY:` intact, Motion picking a cue's
  gesture (no repeats, head only, `mirror: toward|away` from the speaker's
  side, left when centered), `play_cue()` layering on the baseline and
  skipping while another one-shot runs, the ambient sway yielding to
  one-shots, and the catalog's cues matching `identity.md`'s list. The
  Coordinator side (cue to Motion when the first sentence starts, unknown
  and misplaced cues journaled) is `check_gesture_cue` in
  `tests/test_coordinator.py`.
- **Script**: [`../tests/test_gesture_cues.py`](../tests/test_gesture_cues.py)
- **Run**: `venv/bin/python tests/test_gesture_cues.py`
- **Expected**: `PASS: ...`. No hardware, no API.

### Streamed Haiku replies

- **Covers**: [Conversation Orchestrator](specification.md#43-conversation-orchestrator)'s
  `SpeechStreamer` and `stream_turn()` (2026-10-12) - the incremental
  sentence splitter and the streaming counterpart of `take_turn()` that
  speaks a reply as it arrives instead of waiting for all of it first
  (the "next lever" flagged in
  [Runtime Integration](specification.md#416-runtime-integration-end-to-end-turn)
  build step 5 since the original build).
- **Script**: [`../tests/test_streaming_reply.py`](../tests/test_streaming_reply.py).
- **Run**: `venv/bin/python tests/test_streaming_reply.py` (automatic,
  no hardware, no API - a fake streaming client).
- **Expected**: prints `PASS: SpeechStreamer matches split_sentences()
  (bar one documented tail-fragment difference) and stops cleanly at
  the MODE:/MEMORY: boundary; stream_turn() calls on_sentence()
  progressively, agrees with take_turn() on the same reply, and rolls
  back history on a mid-stream API error` and exits 0. Checks
  `SpeechStreamer` against `tts.split_sentences()` across several
  sample replies and chunk sizes down to one character at a time (they
  must match, except the one accepted difference: a too-short trailing
  fragment can't be merged backward into an already-dispatched
  sentence, so it's spoken alone instead); that no tag text ever
  reaches a spoken sentence; that `stream_turn()` really does call
  `on_sentence()` before the whole reply (first sentence confirmed
  dispatched well short of the full text having streamed in, not just
  at the end); that `stream_turn()` and `take_turn()` agree on the same
  reply text; and that a simulated network failure partway through
  still rolls back history exactly like `take_turn()`'s own error path.
- **Last confirmed passing**: 2026-10-12.
- **Not covered**: a real live-device latency measurement (see the
  "Coordinator turn" entry above); the real Anthropic streaming
  endpoint's own wire behavior (chunk sizes, timing) - only exercised
  against a fake client here, though `test_coordinator.py --live`
  exercises the real one when `ANTHROPIC_API_KEY` is valid.

### Listener VAD + STT

- **Covers**: [Runtime Integration](specification.md#416-runtime-integration-end-to-end-turn)
  build step 3 and [STT](specification.md#42-speech-to-text-stt) —
  `listener.py`'s VAD end-pointing and turn-taking gate, and `stt.py`'s
  transcription and non-speech rejection.
- **Script**: [`../tests/test_listener.py`](../tests/test_listener.py),
  with fixture `../tests/data/quick_brown_fox_ch1.wav` (Chip on capture
  channel 1, background noise at the start).
- **Run**: `venv/bin/python tests/test_listener.py` (automatic, no
  hardware; needs the model files in `models/`, see CLAUDE.md).
- **Expected**: prints the utterance's start/length and transcript, then
  `PASS: listener segments one utterance, ignores silence and gated
  input; STT transcribes speech and rejects noise`, exit 0. Checks: one
  utterance cut from the recording (start 0.2-0.7s, 3.5-5.5s long);
  silence produces none; `ignore_until()` suppresses one, and going deaf
  then reopening the gate lets it through; the transcript contains
  "jumps over the lazy dog"; real room noise and white noise are
  rejected.
- **Last confirmed passing**: 2026-09-25.
- **Not covered**: pure digital silence (tiny.en says "you" — known,
  see specification.md 4.2); the live mic path, checked by hand with
  `venv/bin/python listener.py --save DIR` (2026-09-25: five utterances,
  two word errors, see log.md 4.16).

### Playback thread

- **Covers**: [Runtime Integration](specification.md#416-runtime-integration-end-to-end-turn)
  build step 1 — `playback.py`: output gain (`OUTPUT_GAIN_DB`, now
  `0.0` — see [Open Issue 26](specification.md#5-open-issues), resolved
  via an external amp), mono→2ch duplication, gapless back-to-back
  queueing, and started/finished events. Also `clear()` (2026-11-09,
  the shutdown cut-off): queued items dropped, the playing one cut at the
  next block, no events for either, and an item played right after kept.
- **Script**: [`../tests/test_playback.py`](../tests/test_playback.py)
- **Run**: `venv/bin/python tests/test_playback.py` (automatic, no
  hardware) or add `--listen` to also play `IllBeBack.wav` then
  `MayGodBless.wav` through the bird (**needs a person listening**).
- **Expected**: prints `PASS: playback gain cap, mono->2ch, gapless
  queue, events, and clear() correct` and exits 0. The automatic part drives the
  audio callback directly with fake buffers: checks both channels are
  identical, samples are scaled by `OUTPUT_GAIN_DB`, the second item
  starts on the very next sample after the first (including mid-block),
  output is silent once the queue is empty, and events arrive in order
  with the right timestamps. `--listen` also checks, on the real device,
  that events arrive in order and total played time matches the clips'
  combined length within 50ms; the listener confirms both clips sound
  clean with no gap or click.
- **Last confirmed passing**: 2026-09-25, including `--listen` (twice,
  confirmed clean by ear).
- **Not covered**: behavior under load (other threads competing for CPU).


### Beak-sync

- **Covers**: [Runtime Integration](specification.md#416-runtime-integration-end-to-end-turn)
  build step 6 — `serial_link.py` (the Serial writer: latest-wins beak
  commands, head commands as an ordinary FIFO not yet used) and
  beak-sync in `playback.py` (RMS envelope → beak angle per block,
  timed against the block's `dac_time`). See
  [4.8](specification.md#48-beak-sync-rms-envelope-extraction).
- **Script**: [`../tests/test_beak_sync.py`](../tests/test_beak_sync.py)
- **Run**: `venv/bin/python tests/test_beak_sync.py` (automatic, no
  hardware).
- **Expected**: prints `PASS: beak mapping, envelope, callback wiring,
  and SerialWriter latest-wins/timing correct` and exits 0. Checks the
  dBFS-to-beak-angle mapping (floor/ceiling/clamping), that sustained
  loud audio opens the beak and sustained silence rests it closed, that
  nothing is sent when no `SerialWriter` is attached, that beak-sync
  sends nothing on an idle stream and stops once a clip's envelope has
  closed (the Asleep clack, 2026-11-13), and that
  `SerialWriter`'s bounded FIFO delay line sends queued beak commands in
  order once each one's `dac_time` arrives, dropping only the oldest if
  it ever backs up past `BEAK_QUEUE_MAXLEN` — all against fake
  buffers/clocks, no serial port or speaker needed.
- **Last confirmed passing**: 2026-11-13.
- **First live watch, 2026-10-06** (`playback.py wavFiles/AlignmentTone.wav
  --beak`, Chip watching the real bird): 7 of 8 tone/silence cycles
  looked well-synced by eye; the first consistently starts late
  (repeatable — see `docs/specification.md` section 4.8 and `docs/log.md`'s
  4.8 history for the full diagnosis and two untested experiments tried).
  `ALIGNMENT_FUDGE_S` and the envelope floor/ceiling/attack/release
  defaults are still untuned — Chip is doing a frame-matched video
  analysis off-line for a precise offset number.
- **Not covered — needs a person watching and listening to the real
  bird**: whether the two first-cycle experiments
  (`ARDUINO_BOOT_DELAY_S`, `WARMUP_CMD`) actually fixed it, and the
  precise alignment offset/envelope tuning above. Procedure:
  `venv/bin/python playback.py wavFiles/AlignmentTone.wav --beak` (opens
  the Arduino) and watch/listen for the beak opening exactly during the
  tone, closing exactly during the silence.


### Capture thread

- **Covers**: [Runtime Integration](specification.md#416-runtime-integration-end-to-end-turn)
  build step 2 — `capture.py`: keeps the chosen capture channel
  (`CAPTURE_CHANNEL`, currently 1) as mono 80ms frames with ADC
  timestamps.
- **Script**: [`../tests/test_capture.py`](../tests/test_capture.py)
- **Run**: `venv/bin/python tests/test_capture.py` (automatic, no
  hardware) or add `--live` to also record 3 seconds from the real
  XVF3800 (no person needed).
- **Expected**: prints `PASS: capture keeps channel 1 as mono 80ms
  frames` (plus `, live stream healthy` with `--live`) and exits 0. The
  automatic part feeds the callback a fake 2-channel buffer and checks
  the right channel comes out, as a 1280-sample frame, as a copy (not a
  view of the device buffer), with the timestamp passed through.
  `--live` checks frame count and size, evenly spaced timestamps, no
  input overflows, and a non-zero signal.
- **Last confirmed passing**: 2026-09-25, including `--live`.
- **Not covered**: which channel is *better* (judged by ear and level
  analysis, see log.md 4.16), and simultaneous playback + capture (checked
  once by hand 2026-09-25, not scripted yet).

### Speaker level ladder (manual, listening)

- **Covers**: [3.2](specification.md#32-seeed-respeaker-xvf3800) /
  [3.3 Speaker](specification.md#33-speaker) — Pi → USB → XVF3800 →
  speaker playback at the fixed 16kHz/S16_LE/2ch format, and where the
  output starts clipping ([Open Issue 26](specification.md#5-open-issues)).
- **Script**: [`../tests/test_speaker_level_ladder.py`](../tests/test_speaker_level_ladder.py)
- **Run**: `venv/bin/python tests/test_speaker_level_ladder.py [clip.wav] [dB ...]`
  (defaults: `DeadMenTellNoTales.wav` at −10, −6, −3, 0dBFS). Sets both
  XVF3800 `PCM Playback Volume` controls to max (60) first, then plays
  the clip once per step, loudest last, with 2s of silence between.
  **Needs a person listening at the bird.**
- **Expected**: every step is audible. The result to record is the
  loudest step that still sounds clean.
- **Last run**: 2026-11-29, PAM8302 external amp (trim pot ~3/4), mounted
  in the bird: −10 and −6 clean, −3 and 0 start to clip; `OUTPUT_GAIN_DB`
  set to −6. Earlier, 2026-09-25, onboard amp, board unmounted on the table: −14 and −10
  clean, −6 crackling, −3 worse (0dBFS was mostly static in an earlier
  one-off play). Same day through headphones on the 3.5mm jack: all four
  steps clean and plenty loud — the clipping is in the speaker path only.
  Record the new ceiling here after any Issue 26 fix.
- **Not covered**: AEC, and anything automated — there's no mic-side
  check that the sound actually came out.

### Audio path tone trace (manual, diagnostic)

- **Covers**: [3.2](specification.md#32-seeed-respeaker-xvf3800) /
  [3.3 Speaker](specification.md#33-speaker) — the analog path XVF3800
  3.5mm jack → amp → speaker, for tracing a dead or intermittent
  connection with a meter, scope or headphones.
- **Script**: [`../tests/tone_trace.py`](../tests/tone_trace.py)
- **Run**: `sudo systemctl stop captain-jack` first (the service holds the
  audio device), then `venv/bin/python tests/tone_trace.py [--freq 800]
  [--level -10] [--channel both|left|right] [--pulse SECONDS]`. Sets
  hardware volume to max, then plays the tone until Ctrl+C. `--channel`
  feeds one output channel only; `--pulse` alternates tone and silence.
  **Needs a person at the bird.**
- **Expected**: a steady tone everywhere along the path. The status line
  flags underruns or a lost device — a Pi/USB-side problem, not wiring.
- **Last run**: none yet (written 2026-11-16 for the replacement amp's
  intermittent audio).
- **Not covered**: anything automated; the person tracing judges.

### DoA walk-around (manual, measurement)

- **Covers**: [Direction of Arrival (DoA) Reader](specification.md#49-direction-of-arrival-doa-reader)
  calibration - which `doa.py` angle is Jack's front, and which way is
  his left.
- **Script**: [`../tests/doa_walkaround.py`](../tests/doa_walkaround.py)
- **Run**: `venv/bin/python tests/doa_walkaround.py --laps 2 [--out
  stt_samples/doa_walkaround.csv] [--window 12]`; `--analyze CSV` re-fits
  an earlier recording. **Needs the real bird, mounted, and as quiet a
  house as possible.** Jack speaks each position aloud (front,
  front-left, left, front-right, right, behind, quiet); count aloud there
  until he speaks again.
- **Expected**: per position, the circular mean and spread of the
  speech-flagged readings from the last 5s of its window; then, for
  `DOA_VALUE` and beam 2, the fitted front angle and direction and how
  often each position read as left/right of front. No pass/fail - a good
  run has the laps agreeing, the front near a multiple of 90 (the
  board's layout), and sides reading on the correct side.
- **Last run**: 2026-10-21, bird at the rear of the enclosure: `DOA_VALUE`
  front 84, median error 17, left/front-left 94%/87% correct,
  right/front-right 100%/100% (centered, it was 124 and 55%/76% - the
  bird blocked a mic). Became `doa.py`'s `JACK_FRONT_DEG`. See log.md 4.9.
- **Not covered**: distance, more than one person, and how the turn
  looks on the bird (that's a live watch).

### DoA per-utterance direction

- **Covers**: [4.9](specification.md#49-direction-of-arrival-doa-reader) -
  `doa.py`'s `DoaTracker`: board-to-Jack angle mapping, and the one
  direction it reports after an utterance.
- **Script**: [`../tests/test_doa.py`](../tests/test_doa.py)
- **Run**: `venv/bin/python tests/test_doa.py` (automatic, no hardware -
  fake readings and a fake clock).
- **Expected**: `PASS: board-to-Jack angle mapping; the direction held
  longest while the person spoke, ignoring Jack's own voice at the
  start, a swing at the end and earlier talkers; too few / scattered
  readings, or a board still where Jack's own sound left it, give None;
  the same person in the same spot is trusted; a person who moved is
  found where they are now; any place Jack's sound moved the board since
  the last line is refused; stream log; session25 replay 8 right / 0
  wrong / 1 none, end-of-line and early; early direction only after
  speech starts, once settled, once per line, within EARLY_WINDOW_S,
  never for Jack's own sound; someone speaking between Jack's sounds
  isn't his sound; session26 replay`. session26's stream
  (`tests/data/doa_session26_stream.csv`) is replayed too: end-of-line 8
  right / 1 wrong, early 5 / 1 / 3 none (the wrong one is the board
  reading -26 for "in front"). Includes the patterns seen live in session23, 24 and
  25, and replays session25's logged stream
  (`tests/data/doa_session25_stream.csv`) through `doa_replay.py`.
- **Last confirmed passing**: 2026-11-08.
- **Not covered**: the real board (polling was checked by hand: ~10
  readings/s, clean stop), and the coordinator wiring (that's
  `test_coordinator.py`'s face-speaker check).

### DoA stream replay

- **Covers**: [4.9](specification.md#49-direction-of-arrival-doa-reader) -
  trying a `DoaTracker` rule change against real sessions before taking
  it to the bird.
- **Script**: [`../tests/doa_replay.py`](../tests/doa_replay.py)
- **Run**: `venv/bin/python tests/doa_replay.py
  stt_samples/sessionNN/doa_stream.csv [--expect="-,front,left,..."]`
  (no hardware; needs a `coordinator.py --port --save` session, which
  writes `doa_stream.csv`).
- **Expected**: per utterance, the answer logged live next to the answer
  today's rules give (marked "changed" where they differ), and the early
  (mid-line) direction with how far into the speech it came; with
  `--expect` (where the person really was, one per utterance, "-" to
  skip), a right/wrong/none score on where the head would end up (both
  capped at the 50-degree turn limit, within 25 degrees).
- **Last confirmed**: 2026-11-08 (session25: live 7 right / 2 wrong,
  replayed 8 / 0 / 1 none).
- **Not covered**: how a turn looks on the bird (a live watch), and
  sessions from before 2026-11-08 (no stream logged).

### Head-turn noise at the mic

- **Covers**: [4.9](specification.md#49-direction-of-arrival-doa-reader) -
  how loud Jack's turn toward a speaker is at the mic, for turning while
  they're still talking.
- **Script**: [`../tests/record_turn_noise.py`](../tests/record_turn_noise.py)
- **Run**: `venv/bin/python tests/record_turn_noise.py [--port /dev/ttyUSB0]
  [--turn-ms 600,1200]` (manual: real bird, quiet room, nobody talking;
  10s lead-in; the head moves).
- **Expected**: a quiet-room level, then per turn the loudest 100ms and
  the first/last second's median; one wav per turn in
  `stt_samples/turn_noise/`. 2026-11-08: quiet -55.8 dBFS; turns peak
  -24 to -33, gone within ~1s; 1200ms only 2-3dB quieter than 600ms.
- **Last confirmed**: 2026-11-08.
- **Not covered**: what the noise does to recognition (next entry).

### Head-turn noise vs recognition

- **Covers**: [4.9](specification.md#49-direction-of-arrival-doa-reader),
  [4.2](specification.md#42-speech-to-text-stt), [4.15](specification.md#415-speaker-recognition) -
  whether a turn during a line hurts STT or speaker-ID.
- **Script**: [`../tests/turn_noise_stt.py`](../tests/turn_noise_stt.py)
- **Run**: `venv/bin/python tests/turn_noise_stt.py stt_samples/session25
  [--turns WAV,...] [--at 1.2]` (no hardware; needs a `--save` session
  and `record_turn_noise.py`'s wavs).
- **Expected**: each line clean and with each turn mixed in, marked where
  the transcript, rejection or voice match changed, then a summary.
  2026-11-08 (session25, turn at 1.2s, tiny.en): 30 and 50 degree turns
  2/118 word changes (both on already-garbled lines), the 100 degree
  side-to-side swing 9/118 at 600ms and 10/118 at 1200ms, no new rejects.
- **Last confirmed**: 2026-11-08.
- **Not covered**: base.en; a turn at other points in the line.

## Wake Word Spotter

### Spotter mechanism (`WakeSpotter`)

- **Covers**: [4.1 Wake Word Spotter](specification.md#41-wake-word-spotter)
  — `wakeword.py`'s `WakeSpotter`, the real-time counterpart of
  `coordinator.py`'s Enter/`sleep` keyboard stand-ins: runs openWakeWord's
  bundled onnx feature pipeline over Capture's 80ms frames, feeding the
  two trained custom classifiers (`wake_phrase.onnx`, `sleep_phrase.onnx`
  — see `docs/log.md`'s 4.1 history for how they were trained).
- **Script**: [`../tests/test_wakeword.py`](../tests/test_wakeword.py)
- **Run**: `venv/bin/python tests/test_wakeword.py` (automatic, no
  hardware — a fake model stands in for the mechanism checks; the real
  `.onnx` files are loaded once for the silence check, CPU only).
- **Expected**: prints `PASS: WakeSpotter gates on ignore_until,
  debounces via cooldown, and the real models load and stay quiet on
  silence` and exits 0. Checks `ignore_until` drops a frame without even
  calling the model (turn-taking, same semantics as `Listener`'s),
  `COOLDOWN_S` lets a sustained high score fire once and then again only
  after the cooldown elapses (with a fake model forcing the score, so
  it's deterministic), and that the real shipped models load and return
  near-zero scores with no detections on digital silence.
- **Last confirmed passing**: 2026-10-12.
- **Live-watched standalone**, 2026-10-11 (`venv/bin/python
  wakeword.py`, real bird, low-level background family noise in another
  room): both phrases detected correctly when spoken, several other
  non-wake phrases spoken in between correctly ignored, no false
  positives, no missed detections. Not this script's job to cover -
  real detection accuracy isn't a mechanism check, and exact
  threshold/patience/cooldown numbers were still spec 4.1's deferred
  real-audio calibration at that point.
- **Wake threshold calibrated, 2026-10-12** (`coordinator.py --save`,
  voice only, no keyboard stand-ins): 5/5 wake attempts fired correctly
  across close/soft/distant delivery and a second speaker, scoring
  0.82-1.00; a stretch of undirected background talk never crossed 0.5.
  `WAKE_THRESHOLD` raised 0.5 → 0.65 on that data (see docs/log.md's 4.1
  history).
- **Sleep threshold checked, left unchanged, 2026-10-12** (same method,
  focused on "Goodnight, Jack"): 4/5 attempts fired cleanly (0.91-1.00);
  the one miss printed nothing at all (scored under the 0.1 debug floor,
  not a near-miss on 0.5), so no threshold number would have caught it.
  `SLEEP_THRESHOLD` left at the vanilla default. `PATIENCE_FRAMES`/
  `COOLDOWN_S` still untouched - no data pointing at either.
- **Not covered**: `PATIENCE_FRAMES`/`COOLDOWN_S` calibration (no data
  suggesting either needs to move). Wired into `coordinator.py` and
  live-watched there too, see `test_coordinator.py`'s entry above and
  log.md's 4.16 history for the full story (closes out build step 7's
  wake-word piece).

## Speaker Recognition

### Speaker recognition (`speaker_id.py`)

- **Covers**: [4.15](specification.md#415-speaker-recognition-voice-id) -
  enrolling and reloading a voiceprint, matching, and the three ways
  `identify()` declines (below threshold, too close to call, too short),
  plus ignoring a voiceprint made with a different model.
- **Script**: [`../tests/test_speaker_id.py`](../tests/test_speaker_id.py)
- **Run**: `venv/bin/python tests/test_speaker_id.py` (needs
  `models/nemo_en_titanet_small.onnx`). No hardware; no household
  voices - a stand-in is enrolled from Jack's own TTS clips.
- **Expected**: `PASS: ...` with the held-out and other-voice scores.
- **Last confirmed passing**: 2026-10-21 (held-out 0.95, other voice 0.06).
- **Not covered**: accuracy on real household voices through Jack's mic,
  and the threshold numbers themselves - that's live calibration.

### Speaker-ID calibration lines

- **Covers**: [4.15](specification.md#415-speaker-recognition-voice-id)'s
  runtime match rule - what `MATCH_THRESHOLD`/`MATCH_MARGIN` should be,
  measured on conversational speech through Jack's mic.
- **Script**: [`../tests/speaker_lines.py`](../tests/speaker_lines.py)
- **Run** (manual, real voices; needs Chip and Kath enrolled):
  `venv/bin/python tests/speaker_lines.py record Chip --port /dev/ttyUSB0`
  - speak ordinary lines to Jack, Ctrl+C when done; repeat with `Kath`,
  and with `other` while a video plays near the bird. `--port` sways
  the head as in On Watch; leave it off for still-head lines. Then
  `venv/bin/python tests/speaker_lines.py score [--show]`. Clips go to
  `stt_samples/speaker_lines/<label>_NN.wav` (git-ignored); `score`
  can be re-run any time, e.g. after a re-enrollment.
- **Expected**: per label, each voiceprint's median and range, then a
  right / WRONG / unsure table for thresholds 0.30-0.50 and margins
  0.05-0.15, the current pair marked `<`. Want: no WRONG at the chosen
  pair, and as few unsure as that allows.
- **Last run**: 2026-10-21, real calibration lines (11 Chip, 11 Kath, 13
  other from a TV clip, all `--port`): at 0.40/0.10, Chip 10/0/1, Kath
  11/0/0, other 0/0/13 - no WRONG at any threshold 0.35-0.50. Labels
  other than an enrolled name or `other` (e.g. `music`, for clips judged
  unfit) are scored the same way as `other`, just listed separately.

### Voice shutdown with live Haiku

- **Covers**: Haiku's side of voice shutdown (2026-11-09, CLAUDE.md item
  11, `memory/identity.md` "Shutting down"): a recognized voice asking to
  shut down gets a confirming question (`MODE: SHUTDOWN_ASK`), a yes gets
  `MODE: SHUTDOWN`, a no or an unknown voice doesn't, "goodnight" stays
  `NAP`, and turning off a light isn't shutting Jack down. Code enforces
  the same rules regardless - `test_coordinator.py`'s
  `check_voice_shutdown` (recognized voice, ask-then-yes, a rejected line
  in between allowed) and `test_mode_tag.py` (the new tags parse).
- **Script**: [`../tests/voice_shutdown_haiku.py`](../tests/voice_shutdown_haiku.py)
- **Run**: `venv/bin/python tests/voice_shutdown_haiku.py [--repeat 2]
  [--show]` (needs `ANTHROPIC_API_KEY`; a cent or two). Scratch memory,
  no home tools.
- **Expected**: one `ok` line per turn and `18/18 turns tagged as
  expected` (6 conversations x 2), exit 0.
- **Last run**: 2026-11-09, 18/18. The unknown voice was turned down in
  character, pointing to the household or the button.
- **Not covered**: real speech (a short "yes" may come back `[voice:
  unknown]`; only the asking line's voice is checked, for that reason),
  and the live shutdown itself.

### Voice notes with live Haiku

- **Covers**: [4.15](specification.md#415-speaker-recognition-voice-id)'s
  runtime wiring - `memory/identity.md`'s "Knowing who's talking"
  guidance for the `[voice: Name]` / `[voice: unknown]` notes.
- **Script**: [`../tests/test_voice_notes_live.py`](../tests/test_voice_notes_live.py)
- **Run**: `venv/bin/python tests/test_voice_notes_live.py [--repeat N]`
  (real Haiku API, scratch memory, no home tools; a few cents). Re-run
  after any `identity.md` change touching names, honorifics or memory.
- **Expected**: one `ok` line per run, then `PASS: 15 runs - ...`. Checks
  Kath's note gets "Mistress" and her memory, Chip's gets "Captain",
  and a `[voice: unknown]` line is never filed under anyone - even right
  after Chip spoke - until they say who they are ("It's Liz" files under
  Liz); the note is never spoken.
- **Last confirmed passing**: 2026-10-21 (15/15).
- **Not covered**: memory *tag* choice (a `[joke]` for a household fact
  was seen in an earlier run), and soft "I'll keep that in mind" replies
  that save nothing.

### Memory tag choice with live Haiku

- **Covers**: [4.5](specification.md#45-memory-subsystem) - which
  `MEMORY:` tag Jack picks: a person's own preference under
  `[household:Name]`, a running bit or nickname under `[joke]`, a
  lights/fans preference under `[automation]`.
- **Script**: [`../tests/test_memory_tags_live.py`](../tests/test_memory_tags_live.py)
- **Run**: `venv/bin/python tests/test_memory_tags_live.py [--repeat N]`
  (real Haiku API, scratch memory, no home tools; a few cents). Re-run
  after any change to `identity.md`'s memory section or `memory.md`'s
  headings.
- **Expected**: one `ok` line per run, then `PASS: 21 runs - every memory
  filed under the expected tag`.
- **Last confirmed passing**: 2026-10-21 (21/21; 17/21 before the
  "Running jokes" heading fix).
- **Not covered**: `[home]` (see `test_home_memory_save.py`), and
  whether a statement should be saved at all.

## Home Automation

### Home-automation tools

- **Covers**: [Home-Automation Tool Schema](specification.md#46-home-automation-tool-schema)
  (`home.py`, 2026-10-18) and the tool round trip in
  [Conversation Orchestrator](specification.md#43-conversation-orchestrator)'s
  `take_turn()`/`stream_turn()` - the allowlist in
  [home-automation-allowlist.md](home-automation-allowlist.md) enforced
  in code against the real inventory CSV.
- **Script**: [`../tests/test_home_tools.py`](../tests/test_home_tools.py).
- **Run**: `venv/bin/python tests/test_home_tools.py` (automatic, no
  network, no devices, no API - a fake vendor link and a fake client).
- **Expected**: prints `PASS: inventory loads only allowed devices;
  refusals never reach a vendor; ...` and exits 0. Checks that only
  `Jack controls = yes` rows load (no ecobee, Office Outlet, broken
  Switch 1, or disconnected Govee lights) with unique names; that
  unknown devices, actions a Type doesn't allow, out-of-range or
  wrong-typed numbers and over-cap irrigation are refused with no vendor
  call; that the fountain pump switches off freely but on only in the
  turn right after Jack asked (a fresh request or a late yes asks
  again), while the rest of a group still switches; that vendor
  failures are reported as failures; and that the round trip speaks the
  lead-in before the tool runs (confirmed failing without
  `SpeechStreamer.flush()`), sends results back, parses tags from the
  final part, keeps history valid, rolls back on an API error, and
  stops after `MAX_TOOL_ROUNDS`.
- **Last confirmed passing**: 2026-10-18.
- **Not covered**: the real vendor APIs (`vendors.py`) - see
  `list_devices.py` for a read-only check that all three answer; live
  control is confirmed by hand (2026-10-18 via `orchestrate.py`, Chip
  watching, every step correct and each device restored afterwards:
  Office Light off/"turn it back on"; Pendant Lights 20%/100%/66%+off;
  Office Fan speed 1/4/2+off; Office Strip Lights on/red/blue at 30%/
  white+off; Courtyard zone started for 3 min, "stop the watering" at
  2 min - stopped; "turn on the courtyard fountain" held and asked about
  water, "No" made no call and the plug's switch read back off).
  Whether Haiku actually asks about the
  fountain's water and only calls again on a real yes - code enforces
  the turn order, Haiku judges the answer.

### Haiku model comparison (manual, diagnostic)

- **Covers**: which Haiku model/settings Jack runs on
  ([spec 4.3](specification.md)) — `compare_models.py`, not part of the
  automatic suite (costs real API calls; persona quality needs a human
  read).
- **Script**: [`../compare_models.py`](../compare_models.py)
- **Run**: `venv/bin/python compare_models.py [--repeat N] [--only
  4.5,5.5-off] [--show]` (needs `ANTHROPIC_API_KEY`). Three scripted
  conversations (office devices, guard rails, chat/memory), 20 turns,
  through the real prompt, tools and allowlist with a fake vendor link -
  no device is switched. Fresh scratch memory per run. One full pass of
  all four configs costs about ten cents.
- **Expected**: per-turn checks (right device calls, MODE tag, memory
  saved) and a summary table: checks passed, median/max time to first
  sentence, median tool-turn time, mean words, $ per turn.
- **Last run**: 2026-10-19 — see `docs/log.md` 4.3 for results.
- **Not covered**: STT/TTS time, real vendor latency, and judging the
  pirate voice - that's done by reading `--show`'s replies.
