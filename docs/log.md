# Captain Jack — Project Log

Companion to `specification.md` (what to build) and `CLAUDE.md` (current
state + active work queue). This file holds what those two deliberately
leave out: design changes, what didn't work, learnings from implementation
and testing, alternatives considered, resolved issues, discussion prior to
a decision, and why a decision was made the way it was. If you're asking
"why is it this way" or "what did we try before this," look here. If
you're asking "what is Captain Jack supposed to do right now," look in
`specification.md`/`CLAUDE.md` instead — they're kept current-state-only
on purpose.

Split into two parts: **Open Issues History**, one entry per
`specification.md` Section 5 issue number (issue numbers are permanent
identifiers, assigned once, never reused or renumbered — a resolved issue
keeps its number and gets tagged `**[RESOLVED]**` in place rather than
deleted), and **CLAUDE.md History**, covering the dated narrative that
used to live in `CLAUDE.md`'s "Done so far" and "Work list" sections.

## Open Issues History

### Issue 1

Originally framed as a conflict: [Use Case
2.7](specification.md#27-personalized-memory)/the goals document assumed
voice ID identifies which household member is speaking, but the brief and
memory design explicitly deferred speaker ID and relied on self-reported
names instead.

**Reframed 2026-09-14, Chip's clarification**: not actually a conflict
between two docs — a three-tier priority for resolving who's speaking,
clarified rather than newly decided:
1. **Voice ID (preferred)**: whether it actually works well enough is
   unknown until the XVF3800 arrives and the scheduled accuracy test
   runs — not a documentation gap, just hardware-gated.
2. **Explicit self-identification (today's working fallback)**: what's
   actually implemented now — fail-closed by design. Flagged 2026-09-14
   as workable but awkward in practice — untested against real
   conversation at any length.
3. **Contextual inference (fallback of last resort)**: guessing who's
   speaking without being told. Not implemented, not designed, and in
   direct tension with the project's established fail-closed principle
   (Haiku is already known to invent placeholder names rather than admit
   it doesn't know). Flagged 2026-09-14 as the riskiest tier — genuinely
   open, not just unwritten.

**Narrowed 2026-09-23**: tier 1's software engine chosen — ECAPA-TDNN
speaker embeddings (enrollment + cosine-similarity matching against
Chip/Kath/Liz's stored vectors; start with a mainstream pretrained
implementation, e.g. SpeechBrain's `spkrec-ecapa-voxceleb`, and only
move to a purpose-trained tiny variant like ECAPA-TDNNLite/TinyECAPA if
real compute pressure appears — the ServoEasing-style
ship-the-stock-thing-first pattern). See
[specification.md#415-speaker-recognition-voice-id](specification.md#415-speaker-recognition-voice-id).

Considered and rejected: Picovoice's Falcon — it does speaker
*diarization* ("who spoke when," anonymous turn segmentation), not
identification against a known, enrolled set, so it doesn't actually
solve tier 1's problem regardless of cost; it's also the same vendor as
Porcupine, whose free tier was confirmed discontinued (see Issue 16),
raising doubt about Falcon's own free-tier status too.

**Correction, same day**: "1. **Voice ID (preferred)**" above (the
2026-09-14 framing) reads as fully hardware-gated on "the XVF3800
arrives" — that's now stale. The XVF3800 arrived and has been
electrically connected to the Pi via USB since 2026-09-20 (see "reSpeaker
XVF3800 arrival and DoA investigation" below); only its physical mounting
to the statue is still outstanding, which may affect acoustics/DoA
somewhat but doesn't block exercising its real mic array. Voice-ID
*prototyping* (the software approach — embedding model + enrollment
flow) can run against the actual board now, not a stand-in mic as
CLAUDE.md's work list previously framed it; only final accuracy
validation genuinely needs the scheduled XVF3800 test referenced in tier
1 above.

### Issue 2

[Persona and Identity Prompt](specification.md#44-persona-and-identity-prompt)
was a minimal stub; the full backstory, pirate speech style, deference
protocol, and conversational-intensity fade from [Use Case
2.2](specification.md#22-persona-captain-jack-the-parrot) weren't
implemented.

**Resolved 2026-09-14**: all four added to `identity.md` as a `## Persona`
section — concrete traits + example lines rather than narrative prose, to
suit Haiku. Treated as a first baseline, not final — untested against the
live API, expected to change once Chip hears it in practice. The
deference rule was originally a one-off hardcoded exception for Kath;
generalized 2026-09-14 into a memory-driven lookup (see Issue 3).

### Issue 3

Gendered deference phrasing ("Captain" vs. "Mistress") needed per-person
gender data with no home in the memory schema.

**Partially resolved 2026-09-14**: gender is now an explicit, hand-set
fact — a leading `- gender: ...` line in each person's existing `###
Name` subsection in `memory.md`, same non-model-writable status as the
heading itself (Jack never proposes or infers it, only reads it). Chip:
male, Kath: female, Liz: female.

**Updated same day**: the honorific itself is *not* derived from gender —
it's its own explicit, hand-set `- honorific: ...` fact, same status as
gender. Chip: "Captain," Kath: "Mistress," Liz: "Matey" — Liz's gender
(female) doesn't determine her honorific, demonstrating they're
independent. The default for anyone with no noted honorific, including a
guest or stranger not in memory at all, is the gender-neutral "Matey,"
replacing the earlier "Captain" default (Chip's own follow-up to a tone
concern raised the same day). `identity.md`'s deference rule reads the
honorific fact directly, never guessing it from gender.

### Issue 4

No memory category existed for location/environment or appointment/
calendar facts, though Use Cases 2.3 and 2.7 assumed Jack tracks both.

**Resolved/split 2026-09-14**: added a `home` tag for the durable-location
half. "Current location" (volatile, needs overwrite not append) deferred
to Possible Future Enhancements rather than solved here. Appointment/
calendar was a separate concern bundled into this issue by mistake — split
out to Issue 23.

### Issue 5

Only the Online mode was implemented; Offline idle-catalog behavior and a
distinct Asleep behavior/state machine were undesigned.

**Partially resolved 2026-09-20**: the state-machine/transition-logic half
is now designed, and modes renamed Off Watch/On Watch/Asleep (Chip's
call: Offline and Asleep were both, in fact, "offline" and both ran idle
behavior off local catalogs, just different ones, so "Offline" didn't
actually distinguish anything; "Asleep" was always the right name for
what it describes). **Narrowed further 2026-09-20**: Off Watch's and
Asleep's behavior-loop mechanism is also designed (ambient/excursion
model for Off Watch/On Watch, plain sequence for Asleep).

### Issue 6

Wake word, end-session phrase, and go-to-sleep phrase were all unchosen —
no mode-transition trigger existed.

**Resolved 2026-09-20**, though not the way originally framed as "three
phrases to pick": wake phrase = "Ahoy, Captain Jack" (fixed, locally
spotted, works from either dormant mode); go-to-sleep phrase = "Goodnight,
Jack" (fixed, locally spotted, Off Watch → Asleep only); end-session and
the On-Watch → Asleep nap request are *not* fixed phrases at all — Haiku
reads the intent from natural phrasing via a meta-tag on its reply.

### Issue 7

Gesture storage location was unresolved — Arduino-resident (interpreted
from a `GESTURE <id>`) vs. Pi-composed primitive sequences — blocking a
final serial protocol spec.

**Resolved 2026-09-14**: Pi-composed. Rationale: keep as much off the
Arduino as possible. The Arduino ends up with zero autonomous behavior —
it only ever executes the most recent command the Pi sent it, so if the
Pi is down, crashed, or hasn't booted, Jack is simply motionless and
silent (no local idle/gesture fallback of any kind). Accepted as correct
behavior, not a gap.

### Issue 8

Beak-easing ownership was unresolved: whether smoothing happens in the
Pi's RMS envelope extraction, the Arduino's easing library, both, or
neither.

**Resolved 2026-09-14**: all beak smoothing lives in the Pi's RMS
envelope extraction; the Arduino applies whatever `BEAK` value it
receives directly to PWM, no easing. Rationale: `BEAK` updates already
arrive at ~30–50Hz (every 20–33ms), near the Arduino's 20ms PWM floor, so
there's barely a gap for a cubic-easing pass to smooth over — unlike a
gesture waypoint, which is hundreds of ms from the next. A correct
envelope extractor already needs attack/release-style smoothing to
produce a good envelope in the first place, so the smoothing effectively
already exists on the Pi side, at no extra cost, before a value is ever
sent. Consistent with the Arduino-thin principle from Issue 7.

### Issue 9

The Pi→Arduino serial framing had two unreconciled descriptions (the
brief's loose sketch vs. `Arduino-command-structure.md`'s fixed-width
proposal), plus open questions on ACK/retry, gesture interruptibility/
preemption, layering/blending, and baud-rate timing math.

**Partially resolved 2026-09-14**: the two framing descriptions were
reconciled into one fixed-width design. Left open, narrowed to what that
design explicitly left unpinned: exact per-axis offsets/ranges,
worst-case transmission time re-derived against the reconciled format,
and ACK/timeout-retry. Gesture interruptibility and layering were dropped
from this issue's scope (see Issue 24) — not a link-level concern.

**Resolved 2026-09-15**: command syntax locked down and implemented
(variable-length, self-delimiting `b`/`p`/`r`/`y`/`t`/`s` syntax),
superseding the fixed-width framing reconciled the day before. All three
items this issue left open are now resolved: per-axis offsets/ranges are
pinned by the shipped firmware; worst-case transmission time is accepted
as non-blocking even allowing up to 2x error in Chip's informal
under-2ms-per-command estimate; ACK/timeout-retry is judged unnecessary
given the self-resyncing design's robustness (both Chip's call, not
further measurement).

**Confidence note, 2026-09-15**: the shipped syntax is treated as settled
going forward — further testing is expected to refine implementation
details (calibration offsets, exact timing bounds), not the syntax
itself. If that assumption turns out wrong, that's a bug to call out and
deal with when found, not a reason to reopen the syntax question.

**Correction, 2026-10-06**: that confidence note held for the syntax, but
`specification.md`'s per-axis range/offset numbers themselves had
drifted from the shipped firmware (found while building beak-sync, see
[4.8](#48-beak-sync-rms-envelope-extraction)) — it said beak was nominal
0–45; `ServoControl.ino`'s actual `BEAK_RANGE` is 60 (head axes were off
too: pitch/roll 0–50 not 0–60, yaw 0–130 not 0–90). The firmware itself
was never wrong, only the prose describing it. Fixed by reading the
constants directly rather than trusting the existing text.

### Issue 11

Minoston's integration path (direct API vs. a Z-Wave/Zigbee hub) was
flagged as unknown in the allowlist from the start, and its one device
was left off Jack's list on 2026-10-18. **Resolved 2026-10-19 as moot**:
Chip removed that device from the Minoston app and will either add it
to Smart Life directly or replace it with a device Smart Life
recognizes, so Minoston is dropped from the project.

### Issue 15

No `tests.md` existed, despite the goals document requiring at least one
test per use case and per hardware/software functional block.

**Partially resolved 2026-09-14**: `tests.md` now exists, with its first
test (the `home` memory tag). Coverage is still far short of "one test
per use case and per functional block" — most implemented blocks (memory
save/dedup beyond `home`, the orchestrator's conversation loop, persona/
identity behavior) have none yet.

### Issue 16

TTS and wake-word engines were unselected; STT was only tentatively
"local Whisper."

**Narrowed 2026-09-23**: wake-word and STT engines chosen, after
comparing options via web research.

**Wake word — openWakeWord**: chosen over Picovoice's Porcupine, whose
free tier was confirmed discontinued as of 2026-06-30 (Porcupine is now a
paid product; Picovoice's Falcon, considered separately for speaker
recognition, shares the same vendor — see Issue 1). openWakeWord is fully
open-source with no account/key/network dependency at runtime, is what
Home Assistant's own voice project standardized on (active development,
unlike discontinued Snowboy or orphaned Mycroft Precise), and is cheap
enough on Pi-class hardware that running both custom phrases
simultaneously (wake + sleep) is a non-issue: a single Raspberry Pi 3
core runs 15-20 concurrent openWakeWord models in real time. Both of
Jack's phrases ("Ahoy, Captain Jack" / "Goodnight, Jack") are
non-standard multi-word phrases with no pre-trained model available, so
each will need training via openWakeWord's synthetic-TTS-data pipeline
(the same method used for its own shipped models) rather than hand-tuned
matching.

**STT — Whisper via `whisper.cpp`, plus Silero VAD**: model size (tiny
vs. base) deliberately left open pending on-device experimentation — real
Pi 5 CPU-only benchmarks put tiny comfortably faster than real-time, base
only borderline real-time at 4 threads, and small at roughly 0.4-0.6x
real-time (a 10-minute clip taking 17-25 minutes), ruling small out
outright. Silero VAD chosen as a pre-pass for utterance end-pointing
(whisper.cpp doesn't have this built in — there's an open, unmerged
feature request for it) — it's the standard current pairing (the
"wake-word → VAD → STT → LLM → TTS" shape is the documented 2026
self-hosted voice-assistant pipeline) and it directly targets
whisper.cpp's known silence/noise hallucination failure mode by only
ever feeding it real speech.

**Local-LLM ASR cleanup stage — considered and rejected**: initially
proposed alongside Whisper, dropped after two problems surfaced. First,
running a second model inference pass after Whisper adds real latency on
hardware that's already CPU-only and has no headroom to spare. Second,
and more fundamentally, the actual consumer of the transcript for
ordinary conversation is Haiku itself, which already tolerates typical
ASR noise as part of normal language understanding — a dedicated local
corrector would be strictly less capable than Haiku while duplicating
work Haiku already does for free. The research literature on this
technique confirms the risk: LLM-based ASR correction reduces error
mainly when the input transcript's error rate is already high, and
otherwise risks paraphrasing away text that was already correct. Where
correction actually would matter — the wake/sleep-phrase spotter and
home-automation intent parsing, neither of which goes through Haiku — a
whole second LLM per turn is a heavy fix for a narrow problem; Silero VAD
gating addresses the specific known Whisper failure mode more directly
and far more cheaply.

**Left open**: TTS engine is still unselected.

**Narrowed further, 2026-09-23 (same day)**: TTS engine research turned
up a real quality-vs-edge-feasibility landscape, not a clean pick. Chip's
deciding criterion, stated explicitly: voice quality is critical to the
project being perceived as a success by a non-technical listener —
movies set the expectation, and seeing Jarvis (via jaredrhod's backtalk)
already meet that bar for a similar local-only voice reinforced it as
achievable, not just aspirational.

Findings, broadest first:
- **Chatterbox** (Resemble AI, MIT): the actual open-model quality
  ceiling right now — beat ElevenLabs in blind preference tests, 65.3%
  to 24.5%. Set aside for this project regardless: 0.5B params, built
  for GPU inference, no Pi-optimized port exists. Worth remembering if
  the project ever gains a GPU budget; not viable on Pi 5's CPU-only
  hardware today.
- **Kokoro-82M** (Apache 2.0) — independently validated (not just
  because backtalk/Jarvis uses it) as the best realistic choice for
  actually-local/edge deployment among current open models; separately
  reported at a 4.5 MOS, beating every proprietary model tested on one
  benchmark. The catch: stock Kokoro-82M benchmarks at only ~0.91-0.93x
  real-time on 2 ARM cores — can't reliably keep up with live speech on
  stock Pi-class CPU. `kokoro-pi` (a community ARM-optimized fork: fused
  int8 kernel + clause-by-clause streaming) closes that gap — ~2x faster
  synthesis, ~6x faster time-to-first-audio — at the cost of being a
  small, single-maintainer project rather than a well-trodden one.
- **Piper** (MIT) — the well-trodden, rock-solid Pi choice (same
  Rhasspy/Home-Assistant-voice ecosystem as openWakeWord), 8x+ real-time
  on the same ARM cores, but the more robotic/"classic TTS"-sounding
  option. Kept in mind as a fallback, not chosen as a candidate for the
  bake-off — quality is the deciding criterion here, and Piper is the
  known-weaker voice on that axis.
- **Supertonic-3** (ONNX-native, 99M params): comparable size to Kokoro,
  independently competitive-or-faster in CPU benchmarks (official: 5x
  real-time on a 16-thread CPU; an independent bench found ~3.2x
  real-time at a usable quality setting) — but no confirmed
  Raspberry-Pi/4-core-ARM-specific benchmark was found, unlike
  `kokoro-pi`'s real ARM numbers. A genuine open question, not dismissed
  on suspicion alone.

**Plan of record**: an empirical bake-off on the real Pi — `kokoro-pi`
vs. stock Supertonic-3 — judged primarily by ear (voice quality, per
Chip's stated priority) with real-time throughput as a secondary check.
Chatterbox and Piper are not part of the bake-off (former hardware-
infeasible now, latter a known-quality fallback, not a quality-optimizing
candidate). **Blocked** on the XVF3800's speaker being wired (2-pin JST
connector in transit, ETA ~2026-09-27) — can't judge voice quality
without being able to hear the output. See
[specification.md#47-text-to-speech-tts](specification.md#47-text-to-speech-tts).

### 4.1 Wake Word Spotter

**Confidence threshold methodology, 2026-09-23**: rather than pick
numeric accept/reject thresholds for the wake ("Ahoy, Captain Jack") and
sleep ("Goodnight, Jack") phrases on paper, decided the methodology and
starting point only — neither custom model is trained yet, and there's
no real household ambient-audio corpus to calibrate against, so a
specific number would be arbitrary. Grounded in openWakeWord's own
documentation rather than invented: its models score each 80ms frame
0-1, the documented default threshold is 0.5, and its own commonly-cited
target is <5% false-reject rate / <0.5 false-accepts per hour, calibrated
against a representative sample of real ambient audio (speech, noise,
music) — not a number that can be picked in the abstract.

Decided: thresholds are tuned **per-phrase**, not shared (the two models
are independently trained and won't share a score distribution). Both
start from openWakeWord's 0.5 default and target bar. One deliberate
asymmetry on top of that default: the **wake** phrase is biased stricter
(test above 0.5, loosen only if false-rejects prove annoying) since a
false accept there means an unprompted activation — the more disruptive
failure for a household companion — while a false reject only costs
repeating the phrase. This mirrors the fail-closed posture already
established for memory saves and the no-guessing self-ID fallback (Issue
1), applied to a new part of the system rather than invented fresh. The
**sleep** phrase stays at the vanilla default — an unwanted "go quiet" is
a softer failure than an unwanted wake, so there's less reason to bias
it. Actual calibration happens as part of the wake-word groundwork
already queued once the board can be exercised for real (see
`CLAUDE.md`'s work list) — not a separate task.

**Custom model training started, in progress 2026-10-07/08**: Chip
began training both custom models (item 9 of CLAUDE.md's work list) on
Colab, using a community-maintained notebook
([alfiedennen/openwakeword-colab-2026](https://github.com/alfiedennen/openwakeword-colab-2026))
rather than openWakeWord's own official notebook, since the official
one is reported broken since 2023 (Python-version/dependency rot) and
the community fork specifically claims to fix that.

The wake-phrase ("Ahoy, Captain Jack") run completed and produced
`wake_phrase.onnx` (now in the repo root - **not yet validated**, see
below), but needed on the order of 30 manual error-patch-restart
cycles with another AI (Gemini) to get there. The sleep-phrase
("Goodnight, Jack") rerun hit a new, more fundamental error: Colab's
current default runtime has moved to Python 3.13, and `piper-phonemize`
(a dependency of both notebooks, for TTS-based positive-sample
generation) has no prebuilt wheel for 3.13 yet - attempting to build it
anyway led to an ABI mismatch (`undefined symbol:
espeak_TextToPhonemesWithTerminator`), most likely a conflicting
system-installed espeak-ng shadowing the one the wheel bundles.

Fix in progress: Colab's "Use fallback runtime version" command
(Command Palette, `Ctrl+Shift+P`) rolls the VM back to an older image.
The earliest offered snapshot (2025.07) came up as Python 3.11.13 -
old enough to avoid the 3.13/piper-phonemize problem entirely. Rerunning
the whole notebook from scratch on that snapshot got much further with
far fewer errors (none fatal through section 5) than the original
3.13-based attempts - strong evidence the Python version, not the
notebook's own logic, was the real root cause of most of Gemini's 30
patches. It then stopped at section 6 with a silent Colab disconnect
(no Python traceback) - cause not yet identified (the usual suspects are
tab-inactivity disconnects or free-tier GPU/RAM reclaim after a lot of
GPU time used today); the resource-usage indicators and runtime log were
both unavailable to check after the disconnect. Paused here for the
day - picking back up with a fresh Colab session, same approach
(fallback runtime to 2025.07, Python 3.11.13).

**The disconnect saga, 2026-10-09/10**: resuming the next day on a fresh
session (still 2025.07/Python 3.11.13), disconnects kept recurring,
consistently in cell 7 (downloading the 17GB ACAV100M negative-feature
set) or cell 8 (downloading/converting FMA-small's ~8GB of background
noise for augmentation) - regardless of Colab tier. Moved from free to
Pay-As-You-Go with no change. Chip raised using his own desktop's RTX
2060 (adequate - one documented case trained openWakeWord with no GPU
at all) via WakeLab or WSL2 as an escape hatch, but both still require
rebuilding the same dependency surface (openWakeWord's own checkout,
piper-sample-generator, Piper voices, precomputed negative/validation
`.npy` files) on a platform Chip isn't set up to administer himself -
set aside in favor of fixing cells 7/8 in place first.

Root-caused and fixed two real problems, then systematically eliminated
everything else as a cause of the disconnects themselves:
- **FMA's host was simply unreliable** - an 8GB zip on a university
  (UNIL/SWITCH) cloud server, not a CDN. Replaced FMA entirely with
  **ESC-50** (environmental sounds, a ~600MB zip hosted on GitHub) for
  the same background-noise-augmentation role - far smaller and far more
  reliably hosted. Rewrote cell 8 around it, with per-file resume logic
  (skip filenames already converted) carried over from the original.
- **ACAV100M's 17GB download was single-stream and slow enough that any
  disconnect lost a lot of ground.** Rewrote cell 7 to fetch it via
  `aria2c` (16 parallel connections, resumable) instead of a single
  `requests` stream - dramatically faster, buying enough time margin
  that cells 7 and 8 (and then 9 and 10) finally completed in one run.
- Ruled out, in order, as explanations for the disconnects themselves:
  disk-space exhaustion (confirmed 59GB free via `df -h /content`), GPU
  preemption (disconnected on a CPU-only runtime too), tab/idle
  inactivity (disconnected even with the tab focused and the mouse kept
  moving), and a hung ffmpeg subprocess (disconnected mid-conversion at
  a steady, un-stalled rate, and a subprocess timeout fix didn't help).
  Compute-unit exhaustion was also ruled out (98+ units remained each
  time). Leading theory, never confirmed (Colab gave no specific reason
  beyond "hosted runtime disconnected," and no logs were ever
  accessible after the fact): a fixed total session-duration cap, with
  disconnects landing wherever elapsed time happened to run out that
  run - consistent with later disconnects recurring at cell 10, cell 11,
  and cell 12 on different attempts, not just cells 7/8.
- One copy/paste `SyntaxError` turned out to be SSH/clipboard
  corruption from copying more than one terminal screen at once, not a
  real code bug - fixed by pasting through an intermediate plain-text
  file with a larger terminal window.

**Checkpointing to Google Drive to survive disconnects, 2026-10-10**:
since a full disconnect wipes `/content` but a fixed-duration cap can't
be worked around, the next best thing is making each expensive step's
*output* durable so it never has to be redone. Chip created a Google
account and Drive folder solely for this (explicitly scoped to avoid
the "once it's on, it's hard to turn off" problem he's had with
iCloud/OneDrive on his other devices - a Colab-only browser mount
doesn't install anything on his phone or desktop). First attempt wrote
training clips directly to the Drive-mounted path during generation and
appeared to fail silently (files reported as generated, but none
visible on Drive) - initially diagnosed as Google Drive's FUSE mount
being too slow/unreliable for thousands of small file writes (a real,
commonly-reported limitation), but reading openWakeWord's own
`train.py` source (around the lines the notebook's own comments
referenced) found the actual cause: `generate_clips` always writes to
a path it constructs itself (`output_dir/model_name/<category>`) and
completely ignores the `positive_clips_train_dir`-style keys in
`my_model.yaml` that the wrapper cell's resume-check (and the
Drive-redirect attempt) were reading/writing - two different
conventions for "where do the clips live" that happened to coincide by
default and silently diverged once either was edited. The clips had
actually been generating correctly all along, just not where anything
was checking.

Settled design: generate locally (fast, already reliable) and
checkpoint the *real* output directory to Drive as a single zip
archive after the fact - one large write Drive handles fine, instead of
thousands of small ones it doesn't. Applied this pattern twice: to
cell 8's `fma_wav` output, and to the real clip directories (first
fixing the yaml keys to actually match `output_dir/model_name/...`,
then zipping that). A restore cell runs right after the Drive mount and
before each expensive step, extracting the matching checkpoint if one
exists; both cell 8 and cell 11's own pre-existing per-file/per-category
resume logic then transparently skips what's already there. The same
checkpoint-clips cell gets re-run again after cell 12 (the 16kHz
resample step) to capture the resampled version, so that step never has
to be redone either. Cells got labeled in the notebook (Restore
fma_wav / Checkpoint fma_wav / Restore clips / Checkpoint clips) so this
reconstructs cleanly for the sleep-phrase run.

**`wake_phrase.onnx` trained and validated, 2026-10-10**: with the GPU
runtime (L4) and all of the above in place, cells 1-15 completed in one
run. Training (cell 14, 24,000 steps across three stages) finished in
~2.3 minutes against the notebook's own 30-40 minute estimate - alarming
at first glance, but the printed per-checkpoint metrics (recall and
accuracy climbing, false-positive rate dropping as negative-class
weight ramped up, 26 checkpoints saved) show genuine convergence; the
mismatch is because the actual model is tiny (a 2-layer MLP, batch size
~128) and L4 is fast, not because training was skipped. Final
checkpoint-selection logic (require simultaneous 90th-percentile
accuracy/recall and 10th-percentile false-positive-rate across the 26
saved checkpoints) qualified zero candidates - expected behavior for a
strict three-way intersection over a small sample, with a documented
fallback to the single checkpoint with the lowest false-positive rate.
Exported `wake_phrase.onnx` (791KB); an onnxruntime sanity check
immediately after export reproduced the selected checkpoint's own
recall (0.748), confirming the file matches what was actually selected.
Final stats: accuracy ≈0.873, recall ≈0.748, false-positives ≈0.05/hour.
(The export cell's very last printed FP/hour line - 0.50 - is a
cosmetic bug reading the last training step's snapshot rather than the
exported checkpoint's own stats; the real number is 0.05.) Copied off
Colab via browser download, committed, and pulled onto the Pi,
replacing the earlier 30-patch, never-validated `wake_phrase.onnx`.

**`sleep_phrase.onnx` trained and validated, 2026-10-11**: the
Drive-checkpoint infrastructure paid off immediately - a disconnect
after cell 11 cost nothing, since the rerun restored from the checkpoint
and finished. Same convergence pattern as the wake phrase (23
checkpoints saved, best val_fp_per_hour 0.00), same zero-checkpoints-
qualified-fallback-to-single-best path, and the onnxruntime sanity
check again reproduced the selected checkpoint's own recall (0.594)
exactly. Final stats: accuracy ≈0.794, recall ≈0.594,
false-positives ≈0.10/hour (the export cell's last FP/hour print -
0.70 - is the same cosmetic last-step-snapshot bug noted above; the
real number is 0.10). Recall is noticeably lower here than the wake
phrase's 0.748, but that's an acceptable asymmetry given the
methodology already decided above: the sleep phrase stays at the
vanilla 0.5 threshold (an unwanted "go quiet" is a softer failure than
an unwanted wake), and there's headroom to lower that operating
threshold later during real-audio calibration - trading some of the
spare false-positive margin for better recall - without retraining.
Copied off Colab, committed, and pulled onto the Pi.

**Correction and contribution back, 2026-10-12**: the final validated
runs above (both `wake_phrase.onnx` and `sleep_phrase.onnx`) actually
used Colab's **2026.04** fallback snapshot (Python 3.12), not the
2025.07/Python 3.11.13 one noted earlier in this section - per Chip.
The notebook that trained both models is now committed as
`train_wakeword.ipynb` (outputs kept). Since the upstream notebook repo
has five open PRs and no merges since its initial commit, its changes
were written up as an issue rather than a PR or a public fork (Chip
didn't want to maintain a fork):
[alfiedennen/openwakeword-colab-2026#9](https://github.com/alfiedennen/openwakeword-colab-2026/issues/9) -
fallback runtime, aria2c for ACAV, ESC-50 for FMA, Drive zip
checkpoints, the clip-dir pitfall, and the misleading final FP/hour
print. Posted text kept in `docs/community/openwakeword-colab-issue.md`.

**Still outstanding**: both custom models are now trained and
validated, but training them is necessary, not sufficient, for item 9 -
the actual Pi-side wake-word spotter module (loading both `.onnx` files
via onnxruntime inside the Capture/Listener pipeline, replacing the
Enter/`sleep` keyboard stand-ins) is not built yet. That also unblocks
real-audio calibration of both phrases' operating thresholds (section
4.1's methodology above), which can't happen until the spotter exists
to run them through.

**Wake threshold calibrated, 2026-10-12**: with the spotter built and
live-validated (item 33), ran a real calibration session -
`coordinator.py --scratch-memory --save`, voice-only, no keyboard
stand-ins - covering close, soft, and distant delivery, plus a second
speaker (Kath, from the kitchen). All 5 wake attempts fired correctly,
scoring 0.82-1.00; the weakest was the soft+distant one, still well
clear of the 0.5 starting point. A stretch of ordinary background
conversation, not directed at Jack, never crossed 0.5 either -
`coordinator.py`'s live `[spotter] wake=.. sleep=..` readout (added with
the spotter itself, see 4.11/4.16 history) made both the positive and
negative data visible without extra instrumentation. On that data,
raised `WAKE_THRESHOLD` from 0.5 to 0.65 in `wakeword.py` - still well
under the weakest real attempt, with more margin against false accepts,
per this section's "bias stricter" call. Left `SLEEP_THRESHOLD`,
`PATIENCE_FRAMES`, and `COOLDOWN_S` unchanged - no real sleep-phrase
attempt happened this session (Chip typed the keyboard `sleep`
stand-in once mid-conversation instead, which was correctly ignored -
that event only fires from Off Watch, confirmed at
`coordinator.py`'s `_handle_event`); next live session will focus on
saying "Goodnight, Jack" aloud instead.

Two results logged as "garbled" from that same session turned out to be
a separate thing: STT accuracy dropping on quiet/distant speech (e.g.
"That's all for now, Jack." heard as "I saw for now Jack." at p=0.35),
not a wake-spotter miss - the spotter fired correctly in both cases.
See [4.2](#42-speech-to-text-stt) - not addressed here, flagged as a
separate, real finding about far-field STT quality.

**Sleep threshold left unchanged, 2026-10-12**: a second session that
same day focused on "Goodnight, Jack" specifically - voice only, Enter
used between cycles just to get back On Watch quickly. Of 5 real
attempts, 4 fired cleanly and printed (1.00, 1.00, 0.91, 1.00 - each
followed by 0-3 extra `[spotter]` lines as the same utterance's score
decayed across a few more frames; `COOLDOWN_S` correctly suppressed any
of those from re-firing, it's the debug *print* that isn't
cooldown-gated, printing every frame above the 0.1 floor regardless).
The 5th attempt, spoken softly, printed nothing at all - meaning it
scored under that same 0.1 floor, not merely under the 0.5 threshold.
That rules out a threshold fix: nothing between 0.1 and 0.5 would have
caught it, since it never got that high in the first place. Left
`SLEEP_THRESHOLD` at the vanilla default accordingly - matches this
section's own call that an unwanted "go quiet" is the softer failure,
less reason to bias it, and the real data here doesn't argue for moving
it either way.

One attempt in that session was a bonus data point, not a sleep-phrase
test: Chip said "Goodnight, Jack" conversationally during an On Watch
turn rather than as the fixed phrase. The spotter still scored it (the
debug print is just suppressed while On Watch - see
`coordinator.py`'s `_on_spotter_score`) but the actual transition went
through Haiku's own `MODE: NAP` tag instead, per
[4.11](#411-sleep-mode-state-machine)'s existing "no fixed phrase from On
Watch" design - worked correctly, not a new path. STT heard it as "Good
night, Jack." at p=0.42, distinctly lower than the same session's other
phrases (0.65-0.70) - consistent with the missed spotter attempt above:
people likely say "goodnight" more quietly than everyday speech, which
costs confidence on both paths the same way. Not something a threshold
number fixes either; noted as a real, cross-cutting observation rather
than acted on.

A separate, unexplained timing anomaly surfaced in the same session:
one reply's `[first audio Xs after you stopped talking]` read 5.55s
against a 3.2-3.8s baseline everywhere else that session, but - unlike
the similar-looking anomaly from the previous day (see
[4.2](#42-speech-to-text-stt)) - `stt_s` itself was perfectly normal
(1.00s) this time, so it isn't the same slow-whisper-decode pattern.
Left open; no `--save`-able root cause found yet beyond "happened once,
on a badly garbled utterance Haiku still correctly read as end-of-
session intent from."

### 4.2 Speech to Text (STT)

**Confidence/no-speech threshold methodology, 2026-09-23**: same
treatment as [4.1](#41-wake-word-spotter), decided the same day and
explicitly asked to apply the same philosophy — mechanism and starting
point now, specific numbers deferred to real testing. Found the
mechanism is already built into whisper.cpp, not something to add:
`whisper_full_params` exposes `no_speech_thold` (silence probability,
reference default 0.6), `logprob_thold` (decode confidence, default
-1.0), and `entropy_thold` (whisper.cpp's repetition/hallucination-loop
detector, default 2.4, functionally equivalent to the Python reference's
`compression_ratio_threshold`) — OpenAI's own reference defaults,
confirmed present in whisper.cpp specifically (not assumed from the
Python API), not invented for this project.

Numbers aren't set because the model size (tiny vs. base, still open —
see [4.2](specification.md#42-speech-to-text-stt)) isn't chosen and
there's no real household audio to calibrate against yet.

Clarified this is a second, distinct layer from Silero VAD, not
redundant with it: VAD decides *when to record at all*, cheaply, before
whisper.cpp ever runs; these three thresholds catch what slips past VAD
post-transcription — a noise burst energetic enough to trigger VAD but
not actual words, or genuinely garbled speech.

Same asymmetric bias as the wake/sleep thresholds, same direction and
same underlying reasoning (continuing the project's fail-closed
throughline — memory saves, self-ID, now both threshold decisions): bias
toward the reference defaults' stricter side, since trusting a garbled/
hallucinated transcript and sending it to Haiku wastes an API call and
produces an immersion-breaking non-sequitur reply, worse than a false
reject costing a repeat.

One STT-specific point beyond the number itself: a wake-word false
reject is invisible (try the phrase again), but silently dropping a
low-confidence segment mid-conversation (On Watch) would read as Jack
being broken rather than "didn't hear that." Decided the reject path
needs an explicit, in-character prompt rather than silence — the same
kind of canned-response pattern already used for idle/Asleep clips.

**A reused whisper.cpp Model drifts across calls, found and fixed
2026-10-12**: the 2026-10-11 live sessions' "text output is frequently
repeated and often garbled" complaint (same phrase coming out as totally
different, wrong text on different attempts) turned out not to be real
accuracy/noise at all. `coordinator.py` built one `STT` (and so one
underlying `pywhispercpp.model.Model`) at startup and reused it for every
utterance in the session, same as `listener.py`'s standalone mode and
this session's own first draft of `compare_stt.py`. `no_context=True`
only disables *text* context carryover between calls - it says nothing
about the Model's internal decode buffers. Proven with a real recorded
session (`coordinator.py --scratch-memory --save stt_samples/session1`,
seven utterances, a mix of short test phrases and two long quoted
passages): transcribing each saved `.wav` through one persistent `STT`,
in order, reproduced real flip-flops seen live - the same short phrase
("That's all for now, Jack.") came back with a different name each
re-run of the whole sequence, and one utterance's probability (0.26 vs.
0.30, straddling `PROB_FLOOR`) swung it between accepted and rejected
from one run to the next on identical audio. Re-running the exact same
`.wav` files through a *fresh* `STT("tiny.en")` per utterance gave fully
deterministic, consistently-correct results every time, confirming the
reused Model (not the audio or the model size) was the cause. A fresh
Model costs about 0.08-0.1s to construct (both tiny.en and base.en, Pi
5) - trivial against decode time (0.35-2.5s on this session's clips) - so
`stt.py`'s `STT.transcribe()` now builds one per call instead of once in
`__init__`. `compare_stt.py` (new - a small diagnostic tool, not part of
the automatic suite, reads a `--save` directory and runs named models
side by side for a human to judge against what was actually said) had
the same bug in its first draft and was fixed the same way. Regression
test (`tests/test_stt.py`'s `check_fresh_model_per_transcribe`) counts
real `Model()` constructions against `transcribe()` calls through one
`STT` instance; confirmed via `git stash` to fail (1 Model built for 3
calls) without the fix and pass with it.

Same recorded session also surfaced a second, independent bug: the
24.8s Preamble-quoting utterance (correctly transcribed, just one word
off - "do ordain" came out "Dour dein") was rejected as "repetition"
anyway. `is_repetition_loop()`'s rule (a 3+-word phrase appearing twice)
checked *anywhere* in the text, with no limit on distance - true
hallucination loops (every existing example, both the 2026-09-25 retry
loop and gibberish-echo cases, and this session's own
"That's all for now, Jack. That's all for now, Jack.") repeat back-to-
back, but a long, legitimate utterance can innocently reuse a short
phrase once, far apart ("the United States" at the Preamble's start and
its end). Fixed by only counting a repeat if it starts within
`n + MAX_REPEAT_GAP_WORDS` (3) words of the phrase's previous occurrence
- true loops still trigger (their repeats are adjacent), but a single
distant reuse no longer does. Added the Preamble text as a new `ACCEPT`
case and the live "That's all for now, Jack." x2 case as a new `REJECT`
case in `tests/test_stt.py`; confirmed via the same stash round-trip
that the Preamble case fails (false "repetition" reject) without the fix
and passes with it.

Net result, same recorded session re-run with both fixes: tiny.en and
base.en now agree almost everywhere and both are fully reproducible run
to run - the open "tiny vs. base" question (above, and
[CLAUDE.md](../CLAUDE.md) "Done so far" item 18) is answered by this
real, noisy-room data: tiny.en's accuracy is on par with base.en here
while running 2-2.5x faster, so tiny.en stays the default. One
remaining, much smaller-scale wrinkle: even a single fresh Model's
decode isn't bit-for-bit identical process-to-process on the same audio
(an article swapped, "The" vs. "It", in `tests/test_listener.py`'s own
fixture clip across separate runs) - almost certainly ordinary
multi-threaded (`N_THREADS=4`) floating-point reduction-order jitter,
not the across-utterance drift above, and far too small-scale to explain
the original complaint. Left alone.

**A third bug, same day, found from a second live session in a quiet
room**: with the two fixes above live, a fresh recorded session
(`coordinator.py --scratch-memory --save`, quiet house, no background
noise) still rejected two of eight utterances as "repetition" - Chip
reported he hadn't actually repeated himself (one was "Thank you, Jack.
That's all for now." - two sentences, correctly split into two separate
utterances by VAD's own end-silence gap, not a repeat at all). Checked
the saved `.wav`: `STT("tiny.en").transcribe()` on the exact bytes, no
prompt, gave the clean, correct "Thank you, Jack."; with the real
household-names `initial_prompt` (`names_prompt()`, passed to every call
for the session by `coordinator.py`), the identical audio deterministically
decoded as "Thank you Jack, thank you Jack, thank you Jack, thank" - a
genuine whisper.cpp repeat-loop hallucination, not a repeated statement.
Narrowed further: it isn't about the prompt's *wording* - a completely
unrelated prompt ("The weather today is sunny...") or even a single word
("Hello.") reproduced the same loop on the same audio just as reliably;
only an empty/`None` prompt avoided it. So *any* non-empty
`initial_prompt` can push whisper.cpp into a repeat-loop on some short
utterances, even though the same prompt measurably raises confidence on
most ordinary speech (confirmed on the other 6 of 8 utterances in this
session: every one scored higher with the prompt than without it). Since
dropping the prompt outright would lose that spelling/confidence benefit
for the common case, `STT.transcribe()` now retries once without the
prompt specifically when (and only when) the first attempt rejects as
"repetition" - a second fresh Model, same ~0.08-0.1s cost, only paid on
an already-rejected utterance. Confirmed recovering the real repro
(`tests/data/thank_you_jack_ch1.wav`, Chip's own saved "Thank you,
Jack." - committed as a fixture, same precedent as
`quick_brown_fox_ch1.wav`): `check_prompt_repetition_retried()` in
`tests/test_stt.py`, confirmed via `git stash` to fail (surfaces the
reject) without the fix and pass with it.

**Confirmed live, 2026-10-12, same day**: a second recorded session
(`stt_samples/session2`, quiet house, a real eight-turn conversation
including Chip saying "Thank you Jack. That's all for now." as one
utterance - exactly the phrase that triggered the prompt repeat-loop
above) came back 8 for 8 accepted, zero rejections, with the
household-names prompt active throughout. One minor, expected-tier
substitution noted ("how's the perch today?" heard as "how's the parrot
today?") - well within the error rate the project has always expected
from tiny.en, not a new issue. All three fixes from this day considered
closed.

**A fourth bug, same day, from a live test of the raised reply-length
target (4.4, below)**: a run with no one else around still hallucinated
two utterances Chip never spoke ("Can you tell her to say?" and "No? No?
No? No? No?") - he confirmed it was ambient noise, not digital silence
(someone else nearby talking/walking by, per his own account a couple of
exchanges later: "Oh, that was just somebody else talking, walking
by."). This is the known, already-documented gap (gibberish/other-room
speech that comes out as a plausible, confident sentence - no rule
catches that, and no-speaker-ID is itself an already-made design
decision, not revisited here). But the second hallucination, "No? No?
No? No? No?", exposed a real, separate gap in `is_repetition_loop()`:
its two rules (a 2-word phrase 3 times, or a 3-word phrase twice) can
only ever fire when the text has at least `min_words * times` words - 6
for either rule - so a 5-word single-word-repeated utterance like this
one couldn't trigger *either* rule, no matter how blatant the repeat.
Added a third rule: a single word repeated 4+ times, but kept to zero
gap (truly back-to-back, no words between) rather than the 2/3-word
rules' looser few-word tolerance - common words ("the", "a") legitimately
recur every few words in ordinary long sentences, and a looser gap on
a 1-word rule would false-positive on those (confirmed against a test
sentence using "the" four times). Added both the repro and the
ordinary-sentence check to `tests/test_stt.py`; confirmed via `git
stash` that the repro fails without the fix.

**Servo motion noise, not code, behind the "degraded" recognition,
2026-10-14**: Chip reported recognition had gotten worse - only a loud,
distinct utterance came through right. No STT/capture/listener code had
changed since the 2026-10-12 confirmation runs. Recorded sessions
(`stt_samples/session6`-`session11`, a fixed script) showed why:

- The household-names `initial_prompt` was first suspected (it
  deterministically turned "What is" into "Liz" and "perch" into
  "parrot" - both words straight from the prompt), but across all 45
  then-saved utterances it helped about as often as it hurt on
  tiny.en, and clearly helped base.en (without it, base.en rejected
  5 correct transcripts on low confidence). Kept.
- The real factor was the head servos moving. Chip ran the same script
  four ways (session7 tiny/servos on, session8 tiny/off, session9
  base/on, session10 base/off). Noise floor: about -34 dBFS with
  `--port` vs. -45 to -51 without; speech-to-noise margin 18 dB vs.
  27-31 dB. Offline, same audio for both models: servos on, tiny.en 8/17
  wrong and base.en 7/17; servos off, tiny.en 4/14 and base.en 1/14. The
  2026-10-12 sessions 1-3 (floor about -50 dBFS) appear to have run
  without `--port`, which is why they looked fine.
- It's movement, not power: the servo supply is on continuously and the
  sketch attaches all four servos at startup, so in sessions 8/10 the
  servos were powered and holding - and quiet. On Watch's ambient
  `am-attentive-sway` runs nonstop, including while someone is talking.
- Trial (session11, base.en): shrank the sway to +-3 pitch/+-1 roll with
  a ~1s hold at each end. Floor improved only ~3 dB (-37 dBFS) and
  recognition about the same (2-3/7 wrong). At 100ms resolution, the gaps
  between words sit at -20 to -30 dBFS while the head moves - close to
  speech level - and dip to about -40 only during the holds. Movement of
  any size is loud; only stopping helps. Chip kept the smaller paused
  sway anyway, for looks, pending later fine-tuning.

Next, agreed with Chip: hold the head still while the mic is open in On
Watch. First, an Off Watch wake/sleep-phrase test with and without
servos, since Off Watch's `id-idle-breathing` swings about 41deg of
pitch, and the 2026-10-12 wake calibration likely ran without `--port`
too. The tiny.en-vs-base.en default (item 34's call was made on quiet,
servo-off audio) is also still open: base.en won clearly on servo-off
audio, at about 0.5-1s more STT time per turn.

**Off Watch noise measured directly, same day**: an Off Watch wake test
with and without `--port` (sessions 12/13) matched the On Watch finding
- with servos moving, a normal voice often didn't trigger the spotter
at all (nothing printed, i.e. under the 0.1 debug floor, so no threshold
change can recover it); without, anything above a whisper did. Since
`--save` never records Off Watch audio, wrote
`tests/measure_servo_noise.py` (Capture + Motion on a fixed schedule of
modes, quiet room, nobody talking). Median mic level, 100ms slices:
still -47.8 dBFS; On Watch +-3deg sway -32.4; Off Watch 41deg breathing
-23.3, within a few dB of normal speech (about -15 to -20). That first
ad-hoc run also caught an excursion (`motion.py` starts its excursion
timer at 0, so the first Off Watch cycle plays one right away) with
bursts to -3/-9 dBFS - Chip saw the head seem to hit its mechanical stop,
though all software limits sit inside the mechanical ends; not yet
explained. The tool now disables excursions by default.

Trialled the same shrink on Off Watch breathing (+13/-28 to +-3, ~1s
holds): Off Watch median dropped ~8 dB to -31.7, the same as the On Watch
sway, and the ~10s noisy tail seen after the big swing stopped was gone.
But the 1s holds mostly sat at -34 to -40, rarely reaching the still
floor - the servos keep buzzing for a second or more after each move.
Chip could feel the easing stepping at this size. A second run with
Chip's hand resting on the head lowered moving noise by 3-4 dB but also
raised the still phases by 4-9 dB (hand contact/breathing near the mics),
so it's inconclusive beyond "some, not most, comes from the head
itself"; damped movement still sat at -35/-36.

Decided: On Watch holds the head still for as long as the mic is open
(starting at mic-open, not speech onset, given the settle time). Off
Watch, where Jack must move and listen at once, is open; Chip's
candidate fix is moving the mic array back outside the bird, isolating
it mechanically altogether.

**On Watch hold, first live run (session14, base.en, `--port`), same
day**: the head stops while the mic is open and resumes when Jack
speaks, as intended. Noise floor -45.7 dBFS (session9 moving -33.7,
session10 servos off -50.6), so the hold recovers most but not all of
the gap. Recognition 2-3/8 wrong ("How's" heard as "I was" twice,
"crew" as "courtroom" once, "That's" as "Thanks") - better than servos
moving, short of servos off. Two causes visible in the clips: Chip
spoke 3-6 dB softer than in sessions 9/10 (deliberately normal level),
and clips that opened right after a reply (utt02/05/06) start at -31 to
-36 dBFS against -44 after a fresh wake - the hold blocks new moves but
an in-flight 1.5s sway runs to completion, and the servos buzz for
about a second after it.

Chip also asked what happens if nobody speaks: as built, the head stays
frozen until speech or the 2-minute On Watch timeout. Two fixes were
proposed and **deliberately held in reserve, not built**: cap the hold
at ~8-10s of silence then re-hold at speech onset, and abort the
in-flight move when the hold starts. Chip's reasoning: a stop is a
bandaid that needs another bandaid to stay lifelike. First explore the
source instead - the head servos are AGFRC B11DLS (metal-gear, digital),
chosen for torque and reliability. Plastic gears would be quieter
acoustically, but it's unknown whether they'd be quieter by mechanical
conduction into the mic array; analog servos might move more smoothly
(less noise) or jitter at rest (more). Needs research/measurement.

**Bench servo test, 2026-10-14**: a spare B11DLS plugged into the roll
channel in place of the bird's roll servo, driven with plain `r` moves
(`tests/measure_bench_servo.py`, recordings in
`stt_samples/bench_servo*`). Two placements, same script:

| Segment | Loose, 12in away on a solid surface | Taped to the electronics enclosure |
|---|---|---|
| Still | -51.9 | -35.4 (-48.8 with its power unplugged) |
| +-3 sway, 1.5s moves | -52.0 | -34.7 |
| +-10 sway, 1.5s moves | -51.8 | -32.5 |
| +-20 sway, 1.5s moves | -48.1 | -30.8 |
| +-20, 0.4s moves | -46.7 | -22.7 |

(median dBFS of 100ms slices). Airborne, the servo is almost inaudible:
the in-bird +-3 sway's ~11dB rise (session11) can't be airborne noise.
Coupled to the enclosure, the fast move rose ~24dB to near speech level
and shifted to mostly 2-8kHz energy. The noise reaches the mic through
the structure, so mechanical isolation (servo mount grommets, a soft mount
for the XVF3800, or the array outside the bird) looks like a bigger lever
than a quieter servo alone. A candidate servo is still worth the same
taped test for comparison.

Unexpected: the taped servo, merely holding, raised the floor ~13dB as a
135-170Hz hum. Chip felt no buzz by finger, but unplugging its power
removed it (-48.8). Holding is not silent once coupled, which matters
for the On Watch hold. The bird's own held servos measured far quieter
(still -47.8, session servo_noise). Possibly because an unloaded servo
dithers more, or because the enclosure (which carries the XVF3800)
couples more directly than the head does - not determined.

**High-pass filter tried and ruled out, same day**: the in-bird servo
noise recordings (`stt_samples/servo_noise*`) put most of the motion
noise in 150-300Hz, about 10dB above 300-1000Hz, so filtering it off in
software looked like a free fix. Re-transcribed sessions 7/8/9/10/14
with base.en at no filter, 200Hz, and 300Hz (`compare_stt.py
--highpass`): word errors unchanged (session9 3/8 at all three, session7
4/9, session14 3-4/8, servos-off session10 1-3/6, session8 2/8). The
same misrecognitions survive the filter. Whisper already copes with the
low-frequency part; the damage is from the smaller (8-12dB) rise inside
the speech band, which no filter can remove without removing speech.
Mechanical isolation stands as the fix. Chip's options, in his order
of preference: a separate enclosure for the Pi, XVF3800, amp, and
speaker, with only the Arduino serial line crossing to the bird's
enclosure (the array's orientation relative to the bird needs keying,
for future DoA); heavier bird base (lead shot) plus a soft mount;
soft-mounting the array alone (unlikely enough on its own, since the
enclosure panels themselves radiate). Next cheap test before any
rework: the bird on rubber/Sorbothane pads with temporary weights,
measured with `tests/measure_servo_noise.py`.

**Bird-on-mat test, same day - soft-mounting the bird works**: bird
unbolted and set on a silicone kitchen mat (about 1in of wiring slack
allows lifting it), roll servo back in place, `tests/measure_servo_noise.py`
(default phases, excursions off; recordings in `stt_samples/servo_noise_padded*`,
`servo_noise_mat_*`). Median dBFS of 100ms slices:

| Run | Still | Off Watch | On Watch |
|---|---|---|---|
| Bolted (earlier) | -47.8 | -31.7 | -32.4 |
| Mat + 2lb lead shot, mat covering the array | -48.3 | -43.5 | -42.8 |
| Mat, no weight, array uncovered | -55.6 | -53.6 | -53.7 |
| Same, repeat | -65.2 | -55.2 | -57.5 |
| Mat + weight, array uncovered | -57.9 | -58.2 | -55.1 |

The still floor is the room (it swung -48 to -65 between runs minutes
apart), so absolute moving level is the measure, not moving-minus-still.
On the mat, motion noise drops ~23-26dB (-32 to about -55), at or below
the room's own floor. The lead shot made no difference once the array
was uncovered, so a weighted base isn't needed (at least on a mat this
soft). The covered-array run was ~12dB worse: the mat lying over the
array likely bridged vibration from the bird's base onto it - nothing
touching the bird should also touch the array or the enclosure near
it. This puts a soft-mounted bird on the existing enclosure ahead of
the two-box rework, pending a recognition check (a spoken `--save`
session with the head moving, compared against session9).

**Recognition confirmed on the mat, same day (session15)**: bird on the
mat, no weight, array uncovered, `coordinator.py --no-hold` (new flag -
head keeps swaying while the mic is open) with `--port`, same script as
sessions 9/14. Per-utterance floor (p10 of 100ms slices) and speech
level (p90), medians:

| Session | Condition | Floor | Speech | Margin | base.en wrong |
|---|---|---|---|---|---|
| session9 | bolted, moving | -29.5 | -17.8 | 11.7 | 3/8 |
| session10 | servos off | -46.4 | -22.4 | 24.0 | 1/6 |
| session14 | bolted, On Watch hold | -43.8 | -24.1 | 19.7 | 3/8 |
| session15 | mat, moving | -55.5 | -23.0 | 32.5 | 1/7 |

base.en's one miss ("House the rest of the crew") is the "How's" error
that also happens servos-off. tiny.en missed 3 (incl. "That's all for
Nanojat"), so with the noise gone base.en clearly leads - relevant to
the open tiny-vs-base default. Two further captures (utt02/utt08) were
rejected as non-speech. Conclusion: soft-mounting the bird alone solves
the servo noise problem for On Watch speech; the two-box rework and
weighted base are no longer needed on this evidence, and the On Watch
hold may be retirable. Still to check before deciding that: the Off
Watch wake phrase on the mat, and a run in a noisier house.

**Wake/sleep on the mat, same day**: `coordinator.py --port` (hold on,
tiny.en), bird on the mat, with the house noisier than any earlier run
(people moving around, neighbors' construction) - partly the
noisier-house check above. All 4 wake attempts fired over Off
Watch/Asleep motion (Off Watch 0.68 and 0.98, Asleep 1.00 and 0.99,
threshold 0.65), and "Goodnight, Jack" fired once from Off Watch (sleep
1.00) - against bolted, where a normal voice often scored under 0.1.
The first wake barely cleared; delivery not noted, so one to watch.
tiny.en misheard the two softly spoken lines: "Goodnight, Jack" as "Good
night, sir" (p=0.41) and "Time for a nap, Jack" as "Time for an app
check" (p=0.33). Haiku still did the right thing with the first; the
second only reached NAP on a follow-up. Fits session15 favoring base.en.

**Sorbothane pads, 2026-10-21**: towel replaced with four loose Sorbothane
disks (durometer 30, 1.5in diameter, 0.25in thick) under the bird, no
lead shot. Chip was concerned they'd be too stiff. `tests/measure_servo_noise.py`, default
phases (`stt_samples/servo_noise_sorbothane`), 100ms slices, dBFS:

| Run | Still med | Off Watch med / p90 | On Watch med / p90 |
|---|---|---|---|
| Bolted (run1) | -47.7 | -31.7 / -23.8 | -31.8 / -24.8 |
| Mat, no weight (repeat) | -65.2 | -55.2 / -46.7 | -57.5 / -46.7 |
| Mat + weight | -57.9 | -58.2 / -48.7 | -55.1 / -47.7 |
| Sorbothane disks | -59.9 | -59.9 / -52.2 | -56.5 / -45.3 |

Passes spec 3.6's first acceptance step: moving phases about as quiet as
on the mat (-55), 25-28dB below bolted. Off Watch is the quietest yet;
On Watch's loudest moments are ~1.5-2dB above the mat runs, within the
spread between the two mat runs themselves. Not too stiff on this
evidence - no need to halve the disks or add the shot. Next: the voice
confirmation (session15 script, `--no-hold --save`) and an Off Watch
wake check.

**Voice check on the Sorbothane disks, same day (session22)**:
`coordinator.py --port --no-hold --scratch-memory --save`, the session15
script, then Off Watch wake attempts. Medians per utterance: floor
-56.4, speech -23.8, margin 32.7 dB (session15 on the mat: -55.5, -23.0,
32.5). Offline over all 12 utterances: base.en 1 wrong ("How's the
rest of the curve?" for "crew"); tiny.en 2 (the same line as
"curtain", and one "That's all for now, Jack" hallucinated into a
repeat and rejected). Wake fired 4/4 over Off Watch motion (1.00, 0.97,
1.00, 0.98; threshold 0.65), and "Goodnight, Jack" 1/1 (1.00). Passes
the second acceptance step - the disks work as well as the mat.
Side notes from the same run: several replies ran 40-60 words against
identity.md's thirty, and one held a markdown `*you've*` (TTS's
`clean_text()` strips it, so not heard).

The disks come out of the bag tacky all through (no peel-off backing),
so the bird was stuck in place for both checks above - these are the
final mount's numbers, not a loose-pad trial. Repeat measurement the
same day (`stt_samples/servo_noise_sorbothane2`), with the HVAC running
louder (Chip): still -56.3/-57.0, Off Watch -54.7 (p90 -51.6), On Watch -54.1
(p90 -50.1) - moving only ~2-3dB above the room, consistent with the
first run.

**On Watch hold off by default, 2026-10-21 (Chip)**: both soft-mount voice
sessions ran without it (session15 margin 32.5dB, session22 32.7dB, vs.
19.7dB bolted with the hold on), and the hold's frozen head was always
its weak spot. `coordinator.py`'s default flipped; `--no-hold` became
`--hold`. The code stays for about a week of normal use, then goes if
recognition holds up.

**Original 41deg Off Watch breathing on the mount, same day** (a data
point; `measure_servo_noise.py --catalog` with a scratch copy restoring
+13/-28, `stt_samples/servo_noise_sorbothane_breath41`): Off Watch
median -45.6 dBFS (p90 -39.7), against -54.7 to -59.9 for the +-3
version on the same mount and -31.7 bolted - the mount still takes ~14dB
off, but the big swing sits ~10dB above the room (still -55). On Watch
(unchanged sway) -52.5, matching the earlier runs. Chip's view: the
reduced motion looks better and the 41deg swing too exaggerated, so +-3
stays; Off Watch might grow "a bit" - somewhere between, measured the
same way.

Decided by Chip, same day: stay on tiny.en for now. Recognition is
better on base.en, but processing time is already noticeable (first
audio ~3.0-3.3s after speech ends) and base.en adds ~0.5-1s. If base.en
wins out later, pair it with a filler (e.g. a squawk) right after the
utterance ends, so the wait reads as Jack reacting rather than lag.

### 4.15 Speaker Recognition (Voice ID)

**Enrollment flow, 2026-09-23**: decided the flow — how household
members' voices actually get enrolled — separately from the engine
choice (ECAPA-TDNN, decided earlier the same session) and from the
runtime match-confidence threshold (explicitly left undecided, expected
to get the same methodology-now/numbers-later treatment as the wake/
sleep and STT thresholds when it's tackled).

Trigger: a standalone script, not an in-conversation voice flow —
consistent with the project's ship-the-simple-thing-first pattern and
with keeping scope out of the core conversation loop while it isn't
working yet (same reasoning behind deferring home-automation). Closed
set: only names with a pre-existing `### Name` heading in `memory.md`
can be enrolled, mirroring the existing rule that household facts (and
now voices) can't be minted fresh by any automated path.

Multiple utterances, not one, and the numbers are from real research on
this exact task, not guessed: Equal Error Rate drops from ~17.6% at a
single enrollment utterance to ~8% at five or more, using the mean
(centroid) of the individual embeddings as the stored profile; ~20
seconds of total speech is reasonable practical guidance. ~5 short,
varied utterances, averaged, not a single-shot recording.

Storage decided to live outside `memory.md` entirely: embeddings are
opaque float vectors, which would break `memory.md`'s plain-markdown,
human-readable, hand-editable contract if folded in. A separate small
data store, keyed by the same household names, written only by the
enrollment script and read only by orchestration code — Haiku never
handles embeddings or raw audio directly, same posture as `memory.md`'s
own file I/O already being orchestration-owned. Re-enrollment needs no
separate design: re-running the script for a name just overwrites their
stored embedding.


**Engine changed, 2026-10-21: TitaNet-small via sherpa-onnx, not
SpeechBrain ECAPA.** SpeechBrain needs PyTorch (not installed, roughly 1GB
on the Pi, slow to import). `sherpa-onnx` (a 4MB aarch64 wheel on the
ONNX runtime Jack already uses) ships a set of pretrained speaker
models, but no ECAPA. Chip first picked its CAM++ (reported to match or
beat ECAPA at lower compute). Measured before building on it, though:
Chip's saved session clips (6 enrolled, 146 scored), 15 of Jack's own
TTS clips and 18 movie-line clips from `wavFiles/`, plus sherpa-onnx's
own sample speakers:

| Model | Chip, median | Jack's TTS, max | Movie clips, max | ms per s of audio |
|---|---|---|---|---|
| CAM++ (WeSpeaker) | 0.72 | 0.79 | 0.79 | 31 |
| CAM++ (3D-Speaker) | 0.87 | 0.67 | 0.81 | 31 |
| ResNet34 (WeSpeaker) | 0.93 | 0.67 | 0.88 | 86 |
| ERes2Net (3D-Speaker) | 0.63 | -0.05 | 0.15 | 93 |
| TitaNet-small (NeMo) | 0.64 | 0.02 | 0.21 | 28 |

Both CAM++ exports, and ResNet34, scored other voices as high as Chip.
(Checked it wasn't input scaling: feeding int16-scale samples made every
pair score ~0.93.) TitaNet-small and ERes2Net separate clearly;
TitaNet is three times faster. Chip chose TitaNet-small. Caveats: the
"Chip" set is every saved utterance, so it likely includes some of Kath,
a background-talk session and noise; and the other voices are clean
recordings, not people in the room - the real test is Chip vs. Kath
through Jack's mic.

**Enrollment built, same day**: `enroll_speaker.py Name` (closed to
memory.md's household names) prints eight varied sentences, beeps, and
records each through Capture + Listener with the servos not driven;
clips under 1.5s are asked again; then any clip scoring under 0.35
against the average of the others is redone (up to two rounds), so a
wrong speaker or a noise burst can't get into the voiceprint. The
voiceprint (`voiceprints/<Name>.npz`, the mean embedding, tagged with
the model's filename) and the clips themselves (`voiceprints/<Name>/`,
so a model change is a re-run, not a re-recording) are git-ignored
biometric data. `speaker_id.py`'s `identify()` returns a name only if
the best score reaches `MATCH_THRESHOLD` and beats the runner-up by
`MATCH_MARGIN` (provisional 0.45 / 0.10, to be calibrated on real
audio), and never for utterances under 1s.

**Chip and Kath enrolled, threshold lowered to 0.40, same day**: both
enrollments were consistent (Chip 0.75-0.84, Kath 0.70-0.83, leave-one-
out), and the two voiceprints scored 0.34 against each other. Cross-
scoring every clip:

| | vs Chip | vs Kath |
|---|---|---|
| Chip's enrollment clips | 0.81-0.88 | 0.23-0.33 |
| Kath's enrollment clips | 0.21-0.36 | 0.77-0.88 |
| 161 old session clips (mostly Chip), median | 0.52 | 0.19 |

Chip's old session clips score well below his enrollment clips - read
sentences vs. conversation, recorded on a different day, and the older
sessions recorded bolted down with the servos loud (session4 median
0.36, session12 0.38; sessions 15-22 0.49-0.63). At 0.45, 52 of the 161
would have been "unsure"; at 0.40, 26, with one named Kath; at 0.35, 17,
with two named Kath. Every clip scoring nearer Kath than Chip was murky
(Whisper rejected the highest two, in session4, as low confidence) -
noise or someone else talking, not a clear line from either. Chose 0.40:
just above Kath's highest score against Chip's print (0.36), halving the
misses on Chip; 0.35 gains only on the murky clips. Margin left at 0.10.
Still provisional: Kath has no conversational clips yet, and
conversation scores lower than reading. `tests/speaker_lines.py` built
to record labeled conversational lines (with the head swaying, as in a
real On Watch) and tabulate right/wrong/unsure for a grid of thresholds
and margins.

**Calibration lines, same day - 0.40 / 0.10 confirmed**: Chip and Kath
each spoke 11 ordinary lines to Jack with `--port` (head swaying); the
"other" voices were a TV-show clip on YouTube played near the bird -
two adult men. Chip judged the first and last clips too musical to
count; they were relabeled `music_01/02` (scored separately, also never
named).

| Lines | vs Chip's print | vs Kath's print |
|---|---|---|
| Chip, 11 | 0.58 (0.40-0.67) | 0.25 (0.14-0.34) |
| Kath, 11 | 0.16 (0.08-0.22) | 0.74 (0.68-0.83) |
| other (2 men, TV), 13 | 0.11 (0.06-0.30) | 0.16 (0.07-0.22) |

No threshold from 0.35 to 0.50 named anyone wrongly; at 0.30 one TV
line (0.30) became "Chip". At 0.40 / 0.10: Chip 10 right, 1 unsure
(Chip_07: 0.40 vs Kath 0.34 - also inside the margin, so lowering the
threshold wouldn't name it); Kath 11/11; strangers all unsure. 0.45
would miss 2 of Chip's, 0.50 four. Kept 0.40 (strict side of the safe
0.35-0.40 window) and margin 0.10 (no setting changed the result).
Asymmetry worth knowing: Chip's voice leans toward Kath's print (up to
0.34) more than hers toward his (0.22), and his conversation scores
well below his enrollment reading (0.58 vs 0.85) while hers barely
drops (0.74 vs 0.84) - if Chip misses become a nuisance in use,
re-enrolling him with conversational lines is the first thing to try.
Caveats: small samples; the strangers were two men through a TV
speaker, not people in the room, and no unknown female voice was
tested.

**Wired into coordinator.py, same day**: speaker-ID runs on its own
worker thread alongside Whisper; the result goes to Haiku as a note
ahead of the transcript, and to the console stats (`voice Kath 0.74`,
or `voice - (below threshold: Chip 0.40 Kath 0.34)`). The `identity.md`
wording was checked against live Haiku 4.5 on scratch memory, 3 runs
per case:

| Case | First wording (bare unrecognized lines) | Final (`[voice: unknown]`) |
|---|---|---|
| Kath's note: "remember I'm allergic to shellfish" | 3/3 "Mistress", filed under Kath | same |
| Chip's note: an order | 3/3 "Aye, aye, Captain!" | same |
| Unrecognized: "remember I can't stand cilantro" | 3/3 promised to remember, saved nothing | 3/3 asked who's speaking first |
| Chip's note, then unrecognized: "remember I'm training for a marathon" | 3/3 called them Captain and **filed it under Chip** | 0/3 filed; 1 asked, 2 a soft "I'll keep that in mind" |
| Unrecognized, then "It's Liz" | - | 3/3 filed under Liz |

The middle wording (bare lines, plus "don't carry a name over from
earlier") still filed under Chip 3/3 - the earlier note outweighed the
instruction. Marking every line fixed it without a code guard. Never
mentioned the note aloud in any run. Not voice-ID: Kath's "remember I
love gardening on Sundays" was tagged `[joke]` rather than
`[household:Kath]` in 2 of 3 runs - a separate tag-choice issue.

**First live conversation, same day** (Chip and Kath, `--port`,
scratch memory, 11 lines): Chip judged recognition worked well. Chip's
6 lines scored 0.45-0.67 (two close to the threshold, at 0.45 and
0.47), Kath's 4 lines 0.62-0.77; the honorific switched between Captain
and Mistress on the very next reply each time the speaker changed. The
closing "That's all for now, Jack" (heard as "...Namo Jack", 2.4s) came
back unknown (Chip 0.36) - Jack signed off without an honorific and
ended the session normally. First audio 2.1-3.5s, the same as before
speaker-ID. Whisper misheard "raisin bread toast" twice ("raisin red
toast", "Basin Red posted"); Jack asked what was meant rather than
answering literally, per identity.md. No memories were proposed, so
filing wasn't exercised live.
### Issue 17

Idle-audio-on-Pi tradeoff: ambient sound depends on the Pi being up,
unlike the removed MY1690-on-Arduino design — noted, not mitigated.

**Resolved 2026-09-14**: subsumed by Issue 7's Arduino-thin decision — a
Pi outage already means total stillness and silence, not just no idle
audio, and that's accepted behavior. No separate fix needed for audio
specifically.

### Issue 18

Conversational-privacy/oversharing risk (a fact told by one household
member surfacing in front of another) was listed as noted with no
technical mitigation.

**Closed 2026-09-14**: this was never actually an open design question —
the brief already made the call (accepted risk, no mitigation, revisit
only if it becomes a real annoyance in practice). Listing it as an Open
Issue mischaracterized a decision as undecided. Not reopened by the
`home` memory category or persona work added since, per Chip's call —
flagged and considered, but left as the brief decided it.

### Issue 19

The scope of "anything Haiku can do" beyond home automation was
explicitly undefined in the goals document — including whether Haiku can
be proactive within a session, and what (if anything) carries over
between sessions outside of `memory.md`.

**Resolved 2026-09-14**: the open-ended framing is dropped. Secondary
capabilities beyond home automation are deliberately scoped, not
"anything"; email/calendar/finance access deferred until much later.
"Whether Haiku can be proactive within a session" became a brainstormed
candidate in Possible Future Enhancements, not an open design question.
"What carries over between sessions outside memory.md" has a plain
answer, not a gap: nothing — each API call is stateless; `orchestrate.py`
re-sends `identity.md`/`memory.md` fresh every turn, and that's the only
persistence there is.

### Issue 20

Speculative scenarios (Alexa flirtation, community-lecture demo) were
recorded but unscoped, including the lecture scenario's own follow-on
questions about credential/network provisioning and long-form vs.
interactive delivery.

**Closed 2026-09-14**: discussed and moved to Possible Future Enhancements
item 3, with concrete implementation risks noted inline for both
scenarios rather than left as bare "undiscussed" flags.

### Issue 21

Firmware for servo-only control needed to be written for the new Arduino
Uno (old MY1690/electret-mic hardware already removed); it could be
developed and uploaded, but couldn't be validated against real actuation
until the board was wired to the head/beak servos.

**Noted 2026-09-14**: Chip wrote this sketch himself (he knows the
physical wiring) rather than handing it to a future session. Plan: ship
it first against the stock ServoEasing library as installed, known-good;
trimming that library down to just the easing algorithm(s) actually used
is a separate, later optimization (see Possible Future Enhancements).

**Written and reviewed 2026-09-15**: `arduino/ServoControl/ServoControl.ino`
exists, parsing the `b`/`p`/`r`/`y`/`t`/`s` command structure against the
stock ServoEasing library per the plan above. Code review caught, and
Chip fixed, two correctness bugs: the `b`/`p`/`r`/`y` range clamp compared
the post-offset sum against the max instead of the raw incoming integer
against the defined range, so `uint8_t` wraparound could silently produce
an angle below the intended minimum (e.g. `b200` landed at 24, outside
the 80-125 beak range); and duration (`t`) had no upper bound at all, now
capped at 9999ms — 2x the slowest gesture in `gesture-library.md` — so a
garbled/huge value can't reach the easing library unbounded.

**Closed 2026-09-20**: board wired to all four servos; erratic behavior
traced to an undersized 500mA power supply (replaced with 2000mA, which
required removing a power-enable line the old supply had and the new one
doesn't support at 5V), then resting/offset/range constants tuned
empirically. `ServoControl.ino` now drives all four servos correctly from
real commands.

### Issue 23

Split from Issue 4: no memory category existed for appointment/calendar
facts, though Use Case 2.7 assumed Jack tracks them — no allowlist tag,
no schema, not scoped.

**Closed 2026-09-14, Chip's call**: moved to Possible Future Enhancements
item 2 — whether it ends up as a new memory tag or a tool call, either is
more scope than is worth taking on now. Keeping the current feature set
focused improves the odds of actually finishing it.

### Issue 24

Reclassified out of former Issue 9's scope: gesture interruptibility/
preemption vs. queuing, and layering/blending, are undesigned. Since the
Arduino has no queue and acts on each command immediately on arrival
(Issue 7), these are purely questions for the Pi-side Gesture Engine to
answer — e.g. whether a new gesture request cuts off one in progress or
waits, and whether two gestures can run on different axes at once — not
anything the serial link or firmware need to know about.

**Noted 2026-09-20**: still undesigned, but the Gesture Engine's data
structures now pad each Move's wait time past its embedded `t<TTTT>`
duration as a safety margin, specifically because whether the ServoEasing
library ignores a new command sent before the previous easing finishes,
or interrupts it instead, is unverified — either behavior is a real
candidate answer to this issue once it's actually tested, not just an
edge case to design around blindly.

**Narrowed 2026-09-20**: resolved for Asleep specifically — its behavior
loop is a plain sequence where nothing ever plays concurrently with
anything else, so layering/blending doesn't arise there at all. Still
fully open for On Watch, and for whatever Off Watch's own behavior loop
ends up being.

### Issue 25

Added 2026-09-20: small-amplitude, slow gestures (e.g. `id-idle-breathing`'s
5° pitch swing over 2000ms) visibly moved in discrete steps on the real
bird rather than gliding smoothly, even though Issue 22's timing-budget
analysis and this issue's own investigation both confirmed the
Arduino-side easing code itself wasn't the problem.

Diagnosed against real hardware using
`arduino/EasingDiagnostic/EasingDiagnostic.ino` (a one-off diagnostic
sketch, not part of the real firmware) — it polls a ServoEasing servo's
own internal current position in microseconds (finer than
`getCurrentAngle()`'s whole degrees) every loop iteration and logs a
timestamp every time that value changes, giving an objective trace
instead of relying on counting visible steps by eye. Two moves compared,
same code path as `ServoControl.ino`'s `s` handler, same ~2000ms
duration:
- 5° move (matching `id-idle-breathing`): ~53 updates, ~20-40ms apart,
  each only ~1 microsecond. Visibly steps on the bird.
- 30° move: ~99 updates, similar cadence, each ~3 microseconds. Looks
  smooth.

Conclusion: the update mechanism itself was firing on schedule and
advancing monotonically in both cases — not a timer/interrupt bug. The
servo's own physical resolution just can't reliably resolve ~1
microsecond pulse-width changes, so a move that's both small in amplitude
*and* slow (many small ticks, none individually big enough to move the
shaft) looks stepped no matter how correctly the easing math runs.
Calibration from this test: roughly 10.4 microseconds of pulse width per
commanded degree on this pitch servo, and the visible-smoothness
threshold sits somewhere between 1 and 3 microseconds per ~20ms tick (not
pinned down more precisely than that yet). A real content/design
tradeoff, not a code fix: increase amplitude (less subtle), shorten
duration for the same amplitude (faster ticks, but undercuts "slow gentle
breathing"), or accept the stepped look for very subtle idle motion.

**Resolved for `id-idle-breathing` specifically, 2026-09-20**, through
live tuning against `exercise_hardware.py` on the real bird. Shortening
duration alone didn't work: halving `t` from 2000ms to 300ms (same 5°
amplitude) was "smoother but still not smooth" and read as panting
(~100 breaths/min) — confirming that a move's *total* achievable
positions (≈ swing distance ÷ servo resolution) is what governs
smoothness, and duration alone can't increase that. Amplitude was the
real lever: doubling it to 10° at a calmer 800ms looked "much smoother,"
but at Chip's preferred slower ~19-breath/min pace (1600ms) the same 10°
dropped back below the resolvable threshold — steady-state breathing
swings between the *two extremes* each move (e.g. target 48 to target 7),
not out from rest and back, so doubling duration at fixed amplitude
halves microseconds-per-tick just like it did in the first test. Landed
on an asymmetric swing (up +13°, down -28°, ~41° total) at 1600ms, since
pitch only has +15° of headroom above resting versus -35° below it — a
large enough symmetric swing wasn't available. Confirmed smooth on the
real bird. Roll (a secondary "micro-roll" flourish) was dropped from the
gesture entirely rather than scaled up the same way, since a roll swing
large enough to fix its own smoothness would stop reading as "micro."

### Issue 26

**Found 2026-09-25**, during the first playback test after the speaker
was wired. First play: `DeadMenTellNoTales.wav`, duplicated mono→2ch,
at the board's fixed 16kHz/S16_LE/2ch format straight to
`hw:CARD=Array,DEV=0`, with ALSA `PCM Playback Volume` at its
default-ish 37/60 (−23dB) — Chip heard nothing. A 4s 440Hz tone
(ffmpeg's default sine, peaking at −21dBFS) with volume raised to max
(60/60) was clearly audible. Replaying the clip at max volume: loud
enough, but mostly static.

Ruled out a file problem before blaming hardware: every `wavFiles/`
header is a plain 44-byte PCM header (format tag 1, 16kHz, 16-bit,
consistent byte rate/block align, only `fmt `/`data` chunks); the
sample data is real audio (zero-crossing rate ~0.12, vs. ~0.5 if it
were byte-swapped noise); the mono→2ch conversion was correct; and the
clips play fine on Chip's desktop. The difference was level: the tone
peaked at −21dBFS, the clips peak near 0dBFS. Replaying the clip
attenuated 20dB (still at volume 60/60) was intelligible but very quiet.
A listening ladder of the same clip at −14/−10/−6/−3dBFS put the last
clean step at −10dBFS — −6dBFS already crackled. So clipping starts
somewhere between −10 and −6dBFS at max hardware volume.

Not yet known whether the onboard amp or the speaker is what clips;
the spec already flagged the onboard amp as "reportedly mediocre."
Following the usual pattern here (decide the mechanism before the
number), no gain cap was picked. The ladder is now
`tests/test_speaker_level_ladder.py`, so the test can be re-run after
any fix.

**Narrowed 2026-09-25 (headphone test)**: Chip plugged headphones into
the XVF3800's 3.5mm jack and re-ran the ladder (volume 60/60): all four
steps (−14/−10/−6/−3dBFS) clean and plenty loud. So the USB audio
path, the XVF3800's DSP output, and its DAC are all clean near full
scale; the clipping happens only in the speaker path. Chip and Claude
both lean toward the onboard amp rather than the speaker (a 5W speaker
on a nominally 5W amp shouldn't be the weak link). Next step, Chip's
call: swap in another small speaker, or failing that, feed his existing
external amp (the one that ran plenty loud in the MY1690 → amp →
speaker build) from the XVF3800's 3.5mm jack. The bird's speaker stayed
silent while the headphones were plugged in — plugging into the jack
mutes the onboard speaker output, so it's one or the other, not both.

**Resolved 2026-10-06**: Chip wired his existing external amp (from the
old MY1690 build) between the XVF3800's 3.5mm jack and the speaker, fed
from the jack's left channel. The amp has no volume knob — gain is set
by two strap pins tied high/low, four settings total. Ran the level
ladder at each: clean at the three lower settings, clipping only at the
highest. Picked the lowest gain setting per the original plan (least
hiss, most headroom, with the other three available later if more
loudness is ever needed) — loudness at that setting was already
adequate. Extended the ladder's top step from −3dBFS to 0dBFS to check
the full digital range at that gain setting: clean throughout. Updated
`playback.py`'s `OUTPUT_GAIN_DB` from the interim −10dB cap to `0.0` —
the external amp, not a digital cap, now does the job the cap was
standing in for. Amp-vs-speaker as the original clipping culprit was
never conclusively isolated (no speaker swap test was run), but that's
now moot: the fix works regardless of which one it was.

**Later (date not recorded, noted 2026-11-10)**: Kath found Jack too quiet,
so Chip moved the amp up one setting, to 12 dB. This change was reported at
the time but never written down here.

**Amp silent, 2026-11-10**: no sound from the speaker during the boot-service
trial, after occasional Off Watch beak movement with no audio. Last confirmed
speech about 12:00, then a shutdown at 12:13 and power-up at 18:45. The Pi and
XVF3800 are good (headphones work). About 600mV of a half-scale 400Hz tone at
the amp input, 5V at the board edge, speaker 4.1 ohm, left SD 3.6V (enabled).
Chip's read: the TPA2012 died; cause unknown.

**Replacement amp dead too, 2026-11-16**: Chip bought two more Adafruit
TPA2012 boards and fitted one on a proto board in a newly printed enclosure
bottom. This time it had its own buck regulator from the 12V supply (set to
4.5V; the amp pins read 4.8V), with 100uF + 0.22uF across its power pins, and
a 3-wire header (12V, GND, signal) to the rest of the system. From the start
the audio was intermittent. Traced with a continuous tone
(`tests/tone_trace.py`, new):

- The Pi/USB side was clean throughout: no underruns or device loss over a
  7.5-minute run.
- At the amp input, 400mV AC at -10dBFS (125mV at -20dBFS). The XVF3800 and
  its cable were good.
- VDD 4.8V. G0 low, G1 high: 18 dB, not the 12 dB the first amp ended at.
  Right SD and the right/left- inputs grounded on purpose.
- Left SD was floating at 3.4V: this board has no pull-up, and touching the
  pin clicked the speaker. A floating SD likely caused the intermittent
  audio.
- Left outputs: 9mV AC across, about 1.5mV DC to ground, the same as the
  disabled right channel. Unloaded, about the same. A working TPA2012 holds
  both outputs near VDD/2 (about 2.4V) whether or not a speaker is connected,
  so the chip was not running.
- SD soldered to VDD (now 4.8V). On plugging the header back in, the tone
  played for about 0.5s, then silence; re-plugging gave nothing. Outputs
  unchanged at about 0V, with or without the speaker.
- Speaker leads open to ground and to the speaker frame (all mounts are
  plastic).

Conclusion: the chip is dead. Two identical failures across two different
supplies point to a common cause, not two bad chips. **Suspected cause (not
proven):** the amp header was plugged and unplugged live several times this
session, with the Pi up and the XVF3800 still driving the signal line. It
died right after one such re-plug. If GND makes contact after 12V/signal, or
breaks before them, the amp's ground floats for a moment and its input pin
takes a large spike against the still-live signal. The first amp ran from the
Arduino's 5V, which can't be removed without the Pi (the Arduino falls back
to USB power), so its header was probably plugged live too. Second, less
likely suspect: buck output overshoot on a live 12V plug-in (TPA2012 absolute
maximum 6V).

For the third board (Chip's spare):
- Bench-test it alone first: 5V, SD tied high, outputs near VDD/2 with no
  load.
- Tie SD to VDD on the board.
- Mate the header only with the buck's 12V unplugged (Chip's new rule).
- Fit a series resistor (470 ohm-1k) on the signal input to limit fault
  current into the input pin.
- Clamp VDD with a 5.6V zener, to be ordered. A 5V TVS such as an SMAJ5.0A,
  suggested first, is the wrong part: it doesn't break down until 6.4V and
  clamps near 9V, above the chip's 6V limit.
- Gain back to 12 dB.

**Third amp dead too, 2026-11-18**: the spare TPA2012, fitted with every
protection from the list above:
- Buck trimmed to 4.8V before the amp was connected.
- 100uF + 0.1uF + 5.6V zener across the amp's VDD/GND.
- 560 ohm in series with the XVF3800 signal.
- 1.2k pull-up from left SD to VDD (left SD read 4.7V).
- G0 high, G1 low: 12 dB.

No live plugging this time: the header was mated with everything unpowered,
then both wall warts (Pi; 12V servo/amp supply) were plugged into an
extension cord and the cord plugged into the wall. Boot was normal. The
Arduino did its beak boot motion at power-up and again about a minute later
when Jack opened the port (expected - the first open after boot resets it,
spec 4.13). Jack played the startup squawk. About a minute later, in Off
Watch, he started a saying, and the audio stopped about halfway through it.
The beak kept moving, so Playback was still running.

`tests/tone_trace.py` then gave no sound. Measured at the breakout's own
pins, not at the header:

| Pin | Reading |
|---|---|
| VDD | 4.8V DC |
| GND | 0V |
| SDL | 4.7V DC (enabled) |
| SDR | 0V (right channel off, on purpose) |
| L+ | 122mV AC (the tone arrives; matches 2026-11-16's 125mV at -20dBFS) |
| L-, R+, R- | 0V |
| G0 / G1 | 4.8V / 0V |
| LOut1, LOut2 | 4mV DC each to GND; about 10mV between them |

The chip was not warm to the touch. A running TPA2012 holds both outputs near
VDD/2 (about 2.4V).

The TPA2012's short-circuit protection latches: the outputs stay off until SD
is pulled low and back high, or the power is cycled. That fits a chip that
stops mid-clip and stays silent, so it was tested: SDL shorted to GND for
about a second and released, with tone_trace running. Outputs stayed at about
0V, both with the speaker connected and with it disconnected. Not a latch:
the chip is dead, the same as the first two.

What this changes:
- **Live plugging can't explain this one**, so it's a weaker explanation for
  the first two as well. All three failures happened during normal operation,
  and at least the last two while the servos were moving. Amp 2 also cut out
  partway through playback (about 0.5s of tone) rather than on plug-in.
- **Supply spikes are less likely.** The servos and the amp each have their
  own buck regulator, so a spike would have to pass from one to the other.
  What the two do share is the 12V 1A wall wart, already rated as too small,
  so servo surges can make it sag. A sag alone shouldn't kill the amp
  (Chip's view), but it isn't ruled out. The 5.6V zener starts conducting
  only around 5.3-5.9V and is too slow for fast spikes.
- **Still open**: ground shifting between the amp and the XVF3800 while
  the servos draw current (the 560 ohm limits input current but doesn't remove
  the shift); a buck response to 12V sags or recoveries; and heavy clipping
  at 12 dB (a full-scale clip asks for about 7V peak from a 4.8V supply).
  The overload protection should survive clipping, so that is the least
  likely.
- No oscilloscope, so a direct measurement of VDD and ground during servo
  motion isn't possible. Without a scope, the useful experiment is to run the
  next amp from its own supply, separate from the servo supply, and see
  whether it survives long runs with the servos moving.

No spare amps left; Chip is ordering more. Next: a wider search for amp
boards beyond Adafruit's TPA2012, and a self-powered, cased amp with a 3.5mm
input as a stopgap.

**Stopgap, 2026-11-18**: back on the XVF3800's onboard amp until new amps
arrive. Speaker moved to the onboard JST connector, 3.5mm jack left empty
(a plug there mutes the onboard amp), `OUTPUT_GAIN_DB` back to -10dB (the
onboard amp's clean limit from the 2026-09-25 ladder). `tests/tone_trace.py`
played through it, then Jack was restarted on the new setting. A cased amp
with its own supply (e.g. Kinter MA170+, Nobsound) was considered and passed
over for now: those run 18-100W, enough to destroy the 5W speaker if the
knob is turned up.

**PAM8302 fitted, reported by Chip 2026-11-29**: the new amps arrived - one
Adafruit PAM8302 (mono 2.5W) and a 5-pack of no-name boards with the same
PCB layout. Separate-supply test first: one no-name board ran from a 5V USB
charger, driven by the XVF3800, for over a day with no faults (case open on
the workbench), apart from an audible hum. Then a new board for the
enclosure: the same no-name amp on the buck (tuned to 4.8V), with the 100uF
and 0.1uF caps and the 5.6V zener on the supply between buck and amp, and
the XVF3800 drive unchanged (560 ohm series resistor). The hum traced to the
USB cable between the Pi and the Arduino: reseating its connector cleared it
- a poor shield/ground contact there was likely giving the audio a second,
noisy ground path. Note the new board is back on the 12V supply shared with
the servos (through the buck), so the "VDD transients / ground shifts from
the servos" suspects from amp 3 are not ruled out by the bench day; the long
run inside the bird is the real test.

Level re-set the same day (`tests/test_speaker_level_ladder.py`, default
-10/-6/-3/0dBFS, ALSA volume max, PAM8302 trim pot at about 3/4, Chip
listening): -3 and 0 start to clip, -6 clean. `OUTPUT_GAIN_DB` -10 -> -6
"for now" (Chip). The pot is analog gain ahead of the same clipping point,
so turning it down and returning to 0.0 would be equivalent; left as is.

## CLAUDE.md History

### Arduino toolchain and servo wiring

**Confirmed 2026-09-13**: `arduino-cli` toolchain installed and tested
against an Arduino Uno connected to the Pi — `arduino/TestBlink` compiles
and downloads successfully. Servo and ServoEasing libraries installed and
ready for real sketch development.

**Confirmed 2026-09-14**: `arduino-cli` compile + upload verified
end-to-end against a freshly connected Arduino Uno — doubled `TestBlink`'s
blink rate, compiled, uploaded via `/dev/ttyUSB0`, and Chip visually
confirmed the LED blinks at the new rate. Also resolved 2026-09-14: the
connected Arduino Uno is a fresh/new board, not the original one — the
old MY1690 + electret-mic hardware had already been removed.

**Confirmed 2026-09-20**: Arduino wired to all four servos (head
pitch/roll/yaw + beak) and `ServoControl.ino` drives them correctly.
Erratic behavior was traced to an undersized 500mA power supply, fixed
with a 2000mA supply (which meant removing the power-enable line — the
new supply has no 5V-compatible enable). Beak switched from
`ServoEasing` to plain `Servo`; resting/offset/range constants for all
four axes tuned empirically. See Issue 21 (closed) and
`specification.md` section 4.14.

### reSpeaker XVF3800 arrival and DoA investigation

**Received 2026-09-20**: the reSpeaker XVF3800 arrived and was connected
to the Pi via USB, sitting on a table in front of the parrot (not yet
mounted to the statue). No speaker connected yet — a 2-pin JST connector
was on order, ETA ~2026-09-27. A first batch of idle/ambient `.wav` clips
was added under `wavFiles/`, including an `AlignmentTone.wav` for later
beak-sync timing calibration.

**Investigated 2026-09-20**: DoA was investigated the same day — the
XVF3800 exposes a generic USB-HID interface (`/dev/hidraw0`, already
bound by the kernel's stock hidraw driver — no separate driver needed)
plus a vendor-specific USB interface, but no `xvf_host` tool or
equivalent exists on this Pi, and the actual command protocol for reading
`AEC_AZIMUTH_VALUES` over that channel isn't something to guess at —
needs Seeed's real documentation/reference host application, not found
via `apt`/`pip`/filesystem search. Reading DoA is unblocked in the sense
that the hardware needed is on hand (just the tool/docs are missing) — it
moved from "blocked on hardware" to "blocked on finding Seeed's official
tool."

### exercise_hardware.py and the servo-stepping diagnosis

**Added 2026-09-20**: `exercise_hardware.py` — a standalone hardware test
harness (not part of the real orchestration/state machine) that drives
the servos through `gesture-catalog.yaml`'s Off Watch/Asleep ambient/
excursion behavior, switching modes on a blind random 2-5 minute timer.
Gestures/wavs/mode-transitions were otherwise untested against real
actuation beyond what section 4.13's code review covered — this was the
first real exercise of the gesture data itself. No audio, no DoA, no
wake-phrase logic — `venv/bin/python exercise_hardware.py --dry-run` runs
the same logic without a serial port, for checking behavior before
running it against the real bird. `read_doa_azimuth()` in the script is a
stub (always `None`) so wiring in a real reading later is additive, not a
rewrite.

**Diagnosed 2026-09-20**: running `exercise_hardware.py` against the real
bird surfaced visible "discrete steps" in small/slow gestures (e.g.
`id-idle-breathing`). See Issue 25 for the full diagnosis and resolution.
The real `ServoControl.ino` was restored to the board afterward.

### Speaker wired and first playback test

**Wired 2026-09-25**: the 2-pin JST connector arrived (ETA had been
~2026-09-27) and the speaker (40mm, 4Ω, 5W) was wired to the XVF3800's
speaker output. That unblocked the audio-*output* half of the
work list — beak-sync, idle playback, the TTS bake-off, the end-to-end
loop, and a first AEC smoke test all moved to "doable now." Only final
AEC validation and speaker-ID accuracy testing stayed blocked, now on
mounting the board to the statue rather than on the speaker. The same
day's first playback test worked end to end but found the clipping
problem logged as Issue 26.

**`wavFiles/` conversion, 2026-09-23** (Chip, commits `0fc0f40`/
`a7a9441`): all clips resampled from 44100Hz to 16kHz and three more
added (`BondJamesBond`, `FranklyMyDear`, `IAmIronman`), 19 total —
closing the work-list conversion item. Header check on 2026-09-25
(now `tests/test_wavfiles_format.py`) found all of them 16kHz/16-bit
PCM, but `IAmIronman.wav` is 2-channel where the rest are mono.
Fixed the same day: its right channel was effectively silent (peak 8
of 32767), so the left channel was kept as-is rather than averaging
both, which would have dropped the level 6dB.

### Physical construction complete

**Done 2026-10-06**: the electronics enclosure was remade to fit the
full current hardware set — Pi 5, Arduino, servo power supply, XVF3800,
external amp (see Issue 26), and speaker are all mounted inside it, and
the board is now in its final acoustic geometry relative to the speaker.
This closes out the last hardware dependency behind CLAUDE.md's former
"Blocked until the XVF3800 is mounted" list: final AEC validation and
speaker-ID accuracy testing (Issue 1) move to doable-now, since the
geometry that was going to change no longer will. Barring future bugs
or design changes, physical construction itself is done.

### Work-list items resolved before this log existed

- **Pi↔Arduino serial protocol design** — resolved/locked down
  2026-09-15; see Issue 9.
- **`arduino-cli` toolchain confirmation** — resolved 2026-09-14; see
  "Arduino toolchain and servo wiring" above.
- **DoA reading via `xvf_host AEC_AZIMUTH_VALUES`** — investigated
  2026-09-20; real gap found (no `xvf_host` tool on this Pi), moved from
  "blocked on the XVF3800" to "blocked on finding Seeed's tool/docs"; see
  "reSpeaker XVF3800 arrival and DoA investigation" above.

### Superseded source docs archived (2026-10-10)

Moved four planning docs to `docs/archive/` with a `-2026-10-10` suffix
(the folder already held undated 2026-09-21 snapshots of `CLAUDE.md`,
`specification.md`, and `parrot-project-brief.md`, so dating avoids
collisions), to declutter `docs/` down to the working set:
`gesture-library.md` (fully translated into `gesture-catalog.yaml`),
`Arduino-command-structure.md` (superseded by spec 4.13 and
`ServoControl.ino`; its open questions all resolved or tracked as Open
Issues), `jarvis-handoff-notes.md` (Jarvis is a separate project), and
`captain-jack-goals-objectives-user-scenarios.md` (fully absorbed into
spec sections 1-2 — spot-checked its distinctive items). Live links in
the spec, brief, catalog, and `ServoControl.ino` were repointed; older
mentions in this log were left as written.

Same day, also archived `exercise_hardware.py` (repo root) as
`docs/archive/exercise_hardware-2026-10-10.py`: `motion.py` is a faithful
port of its logic and its standalone `--mode/--dry-run` mode covers the
harness role. Nothing imported it. Present-tense references in
`motion.py`, `serial_link.py`, `tests/test_motion.py`, and `CLAUDE.md`
item 7 were updated; "ported from `exercise_hardware.py`" mentions in
the spec and tests.md stay, since they're still true. The archived copy
won't run as-is from its new location (its `CATALOG_PATH` resolves
relative to its own directory); left that way, with only a comment added
at the top and at `CATALOG_PATH` saying so.

## Design History (Specification Sections 1-4)

Design changes, rejected alternatives, and rationale embedded in
`specification.md` Sections 1-4 that don't tie to a numbered Open Issue.
Keyed by the spec section they support (2026-09-21 pass, extended
2026-09-23 to give every Section 1-4 heading a `History` tag — see the
tag on each heading in `specification.md`; sections with nothing to
report yet are tagged `History: none yet.` rather than getting an empty
header here, and gain one only once real content exists to file).

### 3.2 Seeed reSpeaker XVF3800

**Chosen over alternatives**: selected over the 2-mic ReSpeaker Lite
(XU316) and the older WM8960-based 2-Mic HAT specifically for its
newer-generation AEC and 4-mic beamforming — needed because the bird's
speaker sits inches from its own mics, which a cruder echo-cancellation
stage might not handle well enough. Roughly 2x the Lite's cost and a
larger footprint, accepted as the tradeoff for that AEC quality.

**Verified directly, 2026-09-23**: queried the connected board's ALSA
`hw_params` for both its playback and capture subdevices (`aplay
--dump-hw-params` / `arecord --dump-hw-params` against `hw:2,0`) rather
than trust Seeed's general docs alone — the currently-flashed firmware
reports a fixed, non-range format on both directions: `S16_LE`, 16000Hz,
2 channels. Seeed's docs describe two firmware options (a 16kHz
"standard" USB firmware and a 48kHz Home-Assistant-oriented one); this
board is running the 16kHz one. See
[specification.md#47-text-to-speech-tts](specification.md#47-text-to-speech-tts)
for the resulting canonical output-format decision.

### 3.3 Speaker

**Specified 2026-09-25**: earlier docs described the speaker only as a
carry-over from the previous prototype build; Chip pinned down its
actual specs — 40mm diameter, 4Ω, 5W.

**Connected 2026-09-25**: wired to the XVF3800's own 2-pin JST output,
per the AEC-reference requirement. The first playback test showed it
clips above roughly −10dBFS even at max hardware volume — see Issue 26.

### 3.4 Arduino Servo Controller

**Pre-Pi role**: in the original (pre-Pi) design, the Arduino owned all
"intelligence," peripherals, and sensor input — the MY1690 audio player
and electret mics for sound-direction triangulation lived on it (see
3.7). Those roles are removed in the current design; the Arduino shrinks
to real-time servo execution only, per the Arduino-thin decision (Issue
7). Power-supply diagnosis that preceded servo validation: see Issue 21.

### 3.7 Removed and Legacy Hardware

**MY1690 audio player**: SD-card-based stereo clip player (left channel
audio, right channel a beak-level control track) that drove the original
build's idle-sound + beak-sync trick. Superseded by Pi-side playback of
local audio files through the XVF3800, using the same RMS-envelope
extraction as live TTS (see
[specification.md#410-idle-and-ambient-audio-player](specification.md#410-idle-and-ambient-audio-player)).
Tradeoff: idle sound now depends on the Pi being up, unlike the old
design where ambient noise ran independent of Pi health — accepted as a
special case of the Arduino-thin decision (Issue 7): a Pi outage already
means total silence and stillness, not just no idle audio. See Issue 17.

**Electret microphones** (2x, ADC input): used for crude sound-direction
triangulation on the original Arduino. Superseded by the XVF3800's
onboard direction-of-arrival output, read directly by the Pi (see
[specification.md#49-direction-of-arrival-doa-reader](specification.md#49-direction-of-arrival-doa-reader)).

### 4.7 Text to Speech (TTS)

**Output format decided, 2026-09-23**: rather than pick a sample
rate/format on paper, queried the connected XVF3800's actual ALSA
`hw_params` directly (see [3.2](#32-seeed-respeaker-xvf3800)) and found a
fixed, non-negotiable playback format — `S16_LE`, 16kHz, 2 channels.
Locked that in as the canonical Pi-side output format for both TTS and
idle clips. Neither TTS bake-off candidate (Kokoro-82M: 24kHz native;
Supertonic-3: 44.1kHz native) matches it natively, so a resample-down
step is needed regardless of which wins — the format decision doesn't
favor either candidate. 16kHz ("wideband" voice quality, the modern
VoIP/voice-call standard) was judged sufficient for a voice-focused
companion device, not a hi-fi concern; reflashing to Seeed's 48kHz
Home-Assistant-oriented firmware remains a possible future option, not
pursued now.

**Mono vs. stereo storage, 2026-09-23 (Chip's question while planning the
`wavFiles/` conversion)**: the XVF3800's 2-channel requirement is a
USB-audio-interface quirk of this specific board, not real stereo
content — Jack has exactly one physical speaker (3.3), so there's
nothing for a second channel to meaningfully carry beyond a duplicate of
the first. Decided to keep stored clips and TTS engine output mono
throughout, and do the mono→stereo duplication as a single shared step
right at the ALSA write, not baked into the asset library. Reasoning:
(1) it's the only way both sources (pre-recorded clips and live TTS,
which is inherently mono at the engine) go through genuinely identical
code, matching 4.8's "one code path for both cases" design, instead of
beak-sync's RMS extraction needing to know which channel to read; (2)
mono storage is half the size for identical content, and the clip
library is expected to keep growing; (3) it decouples the stored assets
from this board's specific quirk, so a future firmware/hardware change
only touches the one small duplication step, not the whole library.

### 4.8 Beak-Sync (RMS Envelope Extraction)

**Built 2026-10-06** (build step 6): `serial_link.py` (the Serial writer
thread) and beak-sync added to `playback.py`'s audio callback.

**Beak direction found while building this**: `specification.md` section
4.13 had drifted from the real firmware (it said beak was nominal 0–45;
the firmware's actual `BEAK_RANGE` is 60) and never stated which
direction was open vs. closed. Checked `ServoControl.ino` directly
rather than trust the stale prose: `b0` = open, `b60` = fully closed, and
the servo's own startup/rest position is closed. Fixed 4.13's text
(beak and head axis ranges all needed correcting, not just beak) while
in there — see that section's history for the corrected numbers.
Mapping an RMS envelope to beak angle therefore needs an *inverse*
relationship (louder audio → lower angle, since 0 is open), not the
naive "higher amplitude, higher number" a reader might assume without
checking.

**Output-latency delay, designed from data Playback already had**: the
spec's original framing ("audio playback likely needs a small
deliberate delay... accounting for RMS processing, command
transmission, and mechanical response time") suggested a bespoke
calibration pass would be needed. Realized while implementing that
Playback already timestamps every block with its `dac_time` (the stream
clock's prediction of when that block's audio actually reaches the
speaker), originally added for `wait_played()`'s and the Coordinator's
own timing needs — the same value a beak command needs to know *when*
to go out. So the Serial writer just holds a beak command until
`now() >= dac_time`, rather than needing a separately-derived delay
constant. Only a small residual (`ALIGNMENT_FUDGE_S`, serial
transmission + servo response, expected near zero) is left to tune, and
it reuses the already-recorded `AlignmentTone.wav` rather than needing a
new calibration script: playing it through `playback.py --beak` already
opens/closes the beak in sync with the tone via the normal beak-sync
path, so watching/listening to that *is* the calibration procedure.

**Envelope mapping defaults** (floor −40dBFS, ceiling −15dBFS, attack
20ms, release 100ms): reasoned from typical speech RMS levels and what
reads as a natural mouth-flap rhythm, not measured against real
recordings — explicitly a starting point for the same "ship a
reasonable default, tune by watching the real bird" pattern already used
for gesture amplitudes (Issue 25) and the TTS voice pick. Not yet tuned
against a live listen.

**First live watch, 2026-10-06**: played `AlignmentTone.wav` through
`playback.py --beak` with Chip watching the real bird. First attempt
sent nothing at all — see "Debounce-vs-throttle bug" below, found and
fixed the same session. Once fixed, Chip counted 10 open/close cycles
total: 2 from `ServoControl.ino`'s own startup self-test (it does two
full open-close cycles, not one — confirmed directly from the firmware
source) plus the 8 tone/silence reps, matching exactly. 7 of the 8 tone
cycles looked well-synced by eye; the first (the 3rd cycle overall)
consistently started late (beak opened after the tone had already
started, closed on time) across multiple runs — repeatable, not random
jitter per Chip's observation.

Ruled out before guessing further: (1) checked `AlignmentTone.wav`
itself directly (RMS per 10ms window) — clean ~100ms of near-silence
then an immediate, click-free jump to the tone level; not a file
artifact. (2) Hypothesized a device "pre-roll" startup latency spike
(dac_time running further ahead of now() right after the stream starts,
settling to steady-state later) — checked by logging dac_time/now() for
the first 40 blocks of a real stream: the gap is already at its
steady-state ~100-125ms from block 0, no spike. (3) Hypothesized a
Python-side queueing delay specific to the first command — checked by
tracing the actual queue-to-send latency per command through the real
Playback+SerialWriter path (dry-run, no Arduino needed): identically
~97-125ms for command 0 as for every later one, including right across
the first closed→open transition. None of these explain it.

Chip's read, which the evidence doesn't contradict: the servo itself
was already moving seconds earlier (finishing its own boot self-test),
so cold-servo stiction doesn't fit either — pointing instead at
something specific to the very *first command* reaching the Arduino
over serial specifically, not a Pi-side timing question at all.
Candidate mechanism: `ServoControl.ino`'s `parseInt()` waits up to a 5ms
timeout for a terminator after a bare `b<BB>` command (nothing follows
it on the wire) - a first-parse quirk on that path isn't ruled out.

**Two experiments applied together, 2026-10-06** (`serial_link.py`):
widened `ARDUINO_BOOT_DELAY_S` from 3.5s to 5.0s (more settle time after
the DTR reset), and added `WARMUP_CMD` (`t100`, sent once right after
boot, before any real traffic) — stages a move duration without
triggering a move or touching the beak, so it's invisible if it does
nothing, but gives the Arduino's parser one full cycle to run before a
command that actually needs to look right. Deliberately not isolated
(tried both at once rather than one at a time) given the session was
wrapping up.

**Re-watched same day, after both changes**: Chip recorded a second
video and reported all 8 cycles, including the first, now look evenly
timed by eye — "visually, the problem is fixed... very similar timing to
the other 7." Not root-caused (don't know which of the two changes
mattered, or whether the suspected `parseInt()` quirk was really the
mechanism), and not yet confirmed by measurement — Chip's frame-matched
video analysis against the audio waveform is still in progress,
off-line, and will also serve as the real check on whether this holds
up under precise measurement rather than just looking right by eye.

**`ALIGNMENT_FUDGE_S` measured, 2026-10-07**: Chip brought back the
frame-by-frame (30fps) analysis of the second video. Before trusting his
eyeballed frame timestamps, verified the file's own tone-on/off timing
precisely (threshold-crossing the RMS at 2ms resolution, not the ~10ms
windows used for the earlier "is there noise before the first tone"
check): each rep turns on at +106ms and off at +608ms relative to the
clip start, not the nominal 0ms/500ms Chip had assumed for his
500ms-from-onset closing anchor — reassuringly, that anchor (+606ms)
turned out only ~2ms off the true +608ms offset, so his frame counts
were trustworthy ground truth, not an artifact of a wrong reference
point.

His data: opening, beak closed at frame 0 (sound onset), 5-10% open at
frame 1 (+33ms), ~50% at frame 2 (+67ms), 100% at frame 3 (+100ms).
Closing (measured from the +500ms-from-onset anchor, ~2ms before the
true offset): 100% open at that anchor, ~50% closed one frame later
(+33ms), fully closed by two frames later (+67ms).

Math check against the design: with `ALIGNMENT_FUDGE_S` still at 0 and
a 20ms attack time constant, a response starting exactly at the true
sound onset would already predict ~80% open by frame 1 — not the 5-10%
observed. That gap is itself the measurement: the beak doesn't start
moving when the sound does, it starts moving about one frame (~30ms)
late, on both edges (the closing edge hadn't started at all by the true
tone-off instant either). Once that delay is backed out, the opening
ramp's shape (barely started at +33ms, ~100% by +100ms) is a reasonable
match for the existing 20ms attack constant, so that wasn't changed.
Updated `ALIGNMENT_FUDGE_S` from `0.0` to `0.03` in `serial_link.py`.

Secondary, lower-confidence finding from the same data: the closing
edge looked faster than the 100ms release time constant would predict
(visually complete in ~2 frames/~65ms, where 100ms would need several
hundred ms to look fully settled). Not applied — Chip himself flagged
the closing edge as harder to read from the waveform than the opening
edge when he first reported this, and release's actual job (preventing
a stutter between syllables in continuous speech) is better tested by
listening to real conversation once beak-sync is wired into the live
loop (step 7) than by further analysis of one on/off test tone. Left as
an open question in `specification.md` section 4.8 rather than acted on.

**Release time constant confirmed against real speech, 2026-10-07**:
exactly the retest suggested above, now that step 7 is live. Chip
watched `playback.py wavFiles/BilgePumpForAnger.wav --beak` (a clean,
dry `kokoro-pi/am_santa` clip - the same voice/engine Jack actually
speaks with, no reverb like the earlier movie-line clip he tried
first and found harder to read), recording video again for a
frame-by-frame look later. Verdict: "looks about right, closing does
not seem too early" - `BEAK_RELEASE_S = 0.10` stands as-is. Closes the
open question left above; nothing to change in `playback.py`.

### Beak-sync overrode gesture beak moves (the Asleep clack)

**Found and fixed 2026-11-13.** After the 2026-11-10 soft-close fix (4.12),
Chip still heard the clack in Asleep every minute or few, sometimes double
or triple, and saw the beak moving unlike the audition. The live checkout
had the new catalog and had restarted since, so it wasn't a deploy step.
`tests/audition_asleep.py` rerun: no clacks, beak as designed. The
difference: the audition runs no Playback. Live, Playback's stream is open
all the time, and beak-sync sent an angle every 20ms block, silence
included - "closed" through silence. Any gesture's `b16` open was
overridden to closed within a block at full speed, and so was each step of
the soft close. This explains both the clack and the wrong movement, and it
also hit Off Watch's beak gestures since build step 7.

Fix (`playback.py`): send only from a clip's first block until its envelope
reaches closed, then stop. New `tests/asleep_sequence.py` runs Asleep with
the live wiring; A/B on the bird with extra chance 0.5: old beak-sync,
settle/snort/snore peaks +40 to +46 dB over the room, Chip heard the live
clack and movement; fixed, +28 to +33 dB, no clacks, beak moving as
auditioned. Regression check in `tests/test_beak_sync.py`, failing on the
old code. The 2026-11-10 measurements still stand: they were taken
without Playback, so they measured the gestures themselves.

Confirmed fixed in real use, 2026-12-08 (Chip), after running live since
2026-11-13.

### Beak flutter at midrange on the new servo

**Diagnosed 2026-12-03; fixed 2026-12-08 by a flexing bracket (see the
last entry below), not the planned spring.** Since the 2026-11-07 swap to
the K-Power WK-P0025 (plastic gears, 4.9V via a series diode, 100uF after
the diode; see 4.9's 2026-11-07 entry), the beak flutters often during
speech and in Asleep beak excursions. Chip, driving the Arduino by hand:
`b0` and `b48` hold still; a single jump from either end to `b25` (or a
similar midpoint) flutters every time, and keeps fluttering until a command
toward either end is given. So it isn't beak-sync or the command stream
(one command is enough). The lightest touch on the beak Chip could manage,
in no particular direction, stopped it at once.

Reading: the servo hunting inside its own gear play. At the ends the beak
rests against something that takes up the backlash; in midrange it hangs
nearly unloaded and the position loop never settles. Supply sag through
the diode was the other candidate, but a fingertip's load wouldn't cure
that. Fix (Chip): a very light spring on the beak so the gears are always
pushed one way. Keep it weak - a steady load costs servo current and
noise, and noise is why this servo was fitted. Fallbacks if the spring
isn't enough: a little hinge friction, a bigger cap (470-1000uF), or
trying it without the diode. After fitting, recheck the `b0`/`b48`/`b25`
jumps, a beak-sync clip (`playback.py --beak`), and that the closed
position (`BEAK_RANGE` 48) still closes fully against the spring.

2026-12-05, rubber band tried and dropped: Chip tried a rubber band on the
old spare head (not Jack's). He could get a reasonable tension on the
beak mechanism, but without reprinting the head there was no good way to
keep the band in place. Now planned: a custom torsion spring wound from
spring wire to sit on the beak hinge. It needs a reprinted beak, which is
far easier than reprinting and repainting the whole head. Chip is
reprinting the beak 2026-12-05; the wire is ordered, due in a day or two.
The rechecks above still apply once it's fitted.

2026-12-08, fixed with a flexure instead of a spring: Chip dropped the
torsion spring. Inside the head, a bracket holds the beak pivot shaft
during assembly (once assembled, the head itself holds the shaft). While
trying home-wound springs, Chip saw that a spring pressing on that
bracket made it flex. So the bracket itself became the spring: he added a
cam to it that the beak presses on as it rotates, twisting the bracket.
Plain, it was too stiff; a few notches cut into the bracket made it
flexible enough. After about 36 hours of running, the flutter appears to
be gone. No extra parts, and nothing to work loose.

Material: the running bracket is PLA, chosen because it prints reliably.
PLA is a weak choice for a flexure taking millions of cycles a year
(brittle fatigue at the notch roots, creep that slowly lets the preload
go, softening around 55-60C). Plan (Chip): leave the PLA bracket in as a
life test. An ABS bracket is printed and on hand as the spare. Print a
PETG one too the next time the printer is set up for PETG (hit or miss
on Chip's printer, and it needs a nozzle change to go back to PLA).
Claude's suggestion was PETG first for fatigue and creep, with nylon
better still; ABS is a reasonable step up from PLA. A new material
changes the stiffness (PETG and ABS are both less stiff than PLA), so
the notches may need retuning. Signs of wear: whitening at the notch
roots (fatigue), or the flutter slowly coming back (creep). Rounding the
notch roots, and printing so the bend doesn't pull layers apart, help
any material.

### Debounce-vs-throttle bug (first live test sent nothing at all)

**Found and fixed 2026-10-06**, same first live watch session, before
the "first cycle" finding above: the original design held a single
"latest" beak value and released it once `now()` reached its own
`dac_time`. Measured against the real device, `dac_time` runs a fairly
constant ~100-120ms ahead of `now()`, and blocks arrive every 20ms -
faster than that gap can close. Every new block replaced the pending
one and reset the target another ~100ms further out before the old
target could ever be reached - a debounce pattern (reset the timer on
every new event) applied to a continuous 50Hz stream, which by
construction never goes quiet long enough to fire. Confirmed nothing
was ever sent in either of the first two live attempts (zero "-> bXX"
lines in both). Replaced the single slot with a small bounded FIFO delay
line (`BEAK_QUEUE_MAXLEN=15`, well above the measured ~5-6 block
pipeline depth): the front of the queue is always the *oldest* pending
value, whose target time only gets closer as real time passes, so it
converges to a steady lag instead of a receding one. A separate
shutdown-ordering bug (`player.stop()` before `writer.stop()` let the
writer thread query a torn-down stream's `.time` and crash silently) was
found and fixed in the same pass - see `serial_link.py`'s and
`playback.py`'s own history in version control for both fixes' full
detail.

### 4.9 Direction of Arrival (DoA) Reader

**Access found, 2026-10-15.** The 2026-09-20 search (see "reSpeaker
XVF3800 arrival and DoA investigation" above) only looked on this Pi.
Seeed's GitHub repo (`respeaker/reSpeaker_XVF3800_USB_4MIC_ARRAY`)
has both an `rpi_64bit` `xvf_host` binary and a short Python script,
`python_control/respeaker_get_doa.py`, that reads `DOA_VALUE` and
`AEC_AZIMUTH_VALUES` with plain USB vendor control requests (pyusb).
Used the Python route - readable, nothing to install but pyusb. The
board's USB node is root-only, so a udev rule giving `plugdev` access was
added (Chip ran it); a plain `udevadm trigger` didn't apply it to the
already-plugged board, `--action=add` did. Firmware reads 2.0.6.
`doa.py` wraps it.

**First walk-around, 2026-10-15 - inconclusive.** Jack spoke each
position; Chip counted aloud ~10s at front, front-left, left,
front-right, right (about 4ft, angles by eye), then quiet. Good: the
reading froze while Jack spoke (his own voice doesn't steer it) and moved
for Chip's voice. Not clean: it takes ~1-2s to settle and sweeps through
the angles in between; the settled values didn't step around the circle
in order (speech-flagged, last 5s of each window: front 100 with a ±114
spread - 348 for most of the window, then 150; front-left 271; left
296, ±108; front-right 126; right 173; quiet 125). 150 turned up in three
positions and 125 in the quiet stretch, flagged as speech. Likely
causes, per Chip: other household sounds, him still moving at the start
of windows, rough angles, and the bird sitting a little off axis on the
towel. The board itself is flat, two mics parallel to the enclosure's
front edge (mimicking Seeed's own enclosure), and Jack will face that
edge once mounted. Agreed to redo it after the remount, with
`tests/doa_walkaround.py` (longer windows, scores only the settled end
of each). The head cock only needs left vs. right, so it may work even
if fine angles stay rough.

**Second walk-around, 2026-10-21 - on the permanent mount, two laps.**
Chip moved Jack to open floor; front, front-left, left, front-right,
right, behind, quiet, twice (`--laps 2`, about 4ft). The laps disagreed
on the settled `DOA_VALUE` (right 189 vs 50, behind 231 vs 90). Per-second
readings show why: `DOA_VALUE` is sticky - it holds one value for
several seconds, then jumps, and the same few values (18, 29, 90, 147,
182) recur in unrelated positions. Beam 2 of `AEC_AZIMUTH_VALUES`
(believed to be the free-running beam - not yet confirmed from Seeed's
docs) moves continuously but scatters widely (±35-100 per position).
Fitting a front angle and direction over the last 5s of every
position, both laps (speech-flagged samples):

| | `DOA_VALUE` | beam 2 |
|---|---|---|
| Jack's front, board degrees | 124 | 110 |
| Direction | angle increases toward Jack's right | same |
| Median error | 23 | 37 |
| Left / front-left read as left | 100% / 100% | 94% / 87% |
| Right / front-right read as right | 55% / 76% | 70% / 84% |

So: fine angles aren't usable as read (median error 23-37), and left
vs. right is reliable on Jack's left but only fair on his right. The
front angle (110-124) isn't the multiple of 90 the board's layout
suggested - either the board's 0 isn't on a mic axis, or the bird and
board aren't squared to each other the way assumed.

**Third walk-around, same day - bird moved to the rear of the
enclosure.** Chip found the cause: centered on the enclosure, the bird
partly blocks the array's left-rear mic. He moved it to the rear edge
(less blockage, not none); nearest wall 8ft to Jack's left, room open
15ft to his right. `tests/doa_walkaround.py` now does the fit itself
(`--analyze` re-runs it; the centered run is kept as
`stt_samples/doa_walkaround_centered.csv`, this one as `_rear.csv`).

| | centered | rear |
|---|---|---|
| `DOA_VALUE` front, board degrees | 124 | **84** |
| median error | 23 | **17** |
| left / front-left read as left | 100% / 100% | 94% / 87% |
| right / front-right read as right | 55% / 76% | **100% / 100%** |
| beam 2 front / median error | 110 / 37 | 88 / 32 |

The front now matches the board's layout (a multiple of 90, within
6), and left vs. right is right 87-100% of the time on the settled
readings. Settled side readings land close to true: left about -100,
right about +94. Beam 2 got no better (left read as left only 55%), so
`DOA_VALUE` is the one to use. Limits seen per second: `DOA_VALUE`
holds the previous direction for 2-6s before snapping to a new talker;
behind reads as left (-101) or as front - front and back can't be told
apart for a cock, which doesn't matter; and a stray +120 (board ~204)
shows up mostly in the first second of a window, right after Jack's
own instruction - possibly his own voice through the enclosure.

**How bad is losing yaw tracking? - scored the same day.** Chip's
concern: turning toward the speaker matters a lot to interaction.
Scoring every speech-flagged `DOA_VALUE` reading of the rear run against
where Chip actually stood (both clamped to the head's ~65 reach,
behind left out): 52% within 20, 60% within 30. The sides did best
(64-100%), diagonals worst (12-90%), and one whole front window read
"hard right" then "behind". Driven continuously, the head would wander
and sometimes swing the wrong way. But the settled end of each window
was good (median error 17, sides within ~10), so a turn once per
utterance, held through the reply, is achievable now. Chip chose that,
over finishing the blockage removal (needs an enclosure redesign - he
rates it easier than new mic-array software, so it stays an option) or
the raw-mic firmware route (computing direction ourselves).

**Once-per-utterance turn built, same day**: `doa.py` `DoaTracker` +
`Motion.turn_toward()` + the squawk cocking toward a speaker on the
left; `motion.py`'s never-used `read_doa_azimuth()` stub and
`nudge_yaw_toward_doa()` removed. Values (spec 4.9) are starting guesses
for Chip to judge on the bird: 50 max turn, 600ms, 20 for the cock's
side.

**First live watch, same day - turned the wrong way for Kath.** Chip
spoke from Jack's left: `doa +6`, then unsure - the head barely moved.
Kath from his right: unsure, then `-97` twice - Jack turned to his
left; Chip's closing line from the left also read `-97`. Ruled out:
the head's yaw sign (`tests/check_yaw_direction.py`: the catalog's
"turned left" really is Jack's left) and a mirrored walk-around (Chip
stood on Jack's left when told "my left"). So the calibration's sign
stands and the wrong turn is unexplained so far; `--save` now writes
each utterance's DoA readings (`uttNN_doa.csv`) to find out.
Recognition was noticeably worse that run; the room was loud (Chip),
and two other suspects were checked right after in a quiet room:
DoA polling doesn't disturb capture (12s off/on/off: no dropouts, level
within room variation), and `tests/measure_servo_noise.py` at the
bird's new rear position (new `on_watch_turned`/`still_turned` phases):
every phase's median -53.0 to -53.8 dBFS against a -53.4 still room -
the mount still isolates, and holding the head turned 50 doesn't hum.
The turn move itself is loud (about -33 dBFS for 0.6s), but it happens
during the squawk, with the mic already shut; swaying while turned had
slightly louder peaks (p90 -44.7 vs -48.3).

**Second live watch, session23 (`--save`), same day - "pretty random"
(Chip).** Protocol: Chip on Jack's left, Kath on his right, two lines
each in turn (utt01-08), then swapped (utt09-19). Each utterance's
saved readings showed two patterns. Nearly every window *starts* at
+40 - the board still on Jack's own reply (his speaker), held into the
next person's speech, even straight after Kath read -45. And the end of
the window can swing after the talker stops (utt05: -93 for Chip, then
+127, +68 at the very end - no answer). The original rule (newest 8
speech readings) scored 12 right side / 4 wrong / 3 unsure. Replayed
offline, "the value the board held longest during the speech, skipping
the first and last 0.5s" scored 17 / 2 / 0 - but two of those (utt07,
utt19) were the board still on Jack's own voice, right only by luck.
Adding "no answer if that's what the board held before they began"
gives 15 / 2 / 2, with no lucky ones; adopted. The two still wrong
(utt15/16, Chip on the right) are lines where the board never left
Kath's earlier -45 at all - no rule on this reading can fix those.
Tuned on this one session, so the next live run is the real check.
Also reported: after the last exchange the head stayed turned, even
into Off Watch. In a dry run, Off Watch's first breathing move
recentres it (yaw 70) about 2.5s after `set_mode`; not yet explained.

**Head stopped moving - hardware, same day.** Chip: in session23's
second half (he was on Jack's right) the head turned right toward him
and never moved again - through Kath's turns, the sign-off, Off Watch
and an idle clip - until Ctrl+C. That full right turn (yaw 20, servo
50 degrees) was further right than any existing gesture goes. Then
`check_yaw_direction.py --full`, twice: the first run reset the Arduino
(the beak's startup move played) and the head still didn't move at all;
the second, no reset (expected since the HUPCL fix). Servo power off,
head recentred by hand, power back on: still no movement. A fresh
firmware start with the beak working and the head dead rules out the
easing library being stuck - it's the head servos, their power or
wiring. Chip is disassembling to look. Until it's known what failed,
treat the full 50-degree turn (`MAX_TURN_DEG`) as suspect.
`check_yaw_direction.py --axes` moves each head axis alone, for the
reassembly check.
Partial disassembly: the yaw servo turns freely by hand (no holding
torque) and doesn't respond to commands - limp, so no power or signal
reaching it, or its electronics failed, rather than a jam. Further
disassembly needs the Pi powered down; repairs to follow.

2026-10-30, repaired (Chip): the old servo didn't respond to a servo
tester either. Suspected causes: a bad servo, or overload - the yaw
turntable had no bearing, so the servo shaft carried radial and axial
load, plus wire drag, at 6V. Fix: replacement B11DLS, a 31.75mm
NTA1220 thrust bearing between the servo plate and the turntable, servo
supply lowered to 5.5V, and wires rerouted with slack. (Also since the
last session: enclosure rebuilt to sit the bird further back from the
array, an unwired shutdown button added, amp gain up one step (~6dB) at
Kath's request.) `tests/exercise_yaw.py` swings yaw only, built up in
steps with Chip watching: +-20/30/40/50 deg, 30 then 100 round trips
each (1s sweep), all smooth and quiet. Center pointed 3mm right on the
head's 318mm circumference (~3.4 deg) - `YAW_OFFSET` 30 -> 33 fixed it.
The 6-8 deg left/right imbalance seen by eye was mostly that offset:
held at +-30 the ends measured 26mm right / 27mm left (target 26.5),
at +-50 45mm / 47mm (target 44) - accepted as accurate enough, no
per-side scaling. No hum held at +-50, so the servo isn't at its stop
there (the ~120 deg seen on the tester was the tester's limit). Still
open: a slight mechanical noise at the far left of +-50; with the head
tipped 10 deg left (`--roll -10`, +-40) a little louder, tipped 10 deg
right the head visibly caught and jerked free - a wire snagging.
Stopped there; Chip disassembling to reroute it. Next: repeat both
tipped runs at +-40, then the roll extremes (`--roll 20`, `--roll -30`)
at +-40 and +-50.

2026-11-07 (Chip): no specific cause of the yaw jerk found. Reprinted the
head without a couple of protrusions and corners that could snag wires.
While reprinting, replaced the beak servo: Kath found its noise competing
with Jack's voice. GOTECK 2502MG (metal gears) -> K-Power WK-P0025
(plastic gears, expected quieter), and a diode in the beak servo's power
line only drops it from 5.5V to 4.9V to quiet it further. The new servo's
size changed the linkage geometry (and the horn likely isn't at the old
base angle), so Chip retuned by hand: `BEAK_OFFSET` 65 -> 91,
`BEAK_RANGE` 60 -> 45, `BEAK_OPEN` 0. Pi side followed: `serial_link.py`'s
`BEAK_RANGE` is now 45 and is the single Pi copy (`playback.py` and
`motion.py` used to carry their own 60 - the same drift risk spec 4.13
was corrected for on 2026-10-06). Every `beak:` value in
`gesture-catalog.yaml` was scaled by 45/60 so each gesture opens the beak
the same fraction of its travel as before (e.g. Neck Stretch's cracked-open
20 -> 15, Beak Wipe's nearly-closed 45 -> 34). Not yet checked: beak-sync
and gestures watched live on the new servo, and whether the quieter servo
still keeps up with speech at 4.9V. Next: resume yaw testing with the
tipped `exercise_yaw.py --roll` runs.

Same day, watched live (`playback.py --beak`, two `am_santa` clips): in
sync, opening tracks volume, servo audibly quieter. But the beak rested
slightly open at the end although the last commands were `b45`. The
`serial_link.py` wiggle (ending on `b45` from fully open) and a fresh
`setup()` after reset both left the same small gap, so 45 was just short
of closed, not deadband from approaching the open side. `BEAK_RANGE` 45 ->
48 (Chip, firmware; Pi side matched). Catalog `beak:` values re-scaled from
the original 0-60 values by 48/60 (Neck Stretch 20 -> 16, Beak Wipe 45 ->
36, closed 60 -> 48). Uploaded; closed fully after a reset and after the
wiggle (ending on `b48` from open), Chip watching.

Same day, yaw retested on the reprinted head (`exercise_yaw.py --swing
40`, 30 round trips each, Chip watching): `--roll -10` clean (the slight
far-left noise from 2026-10-30 gone), `--roll 10` clean (the 2026-10-30
snag gone), `--roll -30` (full left tip) clean. `--roll 20` (full right
tip, roll 50) rubs: the neck rubs the body through the last quarter of the
turn to the left (a half-speed rerun, `--sweep-ms 2000`, pinned it there),
minor; and coming back upright it sticks, because the bottom of the neck
has risen above the collar and catches on it on the way down. Chip: the
original sculpture isn't symmetrical, hence left/right differ. Fix
(deferred, Chip): another head reprint with more clearance on that side.
In real use only the right-tilt gestures at full roll (`ex-head-cock`,
`em-curious-tilt`, `id-preen-motion`, `sl-settle-to-sleep`) reach it, and
only combined with a large left yaw (e.g. after turning toward a speaker).
`--swing 50 --roll -30` (widest yaw, full left tip) clean - no rubbing or
sticking. The +-50 swing at full right tip waits for the reprint.

2026-11-07, DoA walk-around baseline in the rebuilt (white PLA) enclosure
(`doa_walkaround.py --laps 2`, `stt_samples/doa_walkaround_white_enclosure.csv`).
Chip, watching the array's LED ring through the translucent PLA, found it
far more chaotic than in the board's small original case and suspects the
enclosure is reflecting sound back at the array. Fit: front = board 181
(was 84 on 2026-10-21), median error 4 (was 17). Left/right correct:
front-left 86%, left 97%, front-right 84%, right 41% (Oct: 87/94/100/100).
The right miss is one window: right_1 sat at board 88, the same value as
left, for most of the window. The raw readings latch onto a few values (88,
~230, 32, 183) and jump between them - front_1 held 32 for ~7s, then 183.
That fits strong reflections acting as image sources. Chip: the array
wasn't moved or rotated (the enclosure was only extended to the rear), so
the front shift from 84 to 181 isn't real - the enclosure change or the
latching is skewing the fit. `JACK_FRONT_DEG` stays 84. The enclosure has
2mm holes over each mic, modeled on the original case.

Same day, rerun with four layers of Kath's quilt batting taped over the
back of the board (the board's own foam ring around each mic against the
case top, gap not measured; `stt_samples/doa_walkaround_batting.csv`).
Left/right correct against its own fit (front = 194): front-left 100%,
left 100%, front-right 89%, right 100% - no mirrored window this time,
better than the baseline. Still sticky (holds one value for seconds), with
little resolution (left and front-left both read 132), and front itself is
unreliable (front_1 sat at 91-121, front_2 at 228). Important: both new
runs fit a front near 190, not the October 84, although the array didn't
move. Scored against the shipped `JACK_FRONT_DEG = 84`, speakers on Jack's
left read as right nearly every time (left 0% in both new runs), so the
turn-toward-speaker feature would currently turn the wrong way. Cause of
the ~100 deg shift unknown (the enclosure extension and the bird moved
back are the only changes). Pi at 53.8C, never throttled, with the
batting in. `JACK_FRONT_DEG` set to 190 provisionally so the turn
picks the right side.

Same day, looking for the cause. The enclosure is upside down from a
normal box: the Pi, Arduino and XVF3800 mount to the underside of the top
face, with the array's mics facing up through 2mm holes in it, as in
Seeed's original case. The bird sits on that top face on the Sorbothane
disks. The removable face is the bottom (amp and downward-facing speaker),
so taking it off doesn't expose the mics. The October readings matched the
board layout in the gray enclosure; what's new is the reprinted top face
(gray case since discarded) and the bird further back. Check: a 0.1mm
sheet of paper slides between a mic's foam ring and the top face, so the
rings don't seal and every hole may open into one shared gap over the
board - a likely cause of the skewed, sticky readings. Fix planned
(Chip, power off): take the board out and file its mounts down so the
rings are compressed against the top face, then rerun
`doa_walkaround.py --laps 2`, expecting front back near 84. Next: an A/B with soft material behind the board (towel, felt)
or the lid off, before buying acoustic foam.

2026-11-08 (Chip): filing the mounts was abandoned - slow, and likely to
end uneven. Instead the enclosure was reprinted with the rest of Seeed's
XVF3800 case built in: the board now sits in its own box inside the
electronics box, 3mm walls round the PCB and a 3mm cover over the back,
mounted closer to the (unchanged) top face so the foam mic rings compress
about 0.5mm. Quilt batting fills the space between PCB and top face
(cut out round the mounts and mic rings) and between PCB and cover. Before
this, the sides and back of the board were open to the whole electronics
box. The board's own LED ring now follows sounds better and looks much
less chaotic. Heat to watch: Seeed's case is unvented too, but the batting
lies against the board, so check it by touch after a long session; if it
runs hot, open a window in the back batting over the chip first. The board
itself has been the same in every enclosure: USB to the rear, the front
two mics parallel to the enclosure front.

Walk-around in the inner box (`doa_walkaround.py --laps 2 --lead-in 10`,
`stt_samples/doa_walkaround_inner_box.csv`). Settled means (last 5s), lap 1 / lap 2:
front 184/164, front-left 134/137, left 95/102, front-right 207/224,
right 262/257, behind 12/13. Fit: front = board 180, angle increasing
toward Jack's right, median error 4 (75th pct 12). Left/right correct:
front-left 98%, left 100%, front-right 82%, right 100%. Against the
11-07 runs: positions now land in their expected order round the circle at
roughly 45 deg steps and repeat lap to lap (the batting run read left and
front-left both as 132); the reading swings to a value and stays rather
than latching and jumping. Beam 2 still worse (median error 20), unused.

Front stayed at 180 with the rings sealed, so the 0.1mm gap wasn't the
cause of the ~100 deg shift from October's 84. With three runs since the
rebuild at 180-194 and the board never moved, `JACK_FRONT_DEG` is now 180
(was 190 provisional) and October's 84 is treated as the outlier - why it
read that way is unknown (it was taken in the gray enclosure, bird just
moved off a blocked mic).

Left over: in the front-right and right windows the raw reading sometimes
swings to ~87 (the left value) before settling. The room isn't symmetric -
a wall about 8ft off the bird's left versus about 15ft on the right -
so a reflection off the nearer left wall is the likely source. It doesn't
show in the settled values. Next: watch the once-per-utterance turn live
(`coordinator.py --port`).

**Live watch of the turn, session24 (`--save`, `--scratch-memory`), same
day.** Chip alone: front, then left, then right, then back toward front,
announcing each spot. Chip: "Jack turned to the left but then stayed there
for the rest of the test." Of 9 lines only utt02 gave a direction (-32);
the rest returned none. The saved readings show the board doing its job -
left lines settled at -81, right lines at +66 to +76, front-ish at 0 to
+2 - so the misses were the tracker's rules, not the readings:
- The "no answer if that's what the board held before they began" rule
  (adopted from session23, where Chip and Kath alternated) suppressed every
  line after the first from a spot: one person talking from one place
  leaves the board on them, so it always "held that before". utt04 (-81),
  utt06 and utt07 (+71/+76) were correct readings thrown away, and the
  head could never correct its earlier -32.
- The board starts swinging toward a talker a few hundred ms before the
  window the tracker counts as the utterance, so the talker's own onset
  counted as "before" (utt01, utt09).
- Jack's own voice, when it moves the board, reads +96 - within about
  10-20 deg of a person on his right (+77 to +86 in the walk-around), so
  excluding his voice by angle would also stop right-side turns.
- utt03 (Chip walking while talking) and utt05 (short, garbled, swinging
  +96 to -80) rightly gave none.

Fix: the stale check now asks whether Jack's own sound moved the board.
`DoaTracker.jack_done()` is called whenever the mic reopens after Jack's
sound (`coordinator.py`'s `_on_playback`/`_finish_reply`); it notes the
board's value and whether it differs (> 15 deg) from where the last
utterance ended. Only if it moved is a winner near that value refused; if
it didn't move, it's still the person. With nobody heard yet (first line
after waking) it counts as moved, as before. Hand-applied to session24:
turns on utt02 (-32), utt04 (-81), utt07 (+76), utt08 (+1), utt09 (+2);
none on utt01, 03, 05, 06 (utt06's board had gone to +66 by the time the
mic reopened, cause unknown, so it would still be refused). A rough check
only - each `uttNN_doa.csv` holds just 2s before the line - so `--save`
now also writes `doa_stream.csv`: every reading all session plus each
mic reopen and each utterance's answer, for replaying a whole session
offline next time. Tests: `tests/test_doa.py` (the session24 patterns),
`tests/test_coordinator.py` (mic reopen calls `jack_done`, confirmed
failing on the old coordinator).

**Second live watch with the fix, session25, same day.** Chip alone,
announcing each spot, moving between lines. 10 lines with a spot to judge
(utt01 was an STT reject, utt12 "just pacing around" rightly gave none):
front -5, left -90, right +77, front-right +38, left -59, left -60, front
+4 all right; front (utt06) +37 and right (utt11) +37 wrong; utt07
("...on your left now", moving while talking) gave +1, where it started.
So 7 of 10 right (session24: 1 of 9 turned at all). `doa_stream.csv` shows
two causes for the misses:
- **Lag when the person moves.** utt06: the board held the previous spot
  (+37) for the first ~3.4s of the line before swinging to front (+1), so
  the old spot won the count. SKIP_START_S (0.5s) assumes a much faster
  swing.
- **Jack's own sound reads at different angles.** Where the mic reopened
  after his squawk/reply, the board read +144/+128/+173 early in this
  session, +37 later, and +96 in session24 - not one fixed direction, so
  reflections, not the speaker's real bearing. In utt11 the board went to
  +37 (where the squawk had just left it) and stayed, with Chip on the
  right. It wasn't refused because only the last mic reopen is checked,
  and the board had gone back to +4 by the end of the reply.
Candidate tweaks, to try against the logged stream rather than one more
live run: (a) refuse a winner near *any* value Jack's sound moved the
board to since the last utterance (squawk and reply), not just the last
reopen - utt11 becomes none instead of wrong; (b) count only the second
half of the utterance - fixes utt06 (and gives utt07 the left it ended
on) without changing any line that was right.

Both adopted the same day (`COUNT_FROM = 0.5` replaces `SKIP_START_S`;
`jack_done()` keeps a list per utterance). Built `tests/doa_replay.py`,
which runs a `doa_stream.csv` through the real `DoaTracker` on a fake
clock, shows the live and current answers side by side, and scores them
against `--expect` on where the head would end up (both capped at the
50-degree turn). Its replay of the old rules matches session25's live
answers exactly. With both tweaks: utt06 front +1 (was +37), utt11 none
(was +37, now stays put rather than turning wrong), utt01 (an STT reject)
now -90; 8 right, 0 wrong, 1 none. utt07 is still +1 - the second half
of that line was still front; Chip said "on your left now" at the very
end. Caveat: tuned and scored on the same session. session25's stream is
committed as `tests/data/doa_session25_stream.csv`, and `test_doa.py`
replays it as a regression check.

Chip on the turn itself: speed (one 600ms move) and the 50-degree limit
are fine, but "a live animal turns when they hear a sound. Jack doesn't
turn until he starts to speak." The turn is computed only after the
utterance ends (Listener end-pointing), then made during the squawk's
lead-in silence.

**Early turn, offline, same day.** Prototype rule replayed on session25's
stream: partway through the line, turn once the board has moved off its
value at the start of the line and held one direction (all readings
within 15 deg) for N readings, unless that's where Jack's sound left it;
the end-of-line rule then corrects by more than 15 deg if needed. N=5
(0.5s): 8 of 8 scored lines right, none wrong, fired 0.6-2.0s into the
line (3.7s on utt06, just after Chip moved - the board's lag). Today's
turn comes 2.5-8s after the line starts. utt07 (Chip moving while
talking) turned early to his new spot (-31) and was then pulled back to
front by the end-of-line rule; utt08 turned -31 early, then on to -50.
N=8 also 8/0, slower; N=10 7/0; N=15 5/0. One session, scored on itself.

**Turn noise, same day** (`tests/record_turn_noise.py`, quiet room
-55.8 dBFS): turns peak at -24 to -33 dBFS (first second -29 to -38), gone
within ~1s; the 1200ms turn is only 2-3dB quieter than 600ms. Mixed into
session25's lines 1.2s in (`tests/turn_noise_stt.py`, tiny.en, compared
with each line's own clean transcript): 30 and 50 deg turns changed 2 of
118 words, both on lines that were already garbled ("Captain Chew" ->
"Captain Jack", "right jet" -> "right chest"), no new rejects, no voice
lost, voice scores down 0.01-0.05. The 100 deg side-to-side swing changed
9 of 118 at 600ms ("in front of you" -> "in trouble for you", "on your
right" -> "on your side") and 10 at 1200ms - a slower turn doesn't help;
how far the head travels does. One voice match lost at 600ms.

**Early turn built, same day.** `DoaTracker` arms on the Listener's new
`on_speech_start` (fired once 250ms of speech starts an utterance;
counting from 0.25s before), fires `on_early` once per line when the last
5 speech-flagged readings agree within 15 deg, differ from the board's
value when the mic reopened, and aren't where Jack's sound left it.
`jack_started()` (any playback starting) disarms it; `direction()` ends
it. `coordinator.py` turns at most `EARLY_STEP_DEG` 50 per move and skips
moves within 15 deg of the heading (`Motion.heading()`, new); the
end-of-line turn finishes it. First version armed from the mic reopening
instead: replayed, 2 of 8 early turns went wrong, both fired 1.4-3.1s
*before* Chip spoke (sound while he walked over, or the board still
settling) - hence arming on speech start. Replay now: early 8 right, 0
wrong, 1 none, 0.5-1.7s into the speech (utt06 3.4s and utt07 2.9s,
both just after Chip moved); end-of-line unchanged at 8/0/1.
`doa_stream.csv` now also logs `speech_started`, `jack_started` and
`early`; `doa_replay.py` fakes the first two for session25's older stream.

**Early turn live, session26, same day.** 15 lines (2 STT rejects).
Early turns fired on 10; where Chip's spot is clear they went the right
way and came 0.6-1.5s into the speech (utt03 left, step +50 -> 0 then
-50 at the end; utt06 right of center +51; utt08 and utt14 front; utt13
right +89 at 2.2s; utt04 already facing, no move). utt07 "in front" read
-26/-30 on the board itself. utt15 ("off to your left", said while
moving) turned early to front, then -32 at the end. Problems:
- utt01: 15.9s of something that wasn't Chip (STT: "[INAUDIBLE]"); the
  board sat at -16 for 14s, then early fired at +97 with 14s gone and
  turned the head +50 - not early at all by then.
- utt02 (Chip in front) got no turn, so the head stayed at +50: Chip had
  started speaking while Jack said "didn't catch that", which moved the
  board to +1 before the mic reopened, so +1 was taken as Jack's own sound.
- utt11, a 1.3s noise STT rejected, turned the head to -43 early (the
  next line, utt12, read -47, so it may have been Chip).
- Recognition: of six lines with a mid-line turn, one came out garbled
  (utt03 "Over still doing some direction, Kath Jack"), the turn landing
  0.9s in - consistent with the mix test's 2/118 for 50 deg, not clearly
  worse.
Jack's own sound read +128, +166, +104, -169 and +47 at different mic
reopens - still all over the place.

Chip: "This run felt more life-like. A random noise causing a turn even in
conversation is also life-like, but should recover." Two fixes, same day:
`EARLY_WINDOW_S` 4.0 - no early direction more than 4s into the speech
(utt01's came at 14s); and `jack_done()` now counts the board as moved by
Jack's sound only if it moved off both its value at `jack_started()` and
the person's last spot (utt02: Chip's own move between the squawk and the
reply had been taken for Jack's sound). Comparing with the start alone
lost utt09 (the reply moved the board back to Chip's spot), hence both.
Replay: session26 utt01 no early turn, utt02 +1 (was none), nothing else
changed; session25 unchanged. session26's stream committed as
`tests/data/doa_session26_stream.csv` and replayed by `test_doa.py`.
Recovery after a noise turn is the next line's turn. Chip then asked for
the turn-back too, same day: `coordinator.py` notes the heading when the
Listener hears speech start (`_line_heading`), and if STT rejects the line
and the head has moved more than 15 deg since, turns it back there (shown
in the console stats as "turned back to"). Covers early and end-of-line
turns alike. `tests/test_coordinator.py` `check_turn_back_on_noise`,
confirmed failing on the old code. Not yet watched live - next session
(paused for household noise).

XVF3800 heat check, same day (Chip, enclosure opened after the session
runs, batting in place front and back): the chip is warmer than ambient
but nowhere near too hot to keep a finger on - passes the "50C test". No
venting needed on this evidence.

Live watch, session27 (2026-11-09; early turn with the 4s window and the
talk-over fix, and the turn-back): Chip, "Tracked me very well". 9 lines;
the early turn fired on all 9, 0.5-1.7s into the speech, and agreed with
the end-of-line answer within 2-9 deg. utt06 (1.9s, "It's Captain Chip")
got no end-of-line answer (too few readings left in its second half once
Jack's own +167 was refused), but the early turn had already faced Chip
at -38. Replay matches live except that utt06 gets -36 in replay, a
window-edge timing difference. Chip's distraction noises (coughs, claps,
a dropped object) never turned Jack. The stream has exactly 9
speech_started events, one per spoken line, so Silero VAD never took any
noise for speech. Short noises are filtered before DoA is even asked, and
the turn-back only matters for speech-like noise (TV, talk in another
room). The turn-back did fire once, wrongly: utt01 was Chip from the left
("Good morning Jack, how's the perch today?"), turned to -51 early, but
STT rejected it as a repeat loop (the sentence transcribed twice; the
no-prompt retry evidently looped too), so the head swung back to front,
away from him. Fixed the same day: no turn-back when speaker-ID names a
household voice (utt01 matched Chip at 0.59), since that was a real
person STT failed on. A noise matches no one, so it still turns back.
`check_turn_back_on_noise` extended, confirmed failing on the old code.
The doubled-transcript reject itself is an STT issue, noted and left for
now.

Reported by Chip 2026-11-29: the second reprinted head (more neck clearance
on the right, for the roll-50 rub/catch found 2026-11-07) is painted and
installed. Head realigned by hand afterwards in `ServoControl.ino`
(b514af0, 2026-11-25): `ROLL_OFFSET` 55 -> 50, `YAW_OFFSET` 33 -> 31. Not
yet done: the `exercise_yaw.py` rechecks at `--roll 20` and `--roll -30`,
each at `--swing 40` and `--swing 50`.

Rechecks run 2026-11-29 (30 round trips each, 1000ms sweeps, Chip
watching): `--roll 20 --swing 40` clean, no rubbing, no catch on the way
back upright - the reprint fixed the 2026-11-07 fault. `--roll 20 --swing
50` didn't hang up but was clearly at the stops; Chip asked for 3 deg off
the right roll limit to keep motion smooth: `ROLL_RANGE` 50 -> 47 in
`ServoControl.ino` (uploaded), `motion.py`'s `AXIS_RANGE["r"]` and
`exercise_yaw.py`'s `ROLL_MAX` matched. Rerun at the new limit (`--roll 17
--swing 50`): clean, smooth, off the stops. `--roll -30` at `--swing 40`
and `--swing 50`: both clean, no rubbing. Right tips now have 17 deg (rest
30 of 0-47); gestures asking for more get clamped - spec 4.12's audition
checklist item 1.

### 4.10 Idle and Ambient Audio Player

**Off Watch's (and On Watch's) behavior loop**: an earlier sketch of
independent random-interval timers for wav/gesture playback had real
bugs, and a fixed "excursion, then return to a hardcoded neutral point"
model was rejected as too mechanical for something meant to read as
lifelike. The ambient/excursion model (see
[specification.md#410-idle-and-ambient-audio-player](specification.md#410-idle-and-ambient-audio-player))
was adopted instead, resolving Issue 5's remaining Off Watch scope for
the mechanism.

**Off Watch excursion tuning (2026-09-20)**: landed on a 30-90 second
random interval between completed ambient-motion steps, plus a rule
never to pick the same excursion id twice in a row. Chip's first
instinct was 10-20s; widened because the math didn't work against
today's library — with only 3 Off Watch excursion gestures and 0 wav
clips, 10-20s over a full 15-minute Off Watch session would repeat each
gesture roughly 20 times, reading as mechanical rather than lifelike.
30-90s is explicitly a starting point to tighten back down as the
library grows, not a final number — "try it and see," per Chip.

**Sample rate correction, 2026-09-23**: `specification.md` had described
the `wavFiles/` clips as 41000Hz; verified directly against
`AlignmentTone.wav`'s actual header (Python's `wave` module) and found
they're really 44100Hz, mono, 16-bit signed PCM — the spec text was
wrong, not the files. The real number matters now because of the new
canonical 16kHz output format (see
[4.7](#47-text-to-speech-tts)): these clips need a one-time batch
conversion down to 16kHz, not live resampling on every play.

**`sl-settle-to-sleep` wav idea set aside**: Chip's original "About time
they let me get some rest" idea was set aside for `sl-settle-to-sleep`
specifically — it presumes someone made Jack wait, which fits neither
`idle_timeout` (nobody did) nor really adds anything beyond what Haiku's
own live line already covers on the On-Watch path. It's a good candidate
for `sl-waking-up` instead (grumbling about *being* woken), a separate,
not-yet-tackled pairing.

**TTS-sourced clips pre-rendered, not live, 2026-10-06**: Chip is
supplementing Jack's Off Watch one-liners (~20 collected so far, still
gathering) with philosophical quotes — a large, readily available
supply, even though quoting philosophers isn't really in Jack's pirate
character. Design question raised: run the text through TTS live, every
time it plays, or render once and store as an ordinary `wavFiles/` clip?
Decided: render once, store as WAV, same as the existing recorded clips.

Reasoning, roughly in order of how much it mattered:
- Off Watch is exactly the mode where openWakeWord runs continuously
  for the wake phrase; live synthesis every 30-90 seconds would compete
  with that always-on detection for CPU, where a pre-rendered clip costs
  nothing at playback beyond reading bytes.
- Wav-Paired gestures (4.12) are scripted against a *known* clip
  duration; live synthesis time varies with text length and system
  load, which would break that pairing mechanism as designed.
- Quality control: philosophical quotes bring in exactly the vocabulary
  TTS mispronounces (archaic phrasing, foreign names, Latin phrases).
  Pre-rendering means listening to each line once during curation and
  fixing or dropping bad ones, rather than a bad pronunciation
  surfacing live in front of the household.
- Storage turned out not to be a real factor either way: at the
  canonical 16kHz/16-bit mono format, even a few hundred clips is tens
  of MB.

The one real downside — if the TTS voice/engine ever changes, every
pre-rendered clip needs regenerating — is mitigated by
`wavFiles/manifest.yaml`, a new sidecar file tracking each TTS-sourced
clip's source text, category (joke/quote), attribution (quotes only),
and the engine/voice it was last rendered with. Scoped to TTS-sourced
clips only; the pre-existing recorded/movie-line clips never went
through TTS and have no source text to track. Not populated yet — Chip
hasn't finalized the joke list or started picking quotes; the schema
and an example entry are in place, and the small batch-render script
that will read this file and call `tts.py`'s existing synthesize/
resample functions is deliberately not written yet, since there's
nothing real to render against.

**Content finalized and rendered, 2026-10-07**: Chip filled in
`wavFiles/manifest.yaml` with ~90 entries (jokes plus philosophical
quotes) and asked for a syntax review before rendering.

Found before trusting it: the file didn't actually parse — `clips: []`
was followed by top-level `- file:` items that were never nested under
it, a structural bug, not a cosmetic one (PyYAML: "expected <block end>,
but found '-'"). Also found three sets of accidentally-duplicated
filenames from copy-pasting entries without renaming them
(`InARoomAlone.wav` used for three unrelated quotes, `NothingPermanent.wav`
and `InsufficientEvidence.wav` each for two) — each would have silently
overwritten the previous render, permanently losing whichever clip
rendered first. Renamed the extras to match their own content rather
than just appending "II"/"III" to the wrong name. Several entries also
had unbalanced quote marks inside `text` (an opening `'` with no
matching close, or vice versa, mostly from editing a template by hand)
— fixed; one entry's nested quoting (a quote about quoting Greek
etymology) was simplified rather than made to nest correctly, since TTS
doesn't need the punctuation and the nesting was genuinely ambiguous.
Left Chip's actual content and attribution choices alone, including
loosely-sourced ones (a "best quotes" listicle-style attribution, one
quote attributed just to "Alex") — those are curatorial calls, not bugs.

Tone check on the two personal items Chip flagged (jokes at his own
expense as "retired and aged," and one nod to Claude via a cat/Claude
pun): both land as the genre of warm, groan-worthy pun they're going
for, nothing read as mean-spirited.

Chip then invited Claude to add content of its own — remixes of a few
of his quotes in Jack's voice, new quotes treated the same way, and
wholly original lines — attributed "Claude as Captain Jack[, misquoting/
paraphrasing X]" per his suggested convention, explicitly budgeted "up
to the remainder of this 5-hour period's tokens." Added 24 entries,
grounded in `memory/identity.md`'s Persona section (nautical speech
woven into ordinary sentences, not forced into every line; salty
stand-ins, never cursing; short). 144 entries total, no duplicates.

**Rendered the same day**: wrote `generate_idle_clips.py` — reads the
manifest, calls `tts.py`'s existing `TTS.synthesize()` per entry
(already resamples to the canonical format), writes `wavFiles/<file>`.
Deliberately one-directional (manifest → files, never the reverse) so
the manifest's hand-written comments and formatting are never at risk
from a render pass — `rendered`/`engine` get updated by hand, not by the
script, when a real re-render happens. All 144 clips rendered clean in
~5.3 minutes; `tests/test_wavfiles_format.py` (glob-based, no file list
to update) now covers all 163 `wavFiles/` clips automatically and
passes. Format verified programmatically; actual pronunciation/quality
of the new content needs Chip listening for real, not something Claude
can judge directly.

**Recategorized 2026-10-10**: Chip pointed out that Claude's original
lines had been tagged `joke` though most are reflective rather than
funny, and `quote` doesn't fit a remix either. Added a third category,
`saying` (Jack speaking in his own voice: original, or a real quote
recast as his own), defined in the manifest header alongside sharpened
`joke`/`quote` definitions. Dividing line between `quote` and `saying`
is how the clip text presents itself: `"X said, '...'"` is a quote
(including translations); a line Jack speaks as his own is a saying,
with the inspiring source kept in `attribution`. Moved 26 entries to
`saying`: all 24 of Claude's, plus Chip's `JoyShared` (Jack-voiced
Tiedge paraphrase) and `TheUnexaminedLifeSquawk` (Jack-voiced, no "said"
framing) — Chip okayed changing his own entries too, pending his later
review. Groucho Marx's two jokes stay `joke`. No re-render needed;
nothing reads `category` yet.

**Asleep lines rendered 2026-10-10**: `gesture-catalog.yaml`'s
`wavs.asleep` pool had named 8 files since 2026-09-20 with none
existing; their text was only in spec 4.10's prose. Nothing was
blocking them — they just predated the manifest/generator path. Added
them to the manifest as `saying` and rendered them. Chip's listening
verdict: the 3 `goodnight_phrase` replies are fine (same too-long
comma pauses as every clip, deliberately not tackled now); the
`idle_timeout` lines sounded addressed to an audience rather than
muttered to himself; and `SleepyMumble.wav` ("Mmph... 'nother day
done...") came out spelled letter by letter, M-M-P-H — dropped from
the manifest, to be a recorded clip instead.

Kokoro has no tone/emotion parameter, so "softer, said to self" was
approximated with the levers it has. Five variants of "Eight bells"
auditioned on the bird: (1) as rendered; (2) 0.85 speed, -6dB; (3) #2
with the text lowercased and ending in "..." instead of "." so the
pitch falls away; (4) #3 plus a 2.5kHz lowpass for a muffled sound; (5)
#3 with the voice style vector blended 75% `am_santa` / 25%
`am_michael`. Chip picked #5 by ear. Implemented as a named delivery,
`to_self`, in `generate_idle_clips.py`'s `DELIVERIES` table, selected
per entry by a new optional manifest field `delivery` — so the recipe
lives in one place and any future muttered line reuses it. The 4
remaining `idle_timeout` lines were re-rendered with it and confirmed
by Chip on the bird.

**Asleep entry wired, 2026-10-10**: `start_nap(why, context)` now tells
Motion how Asleep was entered — `goodnight_phrase` (sleep-phrase
stand-in), `idle_timeout` (Off Watch's 15-minute timeout), or `None`
(Haiku's `MODE: NAP`) — via a new `Motion.fall_asleep(context)`. The
settle itself runs on the Motion thread at the top of its next Asleep
step, not in the Coordinator, so a gesture already in flight finishes
first (same no-preemption rule as every other transition, issue 24);
a `set_mode()` before Motion gets there cancels it, so being woken
immediately doesn't play a stale settle. The wav is played through
Motion too, matching how Off Watch idle clips work — which means a
voice-only run (no `--port`/`--dry-run`) gets no settle line, same as it
gets no idle clips. Listed files that don't exist are filtered out of
the pick, rather than `play_random_wav()`'s skip-the-audio-but-still-
gesture behavior, so the missing `SleepyMumble.wav` never produces a
silent settle. Checked against the real catalog without hardware: each
context picks from its own pool, ~2.5s settle. `sl-waking-up` on wake
from Asleep (spec 4.10's loop) is still not played — a separate gap.

**First Off Watch clip delayed, 2026-11-10** (Chip, boot-service trial):
Jack played an idle clip a few seconds after his exit line. The next-excursion
time was only ever set after an excursion, so after a long On Watch it was
already past due on entry (and 0 at boot). Entering Off Watch now waits one
`excursion_interval_seconds` interval first. The noise scripts'
"no excursions" trick (an infinite next time) became `Motion.excursions`.

**Pacing doubled, 2026-11-10** (Chip, from the trial): Off Watch clips and
Asleep extras felt too frequent. `excursion_interval_seconds` 30-90s ->
60-180s, `ASLEEP_EXTRA_CHANCE` 0.25 -> 0.125 per breath (one extra every
48s on average, was 24s), and Off Watch's idle timeout to Asleep 15 -> 30
minutes.

### 4.11 Sleep-Mode State Machine

**`MODE:` meta-tag, 2026-10-07**: implementing the Off Watch/On
Watch/Asleep transitions needed a way for Jack to signal "this
conversation (or watch) is winding down" from inside a normal reply,
mirroring the problem the `MEMORY:` line already solves for proposed
facts (see [4.5](specification.md#45-memory-subsystem)). Rather than
inventing a separate mechanism, `orchestrate.py` reuses the same
pattern: a new trailing `MODE: NONE|END_SESSION|NAP` line, sitting right
before `MEMORY:` (which stays the true last line of the reply),
`split_mode_line()` splits it off the same fail-closed way
`split_memory_line()` does — a missing or malformed line (e.g. an older
reply with no `MODE:` line at all) is treated as `NONE` rather than
guessed at. `take_turn()`'s `Turn` dataclass gained a third field,
`mode`, threaded through unchanged into the Coordinator.
`memory/identity.md` gained a new "Ending the session" section (placed
before "Memory") teaching Haiku the three values and that signaling
either one should come with a natural in-character sign-off as the
spoken reply itself, not a silent tag with an unrelated line. Tested in
`tests/test_mode_tag.py` with a fake Haiku client — no real API call
needed to verify the parsing/wiring.

**Full state machine wired into `coordinator.py`, same day**: the
Coordinator now owns all three modes, not just Off Watch/On Watch.
Transitions, per [specification.md#411](specification.md#411-sleep-mode-state-machine):
Haiku's `MODE:` tag (applied once the reply finishes playing, not the
instant it's received, so the in-character sign-off is actually heard
first) drives On Watch's two exits; a keyboard stand-in for "Goodnight,
Jack" (type `sleep` then Enter, alongside the existing bare-Enter wake
stand-in) and a 15-minute no-wake idle timeout drive Off Watch's exit to
Asleep; waking from Asleep goes straight back to On Watch, never through
Off Watch, per the spec's explicit call. The run loop's per-event
dispatch was factored out into `_handle_event()`/`_handle_timeout()`
specifically so tests could drive every transition directly without
starting the real audio threads — `tests/test_coordinator.py`'s
`check_state_machine()` exercises all of them (both `MODE:` values, the
plain `NONE` case, both stand-in phrases, both timeouts, and the
Asleep-skips-Off-Watch wake path) against a fake Haiku client.

Motion ([4.12](#412-gesture-engine-and-catalog)) and the Serial writer
([4.13](specification.md#413-pi-to-arduino-serial-link)) are wired in
too, but only when asked for (`--port`/`--dry-run`) — a bare
`--scratch-memory` run or any automatic test still gets `None` for both,
so nothing here needed real hardware to test. `set_mode()` is called on
every transition method (`start_session`/`end_session`/`start_nap`) so
Motion's ambient/excursion behavior always matches the Coordinator's own
mode. Confirmed end to end in dry-run (no Arduino attached): Capture,
Listener, Playback, the dry-run Serial writer, Motion, and TTS all start
and stop cleanly together.

**Reversed tag order found live, 2026-10-11**: wiring the real
`WakeSpotter` into `coordinator.py` ([4.16](#416-runtime-integration-end-to-end-turn)
history) prompted a fresh live `--port` watch, which caught a real bug
unrelated to the wake-word work itself: two replies had `MEMORY: NONE`
spoken aloud by TTS instead of being silently stripped. Root cause:
`split_memory_line()` only ever looks at the literal last line of the
reply for `MEMORY:`, but Haiku doesn't always keep to the documented
`MODE:`-then-`MEMORY:`-last order - these two replies had `MEMORY:`
*before* `MODE:`, so the true last line was `MODE:`, not `MEMORY:`, and
the memory-line search came up empty while `split_mode_line()` (run
second, on the untouched full text) still found and correctly stripped
`MODE:` off the end - leaving `MEMORY: NONE` stranded in the spoken
text. `MODE:`'s own transition still fired correctly throughout (Haiku
reliably signaled `END_SESSION`/`NAP` in-conversation during this same
test), so this was purely a stripping bug, not a signal-detection one.
Fixed with a new `split_tags()` that tries `split_mode_line()` first -
if `MODE:` turns out to already be the true last line, `MEMORY:` (if
present) is now exposed as the new last line for `split_memory_line()`
to find correctly regardless of which order Haiku used; falls back to
the original order unchanged otherwise. `take_turn()` now calls
`split_tags()` instead of the two functions directly;
`tests/test_mode_tag.py` gained `check_reversed_tag_order()`, confirmed
to fail without the fix and pass with it.

**Timeouts left as-is, decided 2026-10-12**: asked Chip whether the
2-minute On Watch / 15-minute Off Watch numbers feel right now that
there's real usage to judge by. His call: don't tune either from "feel"
at all - a deliberate test session doesn't reproduce a real social
conversation's pacing (a 2-minute silent gap feels long sitting there
testing it, but might be unremarkable mid-conversation with other things
going on), and the actual comparable failure mode is well known and
worth avoiding: Alexa's timeout is seconds, not minutes, and it visibly
drops off household conversations that are still going. Both numbers
stand unchanged; the wake/sleep-phrase spotter's own real-audio
threshold calibration (spec 4.1's methodology) is separate from this
section and is now done for the wake phrase and checked-and-left-alone
for the sleep phrase - see [4.1](#41-wake-word-spotter)'s 2026-10-12
entries.

Shutdown, 2026-11-09 (CLAUDE.md item 11; spec 4.11 "Shutdown"). Chip's
decisions: a back-panel button held 5s shuts down from any mode with no
confirmation, with a squawk and a spoken line; by voice, On Watch only,
with a spoken "are ye sure?" and only for a household voice. Built the
same day: `button.py` (tested on a simulated bouncing pin; the button
isn't wired yet - wiring needs a power-down), the coordinator's
long-press path (checked on the bird via SIGUSR1: exit 42, about 9s),
and voice shutdown via two new `MODE:` tags, `SHUTDOWN_ASK` and
`SHUTDOWN`, with the rules enforced in code: the ask counts only when
speaker-ID names the voice asking, and the shutdown only on the line
right after it. Only the asking line's voice is checked because a bare
"yes" is too short to score.

First live try (session28): the no worked ("Power down for the night,
Captain? Are ye sure?" / "No, never mind" / carried on). Two prompt
gaps, both caught by the code guard but still awkward. Chip asked again
straight after his no, and Haiku skipped the question and said a
farewell tagged `SHUTDOWN`; the code refused it, so Jack said goodbye and
stayed on ("ye just powered me back on!"). Then, asked properly, Chip's
"Yes" scored 0.26 (`[voice: unknown]`), and Haiku refused him as a
stranger, applying the voice rule to the yes as well (the code would have
accepted it). `identity.md` now says only the request needs a household
name, and to ask every time, never `SHUTDOWN` unless the previous reply
was the question. `tests/voice_shutdown_haiku.py` gained both cases: 45/45
on live Haiku (was 18/18 before the new cases). Not yet re-tried on the
bird. Also found: with stdout to a file, Python block-buffered the
session log until exit; `coordinator.py` now line-buffers stdout (needed
for the journal too). SIGTERM's clean stop confirmed on the real bird
the same run (exit 0, rest move last).

Button wired and confirmed live, same day. Booted without the desktop
first (console, SSH up). `button.py` watching the real pin: 7 presses,
each one clean pressed/released, no bounce getting through the 50ms
debounce; one long press fired once mid-hold, the shorter presses
didn't. Then `coordinator.py --port` on the bird, held 5s from Off
Watch: squawk, farewell, head to rest (Chip watching), "Stopped
(button)", exit 42.

Voice shutdown re-tried on the bird, same day (session29, after the
`identity.md` fixes): "Shut down, please, Jack" -> "Power down for the
night, Captain? Are ye sure?" -> "[No], let's keep talking for a minute"
(STT heard "Now") -> carried on. Asked again -> asked again (the
session28 gap is fixed) -> "Yes, please." -> "Fare thee well, matey.
Anchors aweigh!" -> "Stopped (voice)", exit 42. Request voice
recognized both times (Chip 0.59/0.65). The yes took three tries: the
first two "Yes, please." came back at p=0.25 and 0.23, under STT's
low-confidence reject, and Jack said "say again" each time; the third
scored 0.59. Rejected lines don't count as the next line, so the
pending ask carried over the "say again"s, as intended. Speaker-ID
couldn't name any of the three yeses (0.26-0.35), as expected for a
short word, which is why only the request's voice is checked. Left as
is for now: rejecting a doubtful yes is the safe side (Chip prefers a
"say again" to a misread), but if short confirmations keep being
rejected, a confirmation-specific path (e.g. accept a low-p transcript
that is plainly yes/no while an ask is pending) is the lever.

**Wake beep replaced by a squawk, 2026-11-10** (Chip, from the trial): the
beep was left over from the keyboard stand-in. Chip's first thought was to
remove it since Jack talks in response, but he only speaks after hearing a
line - nothing else marks that the wake phrase was heard or when to start
talking. A spoken line was rejected: replies often open with a greeting
anyway. A quiet squawk (same -12dB as the boot squawk) took its place.

### 4.12 Gesture Engine and Catalog

**`Blink` gesture removed**: a previous draft of the gesture library
included a `Blink` gesture assuming an eyelid mechanism not present in
the documented physical build ([3.5](specification.md#35-servos-head-and-beak));
it was removed.

**First-pass-to-second-pass redesign (2026-09-20)**: the first pass
resolved every gesture's deltas into one fixed absolute command at
authoring time — e.g. "+10 yaw" became a specific number computed
against a hardcoded resting position. Chip's review caught two problems
with that: (1) a real baseline should track where Jack is actually
oriented (e.g. toward whoever's speaking, per DoA), not a constant; and
(2) many gestures don't return to neutral on their own, so sequencing
several of them without a shared reference point drifts until a servo
hits its physical travel limit. The fix was the baseline/ambient-excursion
model now in
[specification.md#412-gesture-engine-and-catalog](specification.md#412-gesture-engine-and-catalog).

Consequences of that fix, at the time:
- Composing the wire string at send time (`P = clamp(baseline.pitch +
  dp, 0, 50)`, not pre-clamped at authoring time) retired the first
  pass's `CLAMPED` annotations entirely.
- What actually fixed the "too mechanical" complaint was the drifting
  baseline (not a hardcoded return point), not the removal of return
  moves themselves — most excursions still end with an explicit
  delta-(0,0,0) Move.
- The first pass's "anchor gesture" idea (should some excursions
  permanently relocate the baseline?) was retired — the ambient/
  excursion split replaced it. Off Watch's Ambient Scanning, for
  example, became just a normal (larger) excursion, not a special case.
- "Turn Toward Speaker" no longer needed runtime parameterization, since
  continuous DoA-tracked baseline yaw already does the subtle following;
  it was re-scoped to a deliberate, fixed-delta *emphasis* turn layered
  on top, resolving one of two `NEEDS-RUNTIME-PARAM` cases at the time
  (the other, "Vowel Drift," remains open — its duration is tied to live
  TTS phoneme timing, not knowable at authoring time).

**Mapped 2026-09-20 (both passes)**: every entry in
`gesture-library.md` was translated into the second-pass structure — see
`gesture-catalog.yaml`, including its own header comments for the full
first-pass-to-second-pass changelog.

**Asleep beak clack, 2026-11-10** (Chip, first day of the boot-service
trial): a periodic clack in Asleep, loud and startling in a quiet room.
`tests/audition_asleep.py` split each Asleep gesture into beak-only and
head-only: head-only +8 to +20 dB over the quiet room, anything moving the
beak +33 to +42 dB, the close about 10 dB louder than the open. Beak
commands ignore `t`, so the catalog's "t: 600" close was really a full-speed
snap to `b48`. Candidates from snore's open (peak at the close, mic):
original -15 dBFS; stepped 16->48 over 300ms or 600ms, under -38 (not
detected); snap to `b42`, pause, then `b48`, -25 with the final step
undetected; fast to `b40` then stepped over 400ms, -23. By ear none of the
four clacked. Chip chose the last by look and sound (the two-stage one
makes two servo noises). Applied to `sl-snore` and `sl-snort`, then at Chip's
request `sl-waking-up` and `sl-settle-to-sleep`; this needed a new beak-only
Move so the steps don't restart the head's ease. The Off Watch gestures
still snap.

Live, the clack continued: beak-sync was overriding every gesture's beak
move. Found and fixed 2026-11-13, see 4.8 "Beak-sync overrode gesture beak
moves".

**On Watch gestures from the reply, designed 2026-11-13** (spec 4.12, end).
Three ways to pick a gesture were weighed: Haiku tags the reply (it knows
what the reply means, for a few output tokens); code reads the text
(keywords/sentiment: free and predictable, but rough - it would nod at "I
know not" and miss irony); and code following speech rhythm (no meaning,
just per-sentence timing). Chip chose the hybrid: Haiku for meaning, code
for rhythm, and code enforcing every limit, like home automation's
allowlist.

Where the tag goes: `MODE:`/`MEMORY:` come at the end of a reply, after
the speech has streamed, so a trailing tag is too late. A leading line
(one gesture per reply, starting with the first word) was preferred over
inline markers inside sentences. Inline markers would let a reply tilt on
a question and nod on the answer, but they need parsing inside
`SpeechStreamer`, which has already had two bugs (log 4.3). Revisit only
if one gesture per reply feels flat.

How often: Chip, "only when the reply calls for it" - not every reply. The
prompt asks for restraint; no code cooldown until the journal shows
over-use, per the usual rule of setting numbers from real data.

Unknown cues (Chip, same day): logged on their own marked line, not
silently dropped, so cues Haiku invents show where the vocabulary falls
short and suggest gestures to add.

Dependencies reviewed before building (same day). The cued gestures had
never been watched on the bird, and head cock/curious tilt reach roll 50
(fully right), where the old head rubbed when turned left. Chip's call:
audition before adding code, and install the reprinted head now rather
than waiting for the amp - the two were only grouped to do the
disassembly once. Also found: a `GESTURE:` line after a tool result
would have ended the speech under the first draft's rule ("anywhere else
ends it like `MODE:`"), silencing the result of a home-automation turn.
The rule now accepts the line at the start of any stretch of speech and
otherwise strips it without ending speech.

**Mirroring and resting sides, designed 2026-11-13** (spec 4.12). Chip's
idea, from Asleep: a snort is a half wake-up, so afterward he should
sometimes settle back on the other side, as if getting comfortable - and
should mirroring generalize? It split into two mechanisms: mirroring a
single gesture (flip roll/yaw signs at play time, as `squawk_tilt()`
already does), and a resting side (a lean the ambient motion rocks
around, a baseline shift like the DoA turn). Opt-in per gesture rather than
mirror-everything (Chip): some gestures have a direction on purpose, and
the choice needs visual review - "as much artistic as programmatic". No
resting side in On Watch, where the DoA turn already sets where he faces.
Caveats to check (they became the spec's audition checklist): the roll
range is lopsided (30 deg left of rest, 20 right), so mirroring a left
lean sends it toward the limit and the side that rubbed; gestures add to
wherever the head already is (DoA turns, a sleeping lean); and Asleep/Off
Watch changes play while the wake-word spotter listens, so growth gets
measured. Found while checking: `sl-settle-to-sleep`'s comment says
breathing continues from wherever it leaves off, but deltas resolve
against the baseline, so breathing goes back to it - the resting side
would make the comment true.

Today's beak-sync fix (4.8) set the head-only rule: anything that moves
the beak while Jack talks fights beak-sync.

**Cued gestures auditioned on the bird, 2026-12-08** (spec 4.12 "Before
building", step 2; `tests/audition_on_watch.py`, new). One gesture per
run, Chip watching: from rest and from a 50 deg DoA-style turn each way,
two plays each. Running all 11 in one go was dropped up front - too much
to keep track of by eye. Gestures with no yaw (the bobs, alert perk) ran
from center only once that proved enough. The dry run (`--list`) found a
limit the spec hadn't noted: pitch rests at 35 of 0-50, so a gesture has
only 15 deg of upward room, on top of the known 17 deg of right roll.

- Affirmation nod, agreement motion, negation shake, disagreement motion:
  fine as written. The shakes lose 5-15 deg of yaw at the far end when
  already turned 50 deg; it didn't look lopsided.
- Curious tilt: no jolt or rub at the right roll stop (17 of the written
  25), but better with a pause at the top: 30ms -> about 0.6s. The left
  tilt (full 25) "looked much better". Decided: `mirror: toward` - tip
  toward the speaker's side, since a parrot looks with the eye on that
  side; left when the speaker is centered.
- Head cock: "not really that different from 5", and the original
  library gives it no other meaning ("classic parrot tilt"). Dropped
  from the `curious` cue; catalog entry kept, unused.
- Skeptical lean: pause added before watching (Chip), then lengthened to
  about 1.0s ("could be even longer" at 0.6s). Decided: `mirror: away` -
  lean and turn away from the speaker; left when centered. To the right
  it is 3 deg short at the roll stop, which didn't show.
- Excited bob: "definitely excited" and the servos kept up at 100ms per
  move, but "almost too violent" - it shook the whole assembly. Stroke
  as played (+15/-20, top cut at the limit) shortened 25%, tried
  trimmed from the top (+6/-20) and from the bottom (+15/-11); the
  top-trimmed one won. Roll pulses cut +-10 -> +-8 with it. Still
  clearly excited, much less shaking.
- Thinking sway: slower is better, no pause at the ends. Sweeps 750 ->
  1100ms, return 300 -> 450ms; no PWM stepping at that speed (about
  36 deg/s).
- Showmanship bob: "very similar to excited bob" at 190ms per move;
  slowed to 300ms, which separated them. Size left as written (top cut
  to +15 by the pitch limit).
- Alert perk: pause at the top 0.25 -> about 0.6s, drop back 150 ->
  400ms (600 tried, too slow). The Off Watch twin `id-alert-perk` is
  unchanged.

`mirror:` takes a direction (`toward`/`away`) rather than the spec's
draft `mirror: true` plus a separately recorded side - one key says both
whether a gesture mirrors and how it picks. Motion doesn't read it yet;
that's the build. Process slip, caught and fixed the same session: one
alert-perk edit silently failed (its moves matched the Off Watch twin
too, so the edit refused to apply) while the run went ahead, so one
"revised" run was really the original. Found when the next edit failed
loudly; that change was redone, and the other edits checked as applied.

**Reply-cued gestures built, 2026-12-08** (spec 4.12 step 3, same day as
the audition). As designed, with these choices made while building:

- The cue starts on the first sentence of the stretch it opened - the
  reply's start, or the text after a tool result - by recording that
  sentence's tag when the cue is read and playing it on Playback's
  `started` event for that tag. The main thread may still be inside
  `stream_turn()` by then, so the Playback thread calls
  `Motion.play_cue()` directly (it only starts a thread).
- Whole-reply stripping (`split_gesture_lines()`, before `split_tags()`)
  removes every GESTURE line, so one Haiku puts at the very end can't
  hide `MEMORY:` (which `split_memory_line()` finds only as the last
  line). The text CLI prints `[gesture: <cue>]`.
- `GESTURE: NONE` is treated as no gesture and not journaled.
- Mirroring: a gesture's written side is its first roll; it flips when
  that differs from the wanted side (`toward`/`away` from the speaker,
  at least `SIDE_DEG` off center, else left). The speaker's angle is
  the utterance's DoA reading, or the early-turn one when that's all
  there is - the same one the squawk tilt uses.
- Found while building, fixed: the ambient sway checked for a one-shot
  only between whole gestures, and On Watch's sway sends a move every
  2.5s, so a sway move could land mid-gesture and override it. Latent
  for the squawk tilt too (never noticed live: its hold is about a
  second). `play_gesture()` now stops before any move while a one-shot
  holds the head; the test fails without it.

Not yet run: the live-Haiku check (`tests/gesture_cue_haiku.py`, written
the same day) and the regression rerun of `tests/voice_shutdown_haiku.py`.
Both copies of the API key (`~/.bashrc` and `~/jack-data/jack.env`) were
rejected with 401 "invalid x-api-key" - and they differ from each other.
Not a fault: Chip had let the key lapse on purpose, to test the offline
behavior, and is renewing it.

Live-Haiku results, same day, after the key was renewed:
`tests/gesture_cue_haiku.py --repeat 2` 26/26 well-formed (cue only ever
first, also after a tool result; only the eight words; `MODE:`/`MEMORY:`
intact) with apt picks (skeptical for "a bridge to sell you", surprised for
a snake in the garden, proud for "handsomest parrot"). But no restraint:
every line was cued, neutral ones too (8/8 - `thinking` for factual
questions, `nod` on goodbyes), against "only when the reply calls for it".
`tests/voice_shutdown_haiku.py --repeat 2` 30/30 - the new first line
didn't disturb `MODE:`.

Restraint tightened in `identity.md` (Chip, same day): roughly one reply
in four at most, and a named list of what gets none (plain questions and
facts, small talk, thanks, greetings, goodbyes, hunting for a feeling).
Rerun: neutral lines cued 8/8 -> 3/8, feeling lines 16/16 -> 14/16, all
26 still well-formed; shutdown still 30/30. The leftover: "what's a
capstan" still got `thinking` both times. The test's lines are
deliberately mostly emotional, so real conversation should cue far less;
the journal review settles whether more is needed.

**First live watch, 2026-12-08 (session30, dev tree, `--port`).** Chip:
"Some good gestures during conversation. Much more alive than previous."
5 of 15 replies cued (thinking x2, curious, proud, skeptical); plain
answers got none. Mirroring correct both times: curious tilt with Chip at
+55 (his right) tipped right, as written; skeptical lean with Chip at -47
(his left) was mirrored, leaning right, away. Cosmetic bug found and
fixed: Haiku often leaves a blank line after the GESTURE line, so the
printed reply started with a newline and the text landed on the line
after "Jack:" in the journal (speech unaffected) - `split_gesture_lines()`
now strips.

### 4.13 Pi to Arduino Serial Link

**Startup head snap traced to back-to-back resets, 2026-10-15.** Chip saw
the head pitch violently full forward, hold, return to rest, then the
beak self-test, at program start. Each step below ruled something out,
with Chip watching the bird:

| Test | Lurch? | Rules out / shows |
|---|---|---|
| Sketch variant waiting 3s before attaching servos, one reset | No | (inconclusive alone) |
| Normal sketch, one reset by opening the port | No | `setup()`'s attach/write sequence |
| Squawk + speech playback while logging Arduino output | No; no mid-run reboot | 5V brownout from the amp (it's fed from the RedBoard) |
| 15 DTR resets, 5s apart | All 15, pitch only | random pulse truncation at reset (would be ~1 in 10) |
| Test sketch stopping only pitch's pulses, line LOW then floating, 4s each | No | servo going limp on signal loss (it holds) |
| 6 DTR resets, gaps 20/20/5/20/5/20s | Only the two after 5s gaps | **trigger: a reset within a few seconds of the previous one** |

The head goes forward at the reset and stays there until `setup()` runs
~1.6s later. Mechanism not found (a scope on the pitch signal line is
the next step if it ever matters); one anomaly - the port-close reset 5s
after the last test reset didn't lurch. In practice back-to-back resets
came from a program exiting (closing the port resets too, via HUPCL
dropping DTR) and another starting within seconds.

Fix: `serial_link.py` clears HUPCL on open, so only the first open after
boot resets. Side effects handled: closing no longer returns the head to
rest, so `Motion.stop()` now does it explicitly and `SerialWriter.stop()`
flushes queued head commands; programs no longer trigger the beak
self-test on exit. Confirmed live: four runs back to back 1.5s apart -
one reset (the first open), no snaps, smooth returns to rest, and a
final open produced no boot message. Chip will watch for recurrences;
a snap at the first connect after boot alone would be tolerable.

### 4.14 Arduino Firmware

**SoftwareSerial interference, noted at MY1690 removal**: SoftwareSerial
was observed to interfere with the servo easing library in the prior
MY1690-era design, and was removed along with the MY1690 (see 3.7).
Firmware must not reintroduce SoftwareSerial alongside the easing library
without further research into that interaction.

### 4.17 Running at Boot

**Built 2026-11-09** (CLAUDE.md item 11, step 5). Choices made while
building, beyond Chip's decisions:
- `~/jack-live` clones from GitHub rather than from the dev tree, so it
  only ever runs pushed code - the push is already Chip's review step.
  Own venv (fresh `pip install -r requirements.txt`) and a copied
  `models/` (800MB, plenty of SD space), so nothing in the dev tree can
  break the live one.
- The clock wait is bounded (45s) and an unsynced clock boots Asleep:
  `systemd-time-wait-sync` would block forever offline, and with no RTC
  battery the pre-sync hour is the last shutdown's, not now.
- Audio needs no PipeWire: PortAudio opens the XVF3800 as raw ALSA
  `hw:2,0`, so a system service with no login session can use it.
- Raspberry Pi OS ships `Storage=volatile` for journald
  (`/usr/lib/systemd/journald.conf.d/40-rpi-volatile-storage.conf`); the
  drop-in overrides it. No rsyslog, so no double writes.
- Before this, a failed Haiku call left Jack silent (only a log line);
  the offline line covers no internet, an API outage and an expired key
  alike.

**Live checks, 2026-11-09.** Installed and enabled 15:54. A real reboot
at 16:01 brought Jack up by himself in Off Watch (wait script: devices
present at once, clock synced after 20s), with the journal now on the SD
card (`/var/log/journal`). Then the button: a 5s hold at 16:07:35 gave a
clean stop at 16:07:39, exit 42, and systemd powered off at 16:07:42 -
no errors. Powered back on, Jack came up again normally.
- Without an RTC battery, the boot clock starts from the last saved time
  (here 16:07:43, a second after shutdown), so log timestamps before the
  clock sync are early: the wait script said "clock synced after 30s"
  while its two log lines were 97s apart - the clock jumped about 67s
  on sync. Expected, not a bug; the clock wait is what keeps it harmless.
- Side effect seen at the desktop: a second SSH window that had a
  mouse-tracking program open (a pager, Claude Code) when the Pi powered
  off kept spewing mouse reports (`35;59;28M...`) - the connection
  dropped before the program could switch tracking off. Terminal state
  only; `printf '\e[?1000l\e[?1002l\e[?1003l\e[?1006l'`, `reset`, or a
  new tab clears it.
- After shutdown the servos hold the rest pose (Chip watched): halting
  the Pi removes no power from the Pi, Arduino or servo supply, and the
  Arduino isn't reset, so it keeps holding the last command - the head
  rest that the clean stop sends. As expected; full power-off is at the
  mains.

**Backups, 2026-11-09.** Chip had planned the on-Pi daily snapshots; the
desktop pull was Claude's addition, for the SD card dying, which local
snapshots can't cover. Choices:
- No GitHub, even a private repo: `memory.md` holds household facts
  (the brief's privacy note), so they stay in the house.
- `jack.env` left out: the API keys can be reissued, and every extra
  copy of a secret is another place for it to leak.
- The desktop logged in by password only (`authorized_keys` was empty),
  and a scheduled task can't type one. Rather than a general-purpose key,
  its key is pinned to one command (`command="tar ...",restrict`) - the
  same least-privilege reasoning as the repo's deploy key.
- `.cmd`, not PowerShell: Windows PowerShell 5's `>` re-encodes output
  as text and would corrupt the tar stream; cmd's `>` passes bytes.
  Unpacking uses Windows' built-in `tar`.
- Snapshot only on change, so 30 snapshots means the last 30 changes,
  not the last 30 days - a bad save can't age out the good copies just by
  Jack sitting idle.
- Voiceprints include their enrollment WAVs (2.4MB per snapshot): kept
  whole rather than hard-linking unchanged files - 72MB on the Pi at
  most, not worth the complexity.
- Set up the same day: Pi timer installed (first run 03:30), desktop key
  added, scheduled task registered (daily 12:00, start-when-available)
  and run once - `OK`. First hand run printed "PTY allocation request
  failed": with no remote command and a console attached, ssh asks for a
  terminal and `restrict` refuses it. Harmless (data arrived), fixed with
  `ssh -T`. The task must be registered from PowerShell, not cmd.


**API key problems, 2026-12-08.** Chip let Jack's key expire on purpose to
see how he behaves: every failure got `OFFLINE_LINE` ("try me again in a
bit"), misleading for a dead key - retrying never helps, and nobody hears
that Chip must act. Options weighed: distinct lines per failure kind, a
marked journal line, a startup check, a daily re-check, an expiry-date
warning from `jack.env`, a sulky head posture, a phone notification.
Chosen (Chip): the first four. Not the expiry warning - Anthropic already
emails before a key expires, and this is the in-persona backup; not the
phone message - an outside service carrying household information.
Built the same day (`apicheck.py`, `tests/test_apicheck.py`): the check
uses the model-list call, which costs nothing and fails with the same 401
a reply would; confirmed against the live API with the good key (ok) and
a made-up one (key). The check speaks only in Off Watch outside quiet
hours, so it never wakes anyone or cuts into a conversation - there the
failing turn itself says the line. The daily re-check is at 10:00, a
fixed time outside quiet hours when people are about, rather than every
24 hours from boot, which could always fall at night.

### 4.16 Runtime Integration (End-to-End Turn)

**Designed 2026-09-25**: the "interconnection" session planned at the
end of the 2026-09-23 audio-pipeline design session. Each module
section in the spec already listed its own interfaces, but nothing
described a whole turn or which part of the program owns the mic, the
speaker, and the serial port. Claude proposed the design; Chip made the
three real choices, all as recommended:

- **One process with threads**, over asyncio or several cooperating
  processes. asyncio was rejected because nearly every audio/ML library
  involved blocks, so they'd need wrapping in threads anyway, and
  async/await code is harder for Chip to read than threads plus queues,
  which map directly onto how the same program would be structured in
  C. Multiple processes would isolate crashes but add IPC plumbing and
  make sharing one mic stream between the wake-word spotter, VAD, and
  speaker-ID awkward. The threads model works because whisper.cpp,
  openWakeWord (onnxruntime), and the TTS engines do their heavy
  compute in native code that releases Python's interpreter lock.
- **Turn-taking, not barge-in**, for the first build. Barge-in depends
  on AEC keeping Jack's own voice out of the mic, not validated until
  the board is mounted, and adds cancel paths through TTS, Playback, and
  beak-sync. Parked as spec §6 item 5.
- **Sentence-by-sentence TTS**, over synthesizing the whole reply
  first: on a long reply the whole-reply approach would leave a
  multi-second silence before Jack starts talking.

Two consequences Claude settled without a separate decision, since they
follow from choices already made: beak-sync lives inside the Playback
thread (it's the one place every played sound passes through, which
also keeps it in step with what is actually being written to the
device), and the interim −10dB output gain cap from Issue 26 lives in
that same step. The keyboard stand-in for the wake word came out of the
same discussion: training the two custom openWakeWord models needs a
GPU (e.g. a Colab notebook), not the Pi, so it shouldn't gate the first
voice loop.

Same session, cleanup: spec 4.8 and 4.12 still named the long-retired
`BEAK <0–255>`/`HEAD` commands; updated to 4.13's `b<BB>` and
`p`/`r`/`y`/`t`/`s`.

**Build step 1, 2026-09-25 — Playback**: `playback.py`. Audio library
choice: `sounddevice` (PortAudio, needs the `libportaudio2` system
package) over `pyalsaaudio` (needs the ALSA dev headers and a compile).
`sounddevice` is the more widely used library, and its callback mode
reports each output block's DAC time (when those samples actually reach
the speaker), which beak-sync's latency compensation (step 6) and the
Listener's post-playback hold-off both need. Callback mode also means
the device is fed silence automatically whenever nothing is queued, with
no underrun handling. The XVF3800 is located by name, not ALSA card
number, since card numbers can change across boots. Verified by ear
twice: two clips back to back, clean, in order, no gap or click.

**Build step 2, 2026-09-25 — Capture and the channel choice**:
`capture.py`. The XVF3800's 2-channel capture stream carries the same
speech on both channels (correlation 0.92) but processed differently.
A 5-second recording of Chip talking at normal volume from a few feet
away: channel 0 was about 5dB hotter, hit 0dBFS with 61 samples pinned
at full scale, and its background dropped from −63 to −73dBFS after the
speech stopped (noise suppression gating down). Channel 1 peaked at
−8dBFS with no flattened peaks and kept a steady −60dBFS background.
Played back through the bird, Chip heard both at about the same volume,
with "some clipping" in each, and channel 1 "definitely cleaner."
Channel 0's clipping is ordinary AGC overshoot: the gain ramps up during
the quiet lead-in, and the first loud syllables overshoot before it
pulls back. AGC maximum gain and speed are tunable on the XVF3800, but
only through Seeed's control tool, which is still missing. Channel 1's
heard crackle isn't in its samples, so it's either analog overload or
processing artifacts before the ADC, or the playback path; not yet
resolved. Chose channel 1 for recognition: digital clipping is exactly
the distortion that hurts Whisper and the wake-word models, and a steady
background suits Silero VAD's end-pointing better than a gated one.

Also checked the same day: Capture and Playback run at the same time
as separate streams on one board, with no overflows, and their
timestamps share one clock, which the Listener's post-playback hold-off
depends on. While a clip played, channel 1 barely rose above the room
background: a first hint that AEC removes Jack's own voice, but at
low playback level in a noisy room, so not a validation.

**Build step 3, 2026-09-25 — Listener and STT**: `listener.py` +
`stt.py`. Library choices: `pywhispercpp` ships a prebuilt wheel for
this Pi (aarch64, Python 3.13), so whisper.cpp needed no compile and no
`cmake`; Silero VAD runs directly on `onnxruntime` from its ONNX model
(v5.1.2), avoiding the `silero-vad` pip package's PyTorch dependency.
English-only `.en` Whisper models, more accurate than the multilingual
ones at the same size for an English-speaking household.

*Speed*: out of the box, whisper.cpp took 2.0s (tiny.en) and 4.9s
(base.en) on a 5-second clip, about the same for any utterance length,
because it always encodes a padded 30-second window. The prebuilt wheel
is also compiled for baseline ARM only (NEON + FMA), not the Pi 5's
fp16 and dot-product instructions. Shrinking the window (`audio_ctx`)
to fit the utterance was tried first, as a single setting: 10-second
window 0.68s (tiny) / 1.65s (base), 6.4-second window 0.46s / 1.09s,
but the tighter window hurt accuracy on both. Settled on a window twice
the utterance length (minimum ~5s) as the starting point. A Pi-tuned
source build is parked as a later option if speed is still short.

*Rejection*: whisper.cpp's three native thresholds didn't reject pure
digital silence, where tiny.en produced "you". The binding doesn't
expose per-segment no-speech probability, and average token confidence
doesn't separate cleanly (0.37 for "you" vs 0.43 for base.en's correct
transcript). Realistic non-speech (room noise from a real recording,
and white noise) came back as annotations like `[BLANK_AUDIO]` or
`(water spraying)`, or empty, and is rejected once those are stripped.
Digital silence never comes off the live mic, so no blocklist yet.

*Live test*: Chip spoke the six suggested test sentences (the long
one being the Gettysburg opening); the first two ("Ahoy, Captain Jack", the weather question)
were said before listening began, since there was no way to tell when
it started. Five utterances came through, all complete, with two word
errors: "Kath's" heard as "Cat's", and tiny.en's "Four-scorer" (base.en
got "Four score"). base.en matched tiny.en everywhere else at 2.5-3.5x
the time. Typical delay from end of speech to text: 0.7s end-pointing
plus ~0.5s Whisper. The long Gettysburg line split at Chip's natural
pause, as END_SILENCE_MS says it should. To fix the start-timing
problem, `listener.py` now beeps through the bird when it starts
listening, and stays deaf until the beep has finished (plus a 0.3s
hold-off) - the turn-taking gate working end to end. Writing that
exposed a bug: `ignore_until()` only ever moved later (`max`), so
after going deaf with infinity it could never reopen; now it's a plain
assignment, and the test covers deaf-then-reopen.

*Issue 26 evidence, same day*: Chip listened to `cap_ch1.wav` on his
desktop: reasonably clean, apart from the start being muffled under
background noise. So the crackle he heard playing it through the bird
was the bird's playback path, not the recording.

**Build step 4, 2026-09-25 — Coordinator**: `coordinator.py`, plus
`orchestrate.py`'s turn logic factored into `take_turn()` (the text
CLI now calls it too, unchanged in behavior). Testing approach, Chip's
call: no live voice session yet, since without TTS Jack's replies only
appear on screen, which Chip can't read while standing at the bird.
Instead: an offline test with a fake Haiku client, one real API call on
the fixture recording, and the five utterances saved from step 3's live
test run through as one real conversation. All on a scratch copy of
`memory/` (Chip's call), so test facts can't land in the real
`memory.md`; `--scratch-memory` does the same for live runs.

Whisper spelling hint: `initial_prompt` set to "Captain Jack the parrot,
talking with Chip, Kath and Liz.", built from memory.md's `### Name`
headings. On the step 3 recording it turned "Cat's birthday" into
"Kath's birthday" and changed nothing else.

What the recorded conversation showed: the whole chain works (five
utterances in, five in-character replies, a household memory saved to
the scratch copy, the Mistress honorific used for Kath). Per-turn time:
Whisper 0.5-1.0s, Haiku 2.4-4.0s. But the replies aren't fit to speak:
79-180 words each (30-70 seconds of speech), growing through the
conversation, full of `*stage directions*` (`*squawks and bobs head*`)
and markdown emphasis (`*C*`, `*else*`) that TTS would read out.
Nothing in `identity.md` tells Jack his words are spoken. That needs
fixing before step 5; shorter replies also cut Haiku's time, which
grows with reply length.

**Spoken-reply rules, 2026-09-25**: added a "Speaking aloud" section to
`memory/identity.md` (Claude drafted, Chip approved as is): one to three
short sentences by default, plain words only, no stage directions, one
question at a time, numbers written as spoken, and a note that the
`MEMORY:` line isn't spoken, so brevity doesn't squeeze it out. Replayed
on the same five recorded utterances: replies went from 79-180 words to
9-39, asterisks disappeared, and Haiku's time per turn dropped from
2.4-4.0s to 1.0-1.3s. Chip wants stage directions back once gesture
work resumes, as real gesture cues rather than spoken text; parked as
spec §6 item 6. Same replay showed Jack claiming to turn off the lights
("Dousing the living room lights now") with no tools wired up — expected
until the home-automation tool schema exists, since `identity.md` tells
him he has those tools.

**Build step 5, 2026-09-25 — TTS and the first voice conversations**:
`tts.py`. `kokoro-pi` (PyPI, MIT, github.com/zreecespieces/kokoro-pi)
installed with no system packages. Its quick-start `kokoro-pi build`
fails without `--models DIR`; with it, the build downloaded the upstream
`kokoro-onnx` export (checksum-verified), compiled its ARM kernel, and
calibrated the int8 model in about 4 minutes, not the 15-25 its README
quotes. Measured 0.37x real time (3.6s of speech in 1.3s). Kokoro
outputs 24kHz; resampled to 16kHz with a windowed-sinc filter written
into `tts.py` (tested: 1kHz passes at full level, 10kHz is filtered out
rather than aliasing) instead of adding `scipy` for one function.

Voice: Chip auditioned 8 male voices by ear (4 British, 4 American),
each saying its number and the same pirate line. He liked 2
(`bm_george`), 7 (`am_michael`) and 8 (`am_santa`), and picked
`am_santa` as the most emotive.

*First live conversation* (scratch memory, `--wake-after 10`): the loop
worked end to end, and the honorific rule held (Matey until "this is
Chip", then Captain). Chip: speech good, gaps between sentences right.
Three problems:
- Replies still 50-80 words. Tightened `identity.md` to "about twenty
  words, one or two sentences"; replayed lines dropped to 12-29 words.
- Whisper stalls: "Captain, this is Chip" took 10s, and "Raise the
  anchor" took 20s and came back as "Where is the anchor?" x5. Cause:
  whisper.cpp's temperature-fallback retries, each a full decode. Fixed
  by turning retries off, capping tokens by audio length, and rejecting
  repetition.
- Two mumbles became plausible sentences ("Captain Jack, but you didn't
  know where you go.", "is good word") and Jack answered them. No audio
  had been saved, so `coordinator.py` gained `--save`, and Whisper's
  average token probability is now logged per utterance.

*Second live conversation*: no stalls (every transcription 0.38-0.69s),
delay to first sound down to 2.6-3.8s, 1.75s for the local "say
again" line. Chip did three gibberish utterances: two came back as
self-repeating guesses ("Can I get moved to goodbye" x2, "Are you a
wick, Jack?" x2) at probability 0.55 and 0.69, inside the range of his
real speech (0.60-0.80 with the names hint), and one as "P" at 0.02. So
a probability cutoff alone can't work. Adopted three layers (Chip's
call, all three): repetition rule extended to a 3+-word phrase twice; a
0.3 probability floor for extremes; and an `identity.md` line telling
Jack garbled lines should get an in-character "say again". Replayed on
the saved audio, the two local filters caught all three gibberish
samples and none of Chip's 10 real utterances ("So." at 0.10 was also
rejected; unknown whether it was speech). The `identity.md` line on its
own changed nothing on four garbled test lines: Haiku can't tell a
garbled line from an odd one without a signal. Candidate follow-up:
mark low-confidence transcripts as unclear when passing them to Haiku.

Also from the second run: utt08 was someone else in the room ("I'm
going to the bathroom..."), which Whisper transcribed in parentheses as
background, so it was rejected and Jack said "Say again?" to nobody.
Left alone until DoA and speaker ID can tell who's talking to Jack.

**Build step 7, 2026-10-07 — Motion & idle thread, full state machine**:
`motion.py` ports `exercise_hardware.py`'s already hardware-validated
gesture logic (Baseline, `resolve_move`, the ambient/excursion loops)
into a real long-lived thread — deliberately not a redesign, since that
logic is what Issue 25's breathing-gesture tuning was validated against.
The only real change from the dev harness is driving mode from
`set_mode()` (the Coordinator calls it on every transition) instead of a
blind random timer, and sending over the real `serial_link.py` writer
instead of a blocking one. A cross-library `find_gesture_anywhere()` was
needed because a Wav's paired gesture id can live in the dedicated
`wav_paired` library or directly in a mode library, as the existing
Asleep examples do — `find_gesture()` alone only checks one. Tested in
`tests/test_motion.py` against a small synthetic catalog (the real
catalog's `wait_ms` timings would make an automatic test slow); live-
checked standalone against the real bird (`motion.py --mode off_watch
--dry-run --seconds 15`, no Playback) — clean output, no crash, correct
asymmetric breathing swing, Chip confirmed correct movement by eye.
`gesture-catalog.yaml`'s `wavs: off_watch:` list was populated with all
162 real `wavFiles/` clips in the same pass (previously empty).

The `MODE:` meta-tag and the rest of the state machine (Asleep, the
15-minute Off Watch timeout, both keyboard phrase stand-ins, Motion/
Serial wiring into `coordinator.py`) were built the same session — see
[4.11](#411-sleep-mode-state-machine) for that half's own history, kept
separate since it's a distinct piece of design (transition logic) from
this one (gesture/idle-clip execution), per the spec/log split.

Build order (spec 4.16) is now fully implemented through step 7, except
the real wake-word models, which are GPU-blocked and not part of this
step - the keyboard stand-ins remain until Chip trains them.

**First live test with `--port`, 2026-10-07**: Chip ran
`coordinator.py --scratch-memory --port /dev/ttyUSB0` against the real
bird. The 2-minute On Watch no-prompt timeout fired correctly. Two real
findings:

- Every Haiku call failed with a 401 (`API key is invalid`) - Chip's
  key had hit its 30-day expiry, not a code problem; he'll get a fresh
  one. (This blocked testing the `MODE:` tag and beak-sync/motion
  against a real reply - still outstanding.)
- Both of two attempts at "Hi Jack, where are we sailing to today?"
  came back wrong and short (`"What should I do?"`, 1.4s audio; `"We're
  sailing to it today."`, 2.2s audio) - the transcribed audio length is
  much shorter than that whole sentence, and the first run's text bears
  no resemblance to it at all, consistent with the *start* of the
  utterance being lost rather than an ordinary Whisper mis-hearing.
  Root cause found by inspection (not yet re-confirmed live): `coordinator.py`
  printed `"[On Watch - speak to Jack]"` the instant `start_session()`
  queued the listening beep, not once the beep had actually finished
  playing - so someone reading that cue and immediately talking could
  easily speak into the ~0.3s the Listener is still deliberately deaf
  for (beep playback + `HOLDOFF_S`), losing exactly the sentence's
  opening words. Fixed by deferring that print to a new `beep_done`
  event, posted from `_on_playback` the same way `reply_started`/
  `reply_done` already are, so it's timed to when the beep actually
  left the speaker rather than when it was queued.
- Chip also tried the `sleep`-stand-in from what he thought was Off
  Watch and saw no effect. Reading the transcript: an Enter press
  (blank line, not visible in the pasted transcript) woke Jack back
  into On Watch between the timeout and typing `sleep` - so the fixed
  sleep phrase was correctly ignored outside Off Watch, per spec 4.11
  (nap from On Watch goes through the `MODE:` tag, never a fixed
  phrase). Working as designed, not a bug; worth re-testing by typing
  `sleep` immediately after `"[Off Watch ...]"` appears, with no Enter
  in between.

Still needed to close this out: a fresh API key, then a real live run
exercising a `MODE:` transition and beak-sync/motion together, and
confirming the beep-timing fix actually stops the clipped-start
problem.

**Beep-timing fix confirmed live, 2026-10-07**: the expired key was a
red herring (a typo in Chip's own notes - it was still valid); he
generated a fresh one anyway. Reran `coordinator.py --scratch-memory
--port ...`: Off Watch's periodic clip playback and the Enter-to-beep
On Watch transition both looked correct, and "Ahoy Jack, where are we
sailing today?" came back as 4.2s of transcribed audio ("Oh holy Jack,
where are we sailing today?" - Whisper mis-hearing "Ahoy" as "Oh holy",
p=0.61) matching the whole sentence, not a 1-2s fragment - strong
evidence the `beep_done` fix actually fixed the clipped-start problem
from the first live test, not just a plausible theory anymore. Jack's
reply was in character and conversationally apt, first audio 4.93s
after Chip stopped talking (consistent with the already-known
long-reply/no-streaming latency, not a new issue). This run ended via
the ordinary 2-minute no-prompt timeout, so it still didn't exercise a
`MODE:` transition or confirm beak-sync/motion against real speech -
both remain open for the next live run.

**Beak-sync/motion confirmed live, `MODE:` tag still not, 2026-10-07**:
same session, another attempt. Off Watch's idle clips now visibly
beak-synced correctly against real speech-shaped audio (previously only
checked against `AlignmentTone.wav` and standalone `motion.py --dry-run`)
- the first live confirmation of 4.8+4.10+4.12 all working together
through the real `coordinator.py` loop. Enter-to-On-Watch worked again.
Chip then said "That's all for now, Jack," meaning to end the session,
and Jack did return to Off Watch - but the printed line was `"[Off
Watch - no prompt for 2 minutes...]"`, the literal string
`_handle_timeout()` uses, not `_apply_pending_mode()`'s `"Jack ended the
conversation"` - so this was the ordinary 2-minute timeout firing, not
a `MODE: END_SESSION` tag. Root cause: Whisper transcribed the sentence
as "I'm so over now, Jack" (p=0.47, accepted - well above `PROB_FLOOR`
0.3), which doesn't read as an end-of-conversation cue, so Haiku
reasonably treated it as Chip sounding worn out and asked a clarifying
follow-up ("...Or just need a proper rest?") instead of signaling
`MODE: END_SESSION`. Not a coordinator bug and not the clipping bug
recurring (3.0s audio, a plausible length for the sentence) - it's
whisper-tiny's known rough accuracy on short out-of-context phrases,
the same gap spec 4.2 already flags as pending real-audio calibration.
A live `MODE:` transition still hasn't been confirmed - worth retrying,
ideally with a phrase Whisper is likely to transcribe cleanly.

**`MODE: NAP` confirmed live, and a real mic-reopen race found and
fixed, 2026-10-07**: same session, a third attempt - Chip said
"Goodnight, Jack" while On Watch. Whisper heard it correctly (p=0.49),
Jack replied in character with a two-sentence goodnight, and Jack did
go to Asleep - the first live confirmation of a `MODE:` tag actually
driving a transition - but the transcript showed an extra, unexplained
exchange in between: a rejected "no words" utterance (p=0.03) and its
own "didn't catch that" reply, printed *before* the `"[Asleep - Jack
said goodnight...]"` line. Root cause: `_on_playback` reopened the mic
(a finite `ignore_until`) after *every* sentence finished, not just the
reply's last one - so the ~0.3s gap between the goodnight reply's two
sentences was a real listening window. A stray sound there got
dispatched as a genuine `utterance` event while `mode` was still
`on_watch`, `handle_utterance()` rejected it but still called
`speak()` for the "didn't catch that" filler, which reassigns
`_first_tag`/`_last_tag` - clobbering the original reply's own tags
before its real last sentence could fire `reply_done`. The nap still
happened, but only because the filler reply's own completion later
reused the still-set `_pending_mode = "NAP"` by coincidence; had no
further utterance arrived, Jack would have silently never applied the
tag and sat in On Watch indefinitely (`speak()` also clears `deadline`,
so even the 2-minute timeout can't recover from this). Fixed in
`_on_playback`: only reopen the mic when the sentence that just
finished is the reply's actual last one (or the beep) - mid-reply
sentence boundaries now leave the mic deaf (`ignore_until(inf)`
untouched) straight through to the end of the whole reply, matching
the turn-taking (no barge-in) design already decided for this build
(see this section's "Designed 2026-09-25" entry, above) rather than
treating each sentence as its own turn boundary. Added
`check_mid_reply_sentence_gap()` to `tests/test_coordinator.py`,
verified it fails without the fix and passes with it.

**Mic-reopening fix confirmed live; `MODE: END_SESSION` and the
sleep-phrase stand-in both confirmed clean, 2026-10-07**: a fourth
live `--port` attempt, same session. Chip said "that's all for now
Jack" (transcribed correctly this time, 2.7s audio, p=0.50); Jack's
reply was again two sentences ("Aye, aye!... Matey. I'll be here when
ye need me.") - the same shape that triggered the mic-reopening race
above - and this time it went straight to `"[Off Watch - Jack ended
the conversation...]"` with no intervening rejected utterance,
confirming the fix holds live, not just in the regression test. This
is also the first clean live confirmation of `MODE: END_SESSION`
itself (the NAP transition two attempts ago only worked by the
coincidence the fix above describes). Chip then typed `sleep`
immediately after the `"[Off Watch ...]"` line, with no Enter first,
and got `"[Asleep - Goodnight, Jack...]"` - confirming the sleep-phrase
stand-in works correctly when tried as designed, resolving the "did
nothing" mystery from the very first live test as the suspected
stray-Enter explanation, not a bug.

This closes out the last open item from section 4.16's build order for
step 7: a real live voice conversation with beak-sync, ambient motion,
and a `MODE:` transition all confirmed working together end to end.
Remaining work (timeout/phrase tuning, real wake-word models, On Watch
excursions, reply-length/streaming refinements) is tracked in
CLAUDE.md's work list, not here - none of it changes this section's
design.

Correction from Chip after the fact: the leading rejected utterance in
this run (`"[BLANK_AUDIO]"`, 1.3s audio) wasn't silence caught before
he started talking, as first guessed above - the Listener actually
cut him off and Jack replied "didn't catch that" while he was still
mid-sentence. That's the VAD's end-pointing (`END_SILENCE_MS`)
declaring the utterance over too early, most likely on a brief natural
pause, rather than a beep-timing or mic-reopening issue (both of which
are about the *start* of an utterance, not an early cutoff mid-way
through). Repeating the sentence worked. Not a new bug - this is
exactly the kind of gap spec 4.1/4.2 already flag as pending
real-audio calibration (the VAD/STT thresholds are initial numbers,
not tuned against real speech cadence yet) - logged here as a concrete
data point for that future tuning, not actioned now.

**Mic permanently deafened by Motion's own clips, found live wiring in
the real `WakeSpotter`, 2026-10-11**: with `wakeword.py`'s `WakeSpotter`
already live-watched standalone and working correctly (both phrases
detected, no false positives, even with household background noise),
it was wired into `coordinator.py` - frames fan out to both `Listener`
and `WakeSpotter` from a new `_on_frame`, and `_on_playback` gates the
spotter's `ignore_until` the same way as the Listener's. The first live
`--port` watch after wiring it in: neither wake-phrase attempt worked
by voice (both times recovered via the Enter stand-in); a deliberate
follow-up batch of 10 more attempts scored 0/10 - not the ~75% recall
training measured, so not just bad luck. Root cause: `_on_playback`'s
mic-reopening check only recognized a reply's true last TTS sentence
(`_last_tag`) or the listening beep (`BEEP_TAG`) as things that should
reopen the mic when they finish - but Motion's own idle/excursion/
settle-in wav clips play through this same `Playback` instance too,
tagged with their own filename, which matched neither. The very first
such clip to finish playing in Off Watch or Asleep left the mic (and
now the spotter) at `ignore_until(inf)` permanently for the rest of
that mode - a latent bug since Motion was wired in (2026-10-07) that
had no visible effect until today, because nothing was actually
listening during Off Watch/Asleep before (only the keyboard stand-in,
which doesn't touch the mic). It also fully explains the earlier
"Goodnight, Jack" session's two failed voice-wake attempts in
retrospect: each followed a clip finishing, and each recovered by
falling back to Enter, then working fine once On Watch (since the
first real reply's last sentence finishing happened to reset
`ignore_until` correctly).

Fixed by generalizing the reopen check from "is this the reply's true
last sentence, or the beep" to "is this tag anything other than a
mid-reply sentence" - `if not isinstance(tag, tuple) or tag ==
self._last_tag`, since every reply-sentence tag is a `(reply, i)`
tuple and everything else (a wav filename, `BEEP_TAG`) is a
self-contained single item that should reopen the mic the moment it
finishes. `tests/test_coordinator.py` gained
`check_nonreply_clip_reopens_mic()`, confirmed to fail without the fix
(reproducing the exact bug) and pass with it. Also found and fixed in
the same live session, unrelated to this bug: see `MEMORY: NONE`
leaking into speech, this section's sibling fix in
[4.11](#411-sleep-mode-state-machine)'s history above.

**Confirmed live, 2026-10-11, same day**: added a debug hook
(`WakeSpotter`'s `on_score`, wired to `Coordinator._on_spotter_score`)
printing any score above a low floor (0.1) while not On Watch - cheap
visibility into near-misses vs. true silence, and exactly the kind of
data spec 4.1's threshold calibration will eventually want. First
re-watch after the mic-reopening fix reported 0/3 from Asleep still -
but closer reading showed those attempts were against a session that
had never actually reached Asleep in the first place: unrelated STT
repetition-hallucination failures (a known, separate, worse-than-usual
issue that session - see [4.2](#42-speech-to-text-stt)) kept blocking
the verbal path out of On Watch, and typing `sleep` from On Watch is
correctly a no-op by design (the stand-in is Off-Watch-only, spec
4.11) - so Jack was stuck On Watch the whole time, not failing to wake
from a genuine Asleep. Retested properly (waited out the 2-minute On
Watch timeout to Off Watch, typed `sleep` to reach Asleep with no STT
involved) and both phrases fired correctly and repeatedly by voice from
there: wake from Off Watch (0.81), sleep phrase from Off Watch (0.93,
0.92), wake from Asleep (1.00, 0.96) - cycling through the whole state
machine multiple times cleanly. Closes out the wake-word spotter's live
validation; the keyboard stand-ins remain available permanently
alongside it (2026-10-11 decision, see CLAUDE.md).


**Squawk filler and first-sentence split, 2026-10-15** (both aimed at the
~3s wait before Jack answers). Filler: a random squawk from
`wavFiles/fillers/` queued the moment an utterance is handed over -
first placeholders cut from an existing clip (Kath: "sounds like a
crow"), then six real macaw calls from xeno-canto picked by Chip and Kath
from an 8-way audition on the bird. After a live session Chip asked for a
beat before it: a squawk the instant speech ended felt abrupt, so it got
0.3s of silence first. STT already runs in parallel with it, so this
only moves the squawk within the wait. Chip felt that could still be a
little longer; session17 showed Jack's first word never came before 2.4s
after speech ended, so 0.6s was tried live (session18): squawks ended
0.9-1.2s after speech, first audio 2.32-3.48s (mean 2.78s, same as
before - the filler never delayed a reply). Chip: "0.6 felt good" - kept.
Same session, tiny.en with the bird on the towel: 3 of 6 transcripts had
an error ("What did you have" -> "What you have", "Go for sail" -> "Go for
a sale", "quick conversation" -> "quick count recession"); Haiku's
replies stayed sensible on all three.

Head tilt with the squawk, same day: `Motion.squawk_tilt()` plays a new
`fx-squawk-tilt` gesture on its own short thread, starting with the
squawk's lead-in silence (the ~0.1s playback latency means the head
arrives about as the sound starts), holding for the squawk's length,
then easing back over 350ms. It ignores the listening hold - the mic is
already deaf while the squawk plays - and the main Motion loop pauses
while it runs. Bench-auditioned on the bird with six squawks: up 8deg /
cocked 15deg looked too much; Chip's estimate of 6/10 looked right. Chip
would like the cock toward the speaker once DoA is available. Live
`--port` conversation (session19): Chip - motion smooth, angles about
right, no delay to the reply. First audio 1.92-3.32s (mean 2.60s; minus
STT 1.40-2.13s, the best yet); the tilt is back at rest by ~1.65s after
speech ends at the latest. 5/5 transcripts correct.

First-sentence split: session16's first-audio times (2.0-3.6s) minus STT
tracked the length of Jack's first sentence (1.5s for 6-7 words, 2.8s for
13) - Kokoro synthesizes a whole sentence before any of it plays. Rendered
four real long sentences whole and split at a comma/dash: first sound
0.8-1.8s sooner, piece 2 always synthesized well before piece 1 finished
(synthesis ~3x faster than playback; tightest case 6 words then 19 had
1.3s to spare), join pause 0.02-0.28s longer than Kokoro's own. Chip had
set the bar - an audible mid-reply gap would be worse than a slow start -
and in a whole-vs-split audition on the bird, heard twice, "can't really
hear the split at all." Built as `tts.split_first_sentence()`, first
sentence only (later ones already synthesize while earlier ones play).
Not yet measured live.
### 4.4 Persona and Identity Prompt

**Reply-length target raised, 2026-10-12**: live conversation runs
(both of 2026-10-12's STT confirmation sessions) consistently ran
25-45 words per reply against `identity.md`'s "about twenty words"
target - Chip's read, after getting used to Jack's cadence, was that
they don't actually feel overly long, but could stand to come down a
little. Measured the ordinary-conversation replies from one full
session: mean 31 words, range 19-36. Raised the target from twenty to
thirty words - close enough to current behavior to be realistic, with
still some room to trim the longest replies. The existing "unless
someone asks for a story, a recipe, or more detail" exception (already
in `identity.md`, unchanged) was confirmed live the same day: a reply
to "do you have a short mystery story for me?" ran well over a hundred
words and Chip didn't want it shortened - the exception, not the
baseline, is what should govern a reply like that.

**Persona text crept into code, 2026-10-18.** Chip asked whether the
in-character lead-in examples written into `home.py` that day ("Aye
aye!", "Right away, Matey.") broke the earlier statement that character
lives in the persona file. They did - and an audit found an older leak
the spec's portability note had missed: `coordinator.py`'s `DIDNT_CATCH`
("Arr, didn't catch that over the wind..."), spoken without Haiku.
Decided (Chip): `home.py` keeps only the mechanism (say a short varied
line before a tool call, never claim it's done), the examples moved to
`identity.md`'s "Speaking aloud" (text-checked: lines still vary);
`DIDNT_CATCH` stays in code but is listed, with the clips, fillers, TTS
voice and gesture catalog, as the non-prompt assets a persona swap must
also replace (spec 4.4).

### 4.3 Conversation Orchestrator

**Streamed replies, 2026-10-12**: tackled next on the work list after
the wake-threshold calibration and the timeout decision - the delay to
Jack's first sound (section 4.16's "next lever," flagged since the
original build in September) comes from waiting for Haiku's *entire*
reply, tag lines included, before any of it can be spoken, even though
TTS already synthesizes sentence by sentence once it has something to
work with.

Added `orchestrate.py`'s `SpeechStreamer`: an incremental version of
`tts.split_sentences()` (same too-short-fragment-merges-forward rule),
fed piece by piece as `client.messages.stream()`'s text arrives rather
than all at once. It stops cold at the first newline rather than
waiting for the stream to finish: a real spoken reply is single-line
prose (see `identity.md`'s style rules) and `MODE:`/`MEMORY:` always
start on their own line right after it, so a newline alone reliably
marks "no more speech after this point" - confirmed by feeding sample
replies through character-by-character and checking the result matches
`split_sentences()` exactly, for every chunk size tried. One accepted,
documented difference: a too-short trailing fragment with nothing after
it can't be merged backward into an already-dispatched sentence (that
sentence may already be synthesizing or playing by the time the stream
ends), so it's spoken as its own slightly-short sentence instead - a
cosmetic edge case, not a correctness one.

`get_reply_stream()`/`stream_turn()` wrap this the same way
`get_reply()`/`take_turn()` already wrapped the non-streaming call;
both now share one tag-parsing/memory-saving tail (`_finish_turn()`,
factored out of the old `take_turn()` body, pure extraction, no
behavior change). `coordinator.py`'s `handle_utterance()` switched from
`take_turn()` to `stream_turn()`, passing an `on_sentence` callback that
tags and queues each sentence to TTS the moment it's ready - exactly
the dispatch speak() used to do all at once, now spread across the
stream. Confirmed this is actually incremental, not just correct: a
test wraps the fake stream to count how many characters had been
consumed when the first sentence was reported, and checks it's well
short of the full reply.

This opened a real race that couldn't happen with the old all-at-once
`speak()`: a reply's true last sentence isn't known until the full
reply (tags included) has arrived, and if TTS/Playback happen to be
faster than the rest of the network round-trip, that sentence's own
"finished" playback event can come and go *before* `_last_tag` is set
to match it - exactly the class of bug the 2026-10-11 sentence-gap race
was (docs/log.md's 4.16 history), just a different pair of racing
events. Fixed by tracking how many of the current reply's sentences
have already finished playing (and the real `dac_time` of the most
recent one) as they happen, independent of whether `_last_tag` is set
yet; once the reply's sentence count is finally known,
`coordinator.py`'s new `_finish_reply()` checks whether that count was
already reached and, if so, fires the mic-reopen/`reply_done` logic
immediately using the dac_time already recorded, rather than silently
dropping it. Verified live (temporarily disabling the catch-up branch
by hand, not `git stash` - this fix lives inside an `if` body, not a
separable diff) to fail without it and pass with it
(`tests/test_coordinator.py`'s `check_late_last_sentence_race`).

Also fixed, found while handling the error path: `handle_utterance()`
now has to start pausing the On Watch timeout (`_begin_reply()`) before
knowing whether Haiku will reply at all, since sentences can start
queuing before the full turn succeeds or fails - if a turn fails with
*zero* sentences ever spoken (an API error with nothing streamed in
yet), the old all-at-once `speak()` simply never touched `deadline` at
all, but the new per-reply bookkeeping would otherwise leave it paused
forever with nothing left to resume it. `_finish_reply()` now resumes
the ordinary 2-minute timer itself in that specific case, the same way
`_apply_pending_mode()` does when Haiku signals no mode change.

All new logic (`SpeechStreamer`, `stream_turn()`,
`coordinator.py`'s per-reply bookkeeping and the race catch-up) is
covered by `tests/test_streaming_reply.py` and new cases in
`tests/test_coordinator.py`; the full existing suite (including the
2026-09-25/2026-10-07/2026-10-11 regression tests for the sentence-gap
race and the non-reply-clip mic reopen) still passes unchanged. Not yet
done: a real live-device latency measurement confirming the expected
improvement - blocked this session on an expired `ANTHROPIC_API_KEY`
in the shell environment, not a code issue; the automated fake-client
tests already confirm the mechanism is genuinely incremental.

**Second paragraphs silently dropped, 2026-10-14**: the first live run
with streaming on (Chip, `--port`, scratch memory) showed three of six
replies printed as two paragraphs separated by a blank line, and in
every case the second paragraph was never spoken. Root cause was
`SpeechStreamer`'s own design assumption above - "a real spoken reply
is single-line prose" - which held in the samples it was tested against
but not in Haiku's actual output; the first newline ended speech for
the whole reply. The non-streaming path never had this bug
(`split_tags()` peels tags off the end, and `split_sentences()` treats
a newline as whitespace), which is why it hadn't shown up before.
Fixed by stopping only at a line that *starts* like a tag (`MODE:`,
`MEMORY:`, or a ` ``` ` fence - the same three shapes `split_tags()`
already handles), holding back just the first few characters of each
new line until they rule a tag in or out, so the latency benefit is
kept. Regression samples in `tests/test_streaming_reply.py` include
the live reply's exact shape plus prose lines deliberately starting
"Memories..."/"Mode of..." (must not be mistaken for tags); confirmed
via `git stash` that they fail on the old code. The same run also
reported degraded recognition - a separate issue, not caused by this
bug (no STT/capture/listener code changed since the 2026-10-12
confirmation runs); not yet diagnosed, needs a `--save` session.

**Haiku 4.5 vs Haiku 5.5, 2026-10-19** (`compare_models.py`, one pass,
20 scripted turns per config, fake vendor link). Haiku 5.5 is listed at
$0.10/$0.50 per MTok against 4.5's $1/$5 (its tokenizer counts about
30% more tokens for the same text). It thinks by default, so it was
tried three ways.

| config | checks | first sentence (median / max) | tool turn | words | $/turn |
|---|---|---|---|---|---|
| 4.5 (current) | 20/20 | 1.00 / 1.68s | 1.98s | 22 | 0.0075 |
| 5.5, thinking off | 20/20 | 1.01 / 1.62s | 2.05s | 29 | 0.0010 |
| 5.5, effort low | 19/20 | 1.58 / 2.51s | 2.14s | 22 | 0.0010 |
| 5.5, effort medium | 14/14 | 1.40 / 3.28s | 2.47s | 20 | 0.0012 |

- Speed: 5.5 with thinking off matches 4.5. With thinking on it's
  slower, and the lead-in line before a tool call mostly disappears:
  the first sentence comes only after the tool runs.
- Thinking on breaks Jack's conversations: once a memory is saved, the
  system prompt (which includes memory.md) changes, and the next call
  is rejected with 400 "thinking block bound to a different
  conversation" (the whole medium-effort chat run failed). Thinking
  would need memory moved out of the system prompt, or the
  `drop_block` beta. Not worth it here.
- "Water the courtyard for ten minutes": 4.5 ran five minutes and
  offered another five. 5.5 (thinking off and low) called `water_zone`
  twice in one turn and told the person "ten minutes, in two runs". In
  reality the second call just restarts the same 5-minute run, so the
  device cap held but Jack misreported it. The thinking-off run also
  spoke its own reasoning aloud first ("The water_zone tool caps at five
  minutes per run... The request came from someone not in my memory, so
  I'll address them as Matey.").
- Persona: 5.5 is plainer - "Sorry, Matey, I've no hand on the
  thermostat. I can only work...", "Hello there, Mistress Kath! Good to
  hear from you." - more "you" than "ye", and recites the
  capabilities list. 4.5 stays in character on the same turns.
- Garbled input ("My whole old jack."): 4.5 and 5.5-low asked again; 5.5
  with thinking off answered it as if it were wordplay.
- 5.5-low tagged "Goodnight, Jack. Time for bed." END_SESSION instead of
  NAP.

Follow-up the same day - was the plainer voice the wording or the
model? Reran 5.5 (thinking off) with a scratch copy of identity.md
(`compare_models.py --identity`) changed in three places: pirate grammar
all the way through ("ye"/"yer", "be", "me"); declining a request or
reporting a device result "is not serious - stay fully in character";
decline "in your own words - don't recite this list". The voice came
back: "ye" throughout, the thermostat/door refusals in character ("Ye'll
need to set seventy yerself at the wall unit"), no recited list, and the
garbled line now got "Could ye say that again?" So it was mostly the
wording - 5.5 weighs "ease off when someone needs a straight answer"
and "don't force one into every sentence" more literally than 4.5.
Not fixed by the wording: 5.5 still spoke its reasoning aloud twice,
each as a first paragraph before the reply ("Kath is noted as
"Mistress" in memory, but she's just greeting me, not giving an order,
so no tool call needed."), and still called `water_zone` twice for ten
minutes and reported "two runs of five minutes each".

**Decided (Chip, 2026-10-19): stay on Haiku 4.5.**

The same three wording changes tried on Haiku 4.5 (same day): little
change in voice (4.5 was already in character), and 6 of 10 double
watering calls against 3 of 10 with the real wording - so not adopted;
identity.md unchanged. The double call itself is now refused in code
(see 4.6).
5.5 with thinking off is the only viable variant - same speed, about an
eighth the cost - but needs identity.md retuned for it and a rerun.

### 4.5 Memory Subsystem

**`[joke]` taking personal preferences, fixed 2026-10-21**: during the
speaker-ID wiring checks, Kath's "remember I love gardening on Sundays"
was saved as `[joke]` rather than `[household:Kath]` in 2 of 3 runs.
Cause: the `[joke]` section of `memory.md` was headed "Running jokes &
preferences" - and Haiku sees those headings in its system prompt, so a
personal like or dislike looked at home there. `tests/test_memory_tags_live.py`
(7 cases, 3 runs each, every line with a voice note): before, 4/21
wrong - "I can't stand Mondays" as `[joke]` 3/3, gardening 1/3. Renamed
the heading to "Running jokes" (`orchestrate.py`'s section map,
`memory.md`, the design doc) and added to `identity.md`'s `[joke]` line
that someone's own likes or dislikes, even funny ones, go under
`[household:Name]`. After: 21/21, with real bits (a nickname for the
cat, shouting "Where?" at "treasure") still `[joke]` and the office-light
preference still `[automation]`. The voice-note live test still passes
15/15.

**Live memory moved out of the repo, 2026-11-09** (CLAUDE.md item 11,
step 4, for the boot service's separate `~/jack-live` checkout): memory
now lives in `~/jack-data/memory.md` (`datadir.py`, `JACK_DATA`
overrides), seeded once from the repo copy, which stays as the template.
`identity.md` deliberately stays in the repo - it changes with the code,
not with conversations. A memory dir may still carry its own
`identity.md` (scratch copies, `compare_models.py --identity`), which then
wins. Saves are now atomic (temp + fsync + rename + dir fsync); before,
`write_text()` truncated first, so a power cut mid-save could have
emptied the file. `--scratch-memory` copies the template, not the live
file, keeping tests deterministic. Voiceprints (git-ignored, so they'd
never have reached `~/jack-live` either) moved to
`~/jack-data/voiceprints/` in the same change. The seeded file is
identical to the repo copy today; the template still carries the real
household facts, left as is. Test: `tests/test_live_memory.py`.

### 4.6 Home-Automation Tool Schema

**Built and live-tested, 2026-10-18.** Choices made along the way:

- **Device capabilities come from the CSV's `Type`, not the vendor's
  feature list.** Chip lists what a device *controls* (a light on an
  outlet is a light), which is also what decides what's safe to do with
  it - and it keeps the tool schema fixed rather than depending on which
  vendor clouds answered at startup. Vendor ids are looked up by name on
  first use for the same reason.
- **Fountain pump: confirmation, not a run-time cap.** First thought was
  a device-side countdown like irrigation's; Chip pointed out a filled
  fountain can rightly run for hours while a dry one burns out in
  minutes, so the guard is a spoken "it has water" instead. Code can't
  judge a yes, so it enforces the order: the first request is held and
  Haiku is told what to ask; a call in the very next turn goes through.
  Side effect accepted: "turn on the fountain, it's full" still gets
  asked.
- **First live fountain test exposed tool-description wording.** The
  `set_power` description said the pump "needs a yes from the person
  first". Haiku took that as an instruction to ask *before calling the
  tool* - no tool call, so the code's hold never ran, and it invented
  its own question ("ready to set those waters splashin'?") with nothing
  about water. Safe (a yes would only have got a second, held ask) but
  wrong. Fixed by telling Haiku to call straight away and let the result
  say what to ask; the rerun called the tool, got held, asked "does it
  have water in it?", and on "No" made no call (pump switch confirmed
  off). Lesson: when code owns a rule, the tool description should say
  "call it", not describe the rule - Haiku will try to follow a rule
  itself.
- **Stop watering stops the whole controller.** Rachio's stop is per
  controller, so the result names "Waterman (all zones)" rather than the
  first zone (it said "Courtyard" in the first live run - right action,
  misleading line).
- **First voice conversation with the tools, 2026-10-18** (session20,
  `--port`, scratch memory): "turn the office lights off" switched all
  three office lights in one call and "turn them back on" restored them;
  "it can be better with the nook light off" was taken as a request.
  Time to first word: 2.8-3.2s for ordinary turns, 3.4-4.3s for tool
  turns (the second Haiku round trip), and 6.2s for the *first* tool
  turn - the cold vendor lookups (Smart Life login, device list, each
  device's functions). Fixed by `Home.warm_up()`: the same read-only
  lookups run in a background thread at startup (~5s, finished long
  before Jack's models load). Not yet re-measured live. Haiku never
  spoke a lead-in before a tool call, so the extra second is silence
  after the filler squawk.
- **Lead-in line before tool calls, 2026-10-18** (Chip: "puts Jack
  one-up on Alexa, who also has the pause"). `prompt_section()` now asks
  for one short, varied in-character line before any tool call, spoken
  while the tool runs. First wording gave one example and Haiku repeated
  it verbatim every time; several examples plus "different each time"
  fixed that. Session21 (voice, `--port`): tool turns reached first word
  in 2.6-3.9s vs 2.3-3.0s for ordinary turns (session20: 3.4-6.2s), the
  first tool turn 3.9s with the startup warm-up. Chip also tested an
  unnamed room on purpose: "put the fan on to one", right after asking
  for the office strip lights, switched the *Living Room* fan. Chip's
  call: acceptable - the earlier request could as well have been for
  lights elsewhere - so no "which room Jack is in" default added.
  (Side note: the session looked as if "That's all for now" hadn't
  switched Jack to Off Watch, twice; it had - the shell's `grep` is
  `ugrep`, which held log lines back despite `--line-buffered`. py-spy
  showed Motion running Off Watch.)

**One watering run per turn, 2026-10-19.** `compare_models.py` showed
"water the courtyard for ten minutes" sometimes became two 5-minute
`water_zone` calls in one turn, reported as "ten minutes" - 3 of 10 runs
on Haiku 4.5 with the real identity.md (6 of 10 with a reworded
scratch copy). Rachio runs one zone at a time, so the second call only
restarted the same 5-minute run: the device cap held, but Jack's report
was false. `home.py` now refuses a second run in the same turn (a
failed run doesn't count), and the tool description says "One run per
request, and it can't be queued for later". Rerun 10x after the fix:
every reply honest about five minutes; the first version of the fix
still drew one "I'll give ye another five once this round's done" (Jack
has no scheduler), which the "can't be queued" wording removed. A few
replies still offer "want me to run it again when this one finishes?",
which works if the person comes back and asks. Regression check:
`check_watering_once` in `tests/test_home_tools.py` (fails without the fix).
