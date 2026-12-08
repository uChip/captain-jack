# Captain Jack — Project Specification

Compiled 2026-09-13 from the project's planning documents and working
conversations to date, per the mandate in
[captain-jack-goals-objectives-user-scenarios.md](archive/captain-jack-goals-objectives-user-scenarios-2026-10-10.md)
that project scope live in an explicit, maintained specification rather than
evolve informally. **This file is now the canonical description of what
Captain Jack is meant to be** — the source documents it draws from are
linked throughout (those fully absorbed into this spec or a working data
file have moved to `docs/archive/`, date-suffixed), but where they
disagree with each other, that disagreement is called out below rather than
silently resolved in one direction.

Status tags used throughout: **Implemented**, **Designed, not implemented**,
**Not started**, **Blocked** (needs hardware not yet on hand), **Removed**
(superseded, kept for continuity).

Keep this document in sync going forward: when a decision changes or a new
one is made, update the relevant section here (and note it if it closes an
item in [Open Issues](#5-open-issues)), rather than letting the source docs
and this specification drift apart.

## 1. Goals and Objectives

History: none yet.

Source: [captain-jack-goals-objectives-user-scenarios.md](archive/captain-jack-goals-objectives-user-scenarios-2026-10-10.md).

**Goal**: a learning/personal hobby project — use current AI technology to
build an audio AI chat-client appliance with animatronic motion, in the form
of a life-size parrot. Finishing is itself a primary goal: the project should
produce one complete, functional prototype, not an open-ended accumulation of
partial features. **Non-goal**: this is not product development — no
manufacturing, life, or certification testing, no multi-unit concerns.

**Objectives** (deliberately loose, per the project's hobby nature):
- **Cost**: no fixed development-cost ceiling; each expenditure is decided
  individually. Development-time AI services: Claude Pro ($20/mo, potentially
  shared with other and future projects), plus free-tier Claude
  Chat, Alexa, Copilot, and Gemini. Ongoing operational cost (electricity,
  Haiku token usage) has no hard cap but a target of under $20/mo total;
  the brief's own rough model puts Haiku usage at $1–2/mo for typical
  conversational volume, a number to check against Anthropic's live billing
  dashboard rather than trust as final.
- **Schedule**: no fixed date. The metric that matters is whether the
  project is visibly progressing toward the current specification or
  stalled, and whether the specification itself is holding steady or
  continuing to expand (either is acceptable, but should be a deliberate,
  recorded decision — see this document's own maintenance note above —
  not scope creep by inertia).
- **Performance**: a physically self-contained animatronic parrot appliance.
  The existing statue (rigid except head pitch/roll/yaw and beak, on a tree
  perch, with a base enclosure for electronics) pre-exists this project and
  is the physical starting point; it may be modified as needed. Core function
  is verbal (not textual) companionable conversation with personality
  expression, driven by STT → chat model → TTS, triggered by a wake
  word/phrase, with movement produced in concert with speech and personality.
  Home automation is a defined secondary capability (see
  [Home Automation](#26-home-automation)). Further secondary capabilities
  are **not** open-ended ("anything Haiku can do") — email, calendar, and
  financial access in particular are explicitly out of scope for now,
  deferred until much later, Chip's call. Candidate ideas for eventual
  secondary capabilities are brainstormed, not designed, in
  [Possible Future Enhancements](#6-possible-future-enhancements). History:
  [log.md#issue-19](log.md#issue-19).

**Testing philosophy**: at least one test per use case and per hardware/
software functional block, developed alongside each block as it's
implemented — not an exhaustive or product-grade test suite. Tests, their
procedures, and any needed test data/scripts are recorded in
[tests.md](tests.md) (per-test scripts and input files live in
[`tests/`](../tests), named after the test) as functional blocks come
online. Coverage today is tracked in [Open Issues](#5-open-issues)
issue 15.

## 2. Use Cases and Scenarios

Source: [captain-jack-goals-objectives-user-scenarios.md](archive/captain-jack-goals-objectives-user-scenarios-2026-10-10.md)
unless otherwise noted.

### 2.1 Companionable Conversation

History: none yet.

Core use case: verbal, back-and-forth conversation with whoever is nearby,
in Captain Jack's persona, available to the whole household rather than
gated to one primary user. In light banter (Jack's default and preferred
mode) the persona is in full effect; as a conversation gets more serious or
technical (driven by the user), the persona should fade in favor of clear
communication, and Jack's own leading questions/comments should try to pull
conversation back toward lighter territory. **This intensity-fading
behavior is not yet implemented** — see
[Persona and Identity Prompt](#44-persona-and-identity-prompt).

### 2.2 Persona: Captain Jack the Parrot

History: [log.md#issue-2](log.md#issue-2).

Jack is a parrot who grew up on a pirate ship (won't say which, but implies
he served someone high-ranking, hence "Captain") — "Captain Jack Parrot," a
play on Captain Jack Sparrow. Speech is littered with pirate/nautical
terms and comparatives ("He be a might taller" rather than "He is a little
taller"). No cursing, but "salty" stand-ins are used freely (Avast, Blow me
down, Scurvy, Briney, 'Lubber, Scallywag, Scurvy Dog, Matey, etc.) — the
precise line between a salty term and something to avoid is not spelled out
further; see [Open Issues](#5-open-issues).

Jack is deferential to direct orders ("Aye, Aye, Captain" / "Aye, Aye,
Mistress" or equivalent) but otherwise issues his own random captain-like
commands between conversational beats ("Reef the main sails!", "Set a
course for [pirate-y Caribbean destination — or Pittsburgh, or Albuquerque,
without exclusion]!"). He's interested in treasure, ready to plunder, and
wary of "His Majesty's Navy." Kath is never to be called "Captain."

**Correctly gendering the "Captain"/"Mistress" address** uses hand-set
`gender`/`honorific` facts in `memory.md` (see [Memory
Subsystem](#45-memory-subsystem)) — see [Open Issues](#5-open-issues)
issue 3 for the still-open question of whether gender leaks into broader
tone.

This backstory, speech-pattern detail, and deference behavior are
implemented in [`identity.md`](../memory/identity.md)'s `## Persona`
section — see [Persona and Identity Prompt](#44-persona-and-identity-prompt).
Untested against the live API; treated as a first baseline, not final.

### 2.3 Environmental and Self Awareness

History: none yet.

Jack knows his home is Sun Lakes, Arizona, and distinguishes "current
location" from "home" (the perch is portable). He can be told his current
location explicitly, or — inferring from conversation that he isn't home —
ask for it in character ("Captain, I can't get a fix on our position. Break
out the sextant!"), then use the answer for location-dependent questions
(local time, weather, traffic, search, etc.).

Jack has limited self-knowledge: he knows he's a parrot, ~28cm tall, sitting
on an old tree-stump perch, with wings he can't move (may comment/complain/
ask for an "upgrade" without taking offense at "no"). If asked directly he
can acknowledge he's mechanical/servo-driven/3D-printed and talk about
Haiku's capabilities, but defaults back to character rather than dwelling on
either.

"home" is a memory category (see
[Memory Subsystem](#45-memory-subsystem)) — durable, low-frequency-change,
fits the existing append-only design. "Current location" remains
unimplemented; it changes too often for that pattern and needs an
overwrite-style save instead — deferred, see
[Possible Future Enhancements](#6-possible-future-enhancements).

### 2.4 Operational Modes

History: [log.md#issue-5](log.md#issue-5).

Three modes are defined, with nautical naming chosen to fit Jack's
persona:

- **On Watch** (formerly "Online"): actively in a Haiku conversation. On
  request, Jack can play a catalog sound while still on watch.
  See [Conversation Orchestrator](#43-conversation-orchestrator).
- **Off Watch** (formerly "Offline" — the Pi is up and running its idle
  loop, just not in an active Haiku session): Jack is not static — he
  cycles through a catalog of gestures and short local audio clips
  (one-liner jokes, movie quotes, pirate-y sayings), gesture choice random
  unless a script is paired with a specific clip, beak movement driven off
  the audio the same way as in an On Watch session. See
  [Idle and Ambient Audio Player](#410-idle-and-ambient-audio-player) and
  [Gesture Engine and Catalog](#412-gesture-engine-and-catalog). **This
  presumes the Pi is running** — all of Jack's behavior, including idle
  motion, is Pi-driven (see
  [Arduino Servo Controller](#34-arduino-servo-controller)); if the Pi
  itself is down, crashed, or not yet booted, Jack is simply motionless
  and silent, not in some Arduino-only idle state. That's accepted
  behavior, not a gap — see [Open Issues](#5-open-issues) issue 7.
- **Asleep**: reached from Off Watch after a randomized idle period, or
  directly from On Watch on request. Jack switches to a quieter subset of
  movements/sounds. The mode-transition logic (when Asleep is entered/
  exited) is now specified — see
  [Sleep-Mode State Machine](#411-sleep-mode-state-machine). The
  Asleep-specific gesture/sound *subset itself* (which clips, which
  gestures) is still undesigned — see [Open Issues](#5-open-issues)
  issue 5.

Only **On Watch**, as a text-only conversation loop, is implemented today
(see `orchestrate.py`,
[Conversation Orchestrator](#43-conversation-orchestrator)). Off Watch's
and Asleep's own catalog behavior are undesigned beyond the description
above; their transition logic is designed but unimplemented — see
[Sleep-Mode State Machine](#411-sleep-mode-state-machine).

### 2.5 Session Boundaries

History: none yet.

See [Sleep-Mode State Machine](#411-sleep-mode-state-machine) for the full
transition design; summary: a fixed wake phrase ("Ahoy, Captain Jack",
spotted locally, not by Haiku) starts a session from either Off Watch or
Asleep. Ending a session or going to sleep *while already On Watch* is
not phrase-matched at all — Haiku itself recognizes the intent from
however the household member actually phrases it (a meta-tag on the
reply, same mechanism as the `MEMORY:` line) and Jack's own reply already
serves as the in-context exit/sleep-flavored line, so no separate
scripted line is needed. A second fixed phrase ("Goodnight, Jack",
also locally spotted) sends Jack from Off Watch directly to Asleep
without a conversation. None of this is implemented yet.

### 2.6 Home Automation

History: none yet.

Jack can act on a small, explicit allowlist of home-automation intents —
lights, fans, switched outlets, irrigation, and firing
already-configured scenes — against the real device inventory (Govee
Home, SmartLife/Tuya, Rachio; ecobee thermostats excluded for lack of API
access, Reolink excluded; Minoston dropped 2026-10-19). The devices
themselves are listed, with what Jack may control, in
[home-automation-device-list.csv](home-automation-device-list.csv). Full detail,
per-category bounds, and per-vendor bridge status live in
[home-automation-allowlist.md](home-automation-allowlist.md); explicitly
excluded from v1: smart locks (none installed) and any Reolink camera
control. Wired into `orchestrate.py` as a tool schema, 2026-10-18
(scenes deferred to a future update) — see
[Home-Automation Tool Schema](#46-home-automation-tool-schema) and
[Open Issues](#5-open-issues).

Two related but distinct capabilities are recognized and explicitly
deferred, not folded into the current allowlist: **Jack-authored,
vendor-executed automations** (e.g., "turn all lights off at midnight" —
Jack pushes a one-shot rule to a vendor's own scheduler) and
**Jack-sensed, Jack-executed automations** (e.g., "if you hear me call in
the dark, turn on a light" — requires a persistent background sense loop
independent of any conversation, and a real autonomy decision). See
[parrot-project-brief.md](parrot-project-brief.md#decisions-already-made-dont-re-litigate-these-without-new-information)
and [Open Issues](#5-open-issues).

### 2.7 Personalized Memory

History: none yet.

Jack remembers durable facts about household members (currently: Chip,
Kath, Liz — pre-seeded subsections, not auto-created), running jokes, and
stated home-automation preferences, across sessions, via a plain-markdown
memory file the model itself never writes directly. Full design in
[Memory Subsystem](#45-memory-subsystem) /
[captain-jack-memory-design.md](captain-jack-memory-design.md). Voice ID
is the *preferred* mechanism for resolving which household member is
speaking — working since 2026-10-21 for enrolled voices (Chip, Kath),
see [Speaker Recognition](#415-speaker-recognition-voice-id) and [Open
Issues](#5-open-issues) issue 1; explicit self-identification is the
fallback when a voice isn't recognized.

Appointment/reminder recall ("Jack remembers appointments he's been told
about and can be asked about later") is a related use case named in the
goals document but not scoped against the current memory allowlist, which
has no calendar/appointment category — see
[Open Issues](#5-open-issues).

### 2.8 Deferred and Speculative Scenarios

History: none yet.

Recorded for continuity but not committed, scoped, or designed:

- **Alexa flirtation easter egg**: Jack believes Alexa is another bird
  (even if told otherwise) and occasionally tries to strike up
  conversation/ask her out, during conversational lulls. Feasibility,
  implementation approach, and risk are explicitly un-discussed.
- **Community lecture demo**: a possible future demo where Jack delivers
  part of a lecture on the project to Chip's retirement-community group.
  Raises its own undiscussed questions — credential/network provisioning
  when the bird is used on an unfamiliar network, and whether Haiku-driven
  interaction is suited to a longer-form, less-interactive lecture delivery
  at all.

## 3. Hardware Architecture

Overall signal/control flow: the **Raspberry Pi 5** is the sole
"intelligence," running all orchestration, wake-word/STT/TTS, and
home-automation logic. Audio in and out both go through the **Seeed
reSpeaker XVF3800**, USB-attached to the Pi — the **speaker** is wired
directly to the XVF3800's own output (not a separate sound card), so its
onboard AEC has a reference signal to cancel the bird's own voice out of its
own mic input. The Pi drives all physical motion by sending a one-directional
serial stream to the **Arduino**, which owns the real-time servo-execution
loop for the head (pitch/roll/yaw) and beak servos — the Arduino has no
sensor input and no audio hardware in the new design. The **electret mics**
and **MY1690 audio player** from the original build are removed outright,
superseded by the XVF3800's onboard direction-of-arrival output and
Pi-side idle-audio playback, respectively.

Exact makes and models of every installed part are in
[parts-list.md](parts-list.md).

### 3.1 Raspberry Pi 5

History: none yet.

**Description**: single-board computer, the project's only compute/
"brain" hardware. **Status: on hand**, headless, accessed via SSH; this
Claude Code session runs directly on it (no separate dev machine / deploy
step).

**Intended function**: runs the entire software stack — wake-word spotting,
STT, the Haiku-based conversation orchestrator, memory file I/O,
home-automation tool calls, TTS, RMS beak-sync extraction, DoA reads, idle/
ambient audio playback, and the outbound serial link to the Arduino. See
[Section 4](#4-software-architecture) for the module breakdown.

**Interconnect**: USB to the reSpeaker XVF3800 (audio I/O + DoA); serial
(UART, framing locked down — see
[Pi-to-Arduino Serial Link](#413-pi-to-arduino-serial-link)) to the
Arduino; outbound network to the Anthropic API for each conversation turn.

### 3.2 Seeed reSpeaker XVF3800

History: [log.md#32-seeed-respeaker-xvf3800](log.md#32-seeed-respeaker-xvf3800).

**Description**: USB 4-mic array board built on the XMOS XVF3800 chip,
with onboard AEC, multi-beamforming, de-reverberation, direction-of-arrival,
and dynamic noise suppression. **Status: connected to the Pi via USB,
speaker wired to its output, and physically mounted inside the bird's
rebuilt electronics enclosure (2026-10-06)** — construction is complete,
so final AEC validation and speaker-ID accuracy testing, previously
waiting on the speaker-to-mic geometry settling, can now proceed for
real. Output headroom (previously limited to about −10dBFS before
clipping) is resolved via an external amp — see
[Open Issues](#5-open-issues) issue 26.

Verified directly against the connected board (ALSA `hw_params` on both
its playback and capture subdevices): the currently-flashed firmware
exposes a **fixed** format on both directions — `S16_LE`, 16kHz, 2
channels — not a negotiable range. Seeed also ships a 48kHz-oriented
firmware variant (aimed at Home Assistant use); reflashing to it is a
possible future option for higher output fidelity, not pursued now given
the board is already connected and working. See
[4.7](#47-text-to-speech-tts) for the resulting canonical Pi-side audio
format.

**Intended function**: captures conversational audio for STT, echo-cancels
the bird's own speech out of that input using its own played-back audio as
reference, exposes per-beam direction-of-arrival for head-turn cues
(`xvf_host AEC_AZIMUTH_VALUES`), and outputs all Pi-driven audio (TTS and
idle clips) through its own amplified output stage.

**Interconnect**: USB to the Pi 5 (audio + control); direct wired output to
the bird's speaker (its 5W-amp terminal or 3.5mm jack — not a separate sound
card). Onboard amp is reportedly mediocre; an external amp fed from its
output is a possible later addition if voice quality needs it.

### 3.3 Speaker

History: [log.md#33-speaker](log.md#33-speaker), [log.md#issue-26](log.md#issue-26).

**Description**: 40mm diameter, 4Ω, 5W speaker (the XVF3800 doesn't
ship with one). Its 5W rating matches the XVF3800's nominal 5W onboard
amp. Connected via an external amp fed from the XVF3800's 3.5mm jack
(bypassing the onboard amp's clipping, see [Open Issues](#5-open-issues)
issue 26): a PAM8302 (mono 2.5W, fixed 24 dB gain with an input trim pot)
on its own buck at 4.8V, fitted by 2026-11-29 after three TPA2012s failed
in a row, cause never found (see [log.md#issue-26](log.md#issue-26)). The
2026-11-18 to 2026-11-29 stopgap ran the speaker from the onboard amp (JST
connector) with `playback.py`'s `OUTPUT_GAIN_DB` at -10dB, the onboard
amp's clean limit. With the PAM8302's trim pot at about 3/4, the level
ladder (2026-11-29) clipped at -3 and 0dBFS and was clean at -6, so
`OUTPUT_GAIN_DB` is -6dB for now. Exact parts: [parts-list.md](parts-list.md).
Mounted inside the bird's rebuilt electronics enclosure as of 2026-10-06
— see [3.6](#36-physical-statue-and-perch).

**Intended function**: audio output for TTS and idle/ambient clips.

**Interconnect**: the audio the speaker plays **must originate from the
XVF3800's own output** — not from a separate sound card or audio source
(e.g. the removed MY1690) — or the XVF3800's AEC has no reference signal
to cancel against, defeating the reason it was chosen. Wired from the
XVF3800's 3.5mm jack through the external amp rather than its 2-pin JST
speaker terminals directly (plugging into the jack mutes the onboard
speaker output, so it's one path or the other, never both) — this keeps
the AEC reference (the XVF3800's own internal copy of what it outputs)
clean of the onboard amp's clipping (see
[3.2](#32-seeed-respeaker-xvf3800) and
[Open Issues](#5-open-issues) issue 26).

### 3.4 Arduino Servo Controller

History: [log.md#34-arduino-servo-controller](log.md#34-arduino-servo-controller).

**Description**: a new Arduino Uno, replacing the original build's board.
**Status: connected to the Pi, wired to all four servos, and driving them
correctly.** Resting/offset/range constants for all four axes are tuned
empirically against the real mechanism — see
[Arduino Firmware](#414-arduino-firmware). The old MY1690 + electret-mic
hardware has been removed (it lived on the original board, not this one)
— see [Removed and Legacy Hardware](#37-removed-and-legacy-hardware).
It shrinks to real-time servo execution only. The real-time PWM loop
itself deliberately stays on the Arduino rather than the Pi, so it stays
fast and isn't jittered by the Pi's scheduling/serial round-trip — but the
Arduino has **no autonomous behavior of its own**: it only ever does what
the most recent serial command told it to do. If the Pi is down, crashed,
or simply not sending anything, the Arduino does nothing and Jack goes
still — accepted behavior (see
[Open Issues](#5-open-issues) issue 7), not a gap to fix.

**Intended function**: parses incoming serial commands from the Pi and
drives the four servos accordingly — head pitch/roll/yaw and beak position
— as timed, eased motion (per
[Arduino-command-structure.md](archive/Arduino-command-structure-2026-10-10.md)) via an
Arduino easing library layered over the standard servo library. Gesture
sequences are composed on the Pi and sent down as a series of these same
primitive commands — the Arduino has no concept of a "gesture" as such;
see [Gesture Engine and Catalog](#412-gesture-engine-and-catalog).

**Interconnect**: one-directional serial from the Pi 5 (no upstream sensor
data anymore, unlike the original design). Command framing is locked down
— see [Pi-to-Arduino Serial Link](#413-pi-to-arduino-serial-link). Servo PWM
wiring is connected — see above.

The sketch itself has been written for servo-only duty; see
[Arduino Firmware](#414-arduino-firmware).

### 3.5 Servos (Head and Beak)

History: none yet.

**Description**: three 9G servos in the head (pitch, roll, yaw) and one 2G
servo for the lower beak. **Status: on hand**, part of the pre-existing
statue build.

**Intended function**: produce all physical expression — head orientation/
gesture motion and beak movement synced to whatever audio is currently
playing.

**Interconnect**: PWM, driven by the Arduino (20ms PWM period — commands
faster than that are lost, a hard lower bound on the Arduino's real-time
control loop rate; see [Open Issues](#5-open-issues) re: whether 20ms is
fast enough given easing math cost).

### 3.6 Physical Statue and Perch

History: [log.md#42-speech-to-text-stt](log.md#42-speech-to-text-stt) (servo noise and the isolation mount, 2026-10-14).

**Description**: life-size 3D-printed parrot on a tree-stump perch, with a
box base beneath housing all electronics. **Status: construction
complete (2026-10-06)** — the electronics enclosure was remade to fit
the full current hardware set; only head/beak articulation was added to
an originally-rigid design, and the statue may be further modified as
this project requires.

**Intended function**: the appliance's physical form factor and enclosure.

**Interconnect**: houses and physically mounts the Pi 5, Arduino, servos
and their power supply, the XVF3800, the external amp, and the
speaker — all now installed inside the rebuilt enclosure.

#### Bird-to-base isolation mount

**Status: designed, not built.** The bird is currently unbolted and
resting on a borrowed silicone mat as a stand-in.

**Why**: head-servo motion noise reaches the XVF3800 by conduction
through the bird into the electronics enclosure, which acts as a
sounding board. Airborne noise is negligible. Bolted, motion raised
the mic floor to about −32 dBFS and degraded STT and wake-word
detection. On a soft mat it measured about −55 dBFS, and recognition
with the head moving matched servos-off.

**Requirements**:
- No hard path between the bird and the electronics enclosure. No
  screw, bolt, or rigid part crosses the isolator.
- Nothing that touches the bird also touches the mic array or the
  enclosure near it. A mat lying over the array measured ~12dB worse
  than one kept clear of it.
- Wiring crossing the gap has a slack loop, never a taut run.
- Stable under the bird's own fastest head moves (excursions): no
  visible rocking or walking.
- Isolator sized for the load: about 1.5 kg (bird), or about 2.4 kg
  if the base is reprinted with ~0.9 kg (2 lb) of lead shot. The
  electronics base is under 0.5 kg, so the assembly is top-heavy.
  Spread the pads as wide as the footprint allows, and weight or fix
  the electronics base to its shelf if needed. The shot gave no noise
  benefit on the mat, but it lowers the centre of gravity and allows a
  softer mount.

**Design principle**: the isolator's own bounce frequency should be
well below the noise, which is mostly 150-300 Hz, so aim for about
30-50 Hz or lower. Soft elastomers only reach that when properly
loaded, at roughly 10-20% compression. Too hard a grade, or too large
a pad for the weight, stays stiff and passes the noise.

**Candidates**:
- **Glued pads (Chip's proposal)**: rounds of sheet material glued to
  the base, with the bird glued to the pads. No hard connection, and
  glue also resists tipping. Cost: harder to disassemble, though
  servos stay replaceable without disturbing the glued joints. Keep
  the glue layer thin, with no squeeze-out bridging a pad's edges.
  - Silicone sheet (e.g. a cut baking mat): the proven material
    class, but it only bonds with silicone RTV adhesive.
  - Closed-cell neoprene or EPDM sponge: bonds with contact cement.
  - Sorbothane, softest grade (30 Shore 00), small pads sized from
    the maker's load tables: predictable, creeps less than generic
    foam, often sold adhesive-backed. Expected roughly 0.4-0.6 kg per
    pad with 4 pads.
- **Screw-on isolators**: rubber mounts with a threaded stud or insert
  on each face, so neither screw crosses the rubber. Same isolation,
  and the bird stays removable. At this load, look at light-duty
  drone-gimbal damper balls or flight-controller mounts; industrial
  rubber bobbins are typically too stiff.

**Acceptance test**: before gluing anything, set the bird on loose
pads of the chosen material and run `tests/measure_servo_noise.py`. It
passes if the moving phases measure about as quiet as on the mat
(about −55 dBFS, against −32 bolted). Then confirm by voice with
`coordinator.py --port /dev/ttyUSB0 --save DIR` (head moving while listening - the default since 2026-10-21), using the
session15 script, and an Off Watch wake check.

**Status (2026-10-21)**: four loose Sorbothane 30 disks (1.5in
diameter, 0.25in thick, no lead shot) passed both steps: moving phases
-59.9/-56.5 dBFS median (Off/On Watch), and by voice (session22) a 32.7
dB speech margin, the same as the mat, with wake 4/4 and sleep 1/1 over
Off Watch motion. The disks are tacky all through (no peel-off backing),
so those results are already of the final, stuck-in-place mount; a
repeat measurement the same day agreed. **Placement (2026-10-21)**: the
bird sits at the *rear* of the enclosure top, not centered - centered,
it partly blocks the array's left-rear mic and skews direction readings
(see [4.9](#49-direction-of-arrival-doa-reader)). Some blockage remains.
Servo noise hasn't been re-measured at this position. History:
[log.md#42-speech-to-text-stt](log.md#42-speech-to-text-stt).

### 3.7 Removed and Legacy Hardware

History: [log.md#37-removed-and-legacy-hardware](log.md#37-removed-and-legacy-hardware).

Kept here for continuity with the original (pre-Pi) design, not part of the
current build:

- **MY1690 audio player** — SD-card-based stereo clip player. **Status:
  removed.** Superseded by Pi-side playback of local audio files through
  the XVF3800, using the same RMS-envelope extraction as live TTS (see
  [Idle and Ambient Audio Player](#410-idle-and-ambient-audio-player)).
- **Electret microphones** (2x, ADC input) — used for crude sound-direction
  triangulation on the original Arduino. **Status: removed.** Superseded by
  the XVF3800's onboard direction-of-arrival output, read directly by the
  Pi.

## 4. Software Architecture

Overall flow (once fully built): a wake word wakes the Pi from idle, local
STT transcribes speech, the conversation orchestrator injects persona +
memory context and calls the Haiku API (optionally invoking a home-
automation tool), the reply is split into a spoken portion and a memory
proposal, TTS renders the spoken portion, an RMS envelope extracted from
that audio stream drives beak position in real time, and head motion is
driven independently by DoA, text content, or gesture triggers — all
motion commands going out over one serial link to the Arduino. Today, only
the text-in/text-out core of the orchestrator and its memory read/write
loop are implemented; every audio- and motion-facing module below is
designed (to varying depth) but not yet built. The Arduino is wired and
validated ([3.4](#34-arduino-servo-controller)) and the XVF3800 is
USB-connected with the speaker wired ([3.2](#32-seeed-respeaker-xvf3800),
[3.3](#33-speaker)), so no module is waiting on hardware to start; only
final AEC and speaker-ID validation wait on mounting the board. How the
modules run together as one program — threads, what each owns, and one
full turn start to finish — is in
[Runtime Integration](#416-runtime-integration-end-to-end-turn).

### 4.1 Wake Word Spotter

History: [log.md#issue-16](log.md#issue-16), [log.md#41-wake-word-spotter](log.md#41-wake-word-spotter).

**Status: Implemented** (`wakeword.py`, 2026-10-11) and live-validated
cycling the full state machine by voice. Thresholds partially calibrated
against real household audio (2026-10-12) — see below.

**Description**: local, always-on keyword spotter running on the Pi,
using **openWakeWord** — open-source, no account/network dependency at
runtime, and already validated at low CPU cost on Pi-class hardware (a
single Pi 3 core runs 15-20 concurrent openWakeWord models in real
time). Per [Sleep-Mode State Machine](#411-sleep-mode-state-machine),
this same spotter (not Haiku) is what listens for the small fixed set of
mode-transition phrases while Jack isn't On Watch — it isn't limited to
just the wake phrase.

**Intended function**: detect the wake phrase **"Ahoy, Captain Jack"**
(chosen 2026-09-20) to start a session, transitioning Off Watch/Asleep →
On Watch. Also detects the separate go-to-sleep phrase **"Goodnight,
Jack"** (Off Watch → Asleep). Both are custom, non-standard multi-word
phrases with no pre-trained model available, so each needs its own model
trained on openWakeWord's synthetic-TTS-data pipeline (matching how its
own shipped models were trained) rather than hand-tuned matching; running
two custom models simultaneously is cheap given the per-model overhead
above.

**Confidence threshold methodology — decided 2026-09-23**: exact numeric
thresholds are deliberately *not* set here — neither model is trained
yet and there's no real household ambient-audio corpus to calibrate
against, so picking a number now would be deciding on paper, same
reasoning already applied to STT's model size and the TTS bake-off.
What's decided instead:
- **Per-phrase thresholds**, not one shared number — the wake and sleep
  phrases get independently trained models with their own score
  distributions.
- **Starting point**: openWakeWord's own documented default threshold of
  0.5 (its models score each 80ms audio frame 0-1), targeting its own
  commonly-cited bar of <5% false-reject rate and <0.5 false-accepts/hour
  — an externally-validated reference point, not invented for this
  project.
- **Wake phrase biased stricter**: test starting above the 0.5 default,
  loosening only if false-rejects prove annoying in practice. A false
  *accept* here means Jack activates unprompted — more disruptive for a
  household companion than a false *reject*, which just costs repeating
  the phrase. Matches the fail-closed posture already established
  elsewhere in the project (memory's fail-closed saves, no-guessing
  self-ID fallback — see [4.5](#45-memory-subsystem)/[Open
  Issues](#5-open-issues) issue 1).
- **Sleep phrase left at the vanilla default** — an unwanted "go quiet"
  is a softer failure than an unwanted wake, so there's less reason to
  bias it.
- **Calibration rides on groundwork already planned**, not a new task:
  collecting real positive utterances (household members, varied
  distance/noise) and real negative audio (TV, ambient conversation) to
  tune against happens as part of the wake-word testing already queued
  once the board can be exercised (see `CLAUDE.md`'s work list).

**Wake threshold calibrated, 2026-10-12**: a live `coordinator.py --save`
session covering close/soft/distant delivery and a second speaker (Kath,
from the kitchen) fired the wake phrase correctly all 5 times, scored
0.82–1.00 — comfortably clear of the 0.5 starting point even at the
weakest (soft+distant) attempt. A stretch of ordinary background
conversation, not directed at Jack, never crossed 0.5 either. On that
data, raised `WAKE_THRESHOLD` to 0.65 — still well under the weakest real
attempt, with more margin against false accepts, per the "bias stricter"
call above. `SLEEP_THRESHOLD`/`PATIENCE_FRAMES`/`COOLDOWN_S` left
unchanged — no real sleep-phrase data yet (next live session). Two
"garbled" results in that same session turned out to be STT accuracy on
quiet/distant speech, not wake-spotter misses — see
[4.2](#42-speech-to-text-stt), a separate concern. See
[log.md's 4.1 history](log.md#41-wake-word-spotter).

**Sleep threshold left unchanged, 2026-10-12**: a follow-up session
focused on "Goodnight, Jack" got 5 real attempts, 4 of which printed and
fired cleanly (0.91–1.00, well clear of 0.5); the one miss printed
nothing at all, meaning it scored under the 0.1 debug floor — too quiet
to register as speech-like to the model at all, not a near-miss on the
threshold itself. Lowering `SLEEP_THRESHOLD` wouldn't have caught that
one and risks false accepts for no real gain, so it stays at the vanilla
default, matching this section's own "sleep is a softer failure, less
reason to bias it" call. One attempt was said conversationally during On
Watch instead of as the fixed phrase ("Good night, Jack.", STT p=0.42,
lower than the session's other phrases) — correctly handled by Haiku's
own `MODE: NAP` tag, not this spotter, per
[4.11](#411-sleep-mode-state-machine); its lower STT confidence lines up
with the same soft-delivery pattern as the one missed spotter attempt.
See [log.md's 4.1 history](log.md#41-wake-word-spotter).

**Interfaces**: listens to the XVF3800's audio stream (already usable —
see [3.2](#32-seeed-respeaker-xvf3800)); on detecting the wake phrase,
signals the
[Conversation Orchestrator](#43-conversation-orchestrator) to start a
session and hands off to [STT](#42-speech-to-text-stt). On detecting the
sleep phrase, signals the
[Sleep-Mode State Machine](#411-sleep-mode-state-machine) directly — no
Haiku call involved.

### 4.2 Speech to Text (STT)

History: [log.md#issue-16](log.md#issue-16), [log.md#42-speech-to-text-stt](log.md#42-speech-to-text-stt).

**Status: Implemented** (2026-09-25) — `stt.py` (whisper.cpp via the
`pywhispercpp` binding, English-only `.en` models) and `listener.py`
(Silero VAD end-pointing). `tiny.en` is the default, now a settled choice
(2026-10-12): a real noisy-room recorded session (see
[log.md's 4.2 history](log.md#42-speech-to-text-stt)) showed tiny.en's
accuracy on par with base.en at 2-2.5x the speed, confirming the
provisional pick from the original quiet-room sample.

**Description**: local speech-to-text via **`whisper.cpp`** (Whisper).
tiny.en runs comfortably faster than real time on the Pi 5's CPU, base is
only borderline real-time even at 4 threads, and small already misses
real-time by roughly 2x, ruling it out outright. Utterances are segmented
before reaching whisper.cpp by **Silero VAD** (a small, fast local model,
run as a pre-pass rather than a whisper.cpp built-in) — real end-pointing
(record until speech actually ends) instead of push-to-talk or a fixed
recording window, and the standard mitigation for whisper.cpp's known
silence/noise hallucination failure mode. Deliberately **no local-LLM
cleanup stage** after transcription — considered and rejected: Haiku's
own turn already tolerates ordinary transcription noise as part of normal
language understanding, so a dedicated local corrector mostly duplicates
that at extra latency on CPU-only hardware, and the technique itself is
documented to risk paraphrasing away already-correct text except when the
underlying transcript's error rate is already high.

**Confidence/no-speech threshold methodology — decided 2026-09-23**: same
approach as the wake/sleep-phrase thresholds ([4.1](#41-wake-word-spotter)) —
mechanism and starting point decided now, specific numbers deliberately
deferred. Mechanism is whisper.cpp-native, no custom code needed: its
`whisper_full_params` already exposes `no_speech_thold` (silence
probability, reference default 0.6), `logprob_thold` (decode confidence,
default -1.0), and `entropy_thold` (repetition/hallucination-loop
detector, default 2.4) — OpenAI's own reference defaults, not invented
for this project. Numbers aren't set yet — real household audio now
exists (above), but hasn't been used to calibrate these three yet,
distinct from `stt.py`'s own Python-side `PROB_FLOOR`/repetition rules
below (which have had a first real-audio pass, 2026-10-12).

This is a second, distinct layer from Silero VAD, not redundant with it:
VAD decides *when to record at all*, cheaply, before whisper.cpp ever
runs; these three thresholds catch what slips past VAD post-transcription
— a noise burst energetic enough to trigger VAD but not actual words, or
genuinely garbled speech.

Same asymmetric bias as [4.1](#41-wake-word-spotter), same direction:
start from the reference defaults and bias stricter (more willing to
discard/ask-again) rather than looser, since trusting a garbled/
hallucinated transcript and sending it to Haiku as real speech wastes an
API call and produces an immersion-breaking non-sequitur reply — worse
than a false reject, which only costs a repeat.

One STT-specific implication beyond the number itself: unlike a
wake-word false reject (invisible — the household member just tries the
phrase again), silently dropping a low-confidence segment mid-conversation
(On Watch) would read as Jack being broken, not as "didn't hear that." The
reject path needs an explicit, in-character prompt (e.g., "Arr, didn't
catch that over the wind — say again?") rather than silence — the same
kind of canned-response pattern already used for idle/Asleep clips.

Calibration rides on the same real-audio testing already queued for
wake-word groundwork (see `CLAUDE.md`'s work list), not a separate task.

**Window sizing**: whisper.cpp normally encodes a fixed 30-second
window however short the utterance, which dominates its cost. `stt.py`
sizes the window (`audio_ctx`) to each utterance instead — currently
twice its length, minimum about 5 seconds — cutting tiny.en's time on a
5-second clip from 2.0s to about 0.65s. Windows cut too tight cost
accuracy, so the ratio is a starting point to tune.

**Non-speech rejection in practice**: whisper.cpp labels much non-speech
audio with bracketed or parenthesized annotations (`[BLANK_AUDIO]`,
`(water spraying)`) rather than leaving it empty; `stt.py` strips those
and rejects anything with no words left. Real room noise and white noise
are both rejected this way. Known gap: fed pure digital silence, tiny.en
outputs "you" (a classic Whisper hallucination) and none of the three
thresholds catch it. The live mic never produces digital silence, so
this is left alone for now; if stock phrases show up in real use, a
small blocklist of Whisper's known hallucinations is the standard fix.

**Retries and repetition — decided 2026-09-25, from live use**: no
temperature-fallback retries (each retry is a full decode; live, they
turned a 2-second utterance into 20 seconds), and the transcript is
capped at about 6 tokens per second of audio. A transcript that repeats
itself is rejected: a 2+-word phrase three times, or a 3+-word phrase
twice, but (fixed 2026-10-12, see log.md) only when the repeats are
adjacent (within a few words of each other) — true loops repeat
back-to-back, but a long, legitimate utterance can innocently reuse a
short phrase once, far apart, and shouldn't be rejected for it. A third
rule (added 2026-10-12) catches a single word repeated 4+ times
back-to-back with no gap at all — the 2/3-word rules can't fire on fewer
than 6 words, so a short hallucinated "No? No? No? No? No?" (5 words)
slipped past both; the zero-gap requirement (stricter than the other two
rules' few-word tolerance) keeps it from catching ordinary long
sentences where a common word like "the" legitimately recurs every few
words. That catches retry loops, Whisper's habit of filling gibberish
with an echoed guess ("Are you a wick, Jack? Are you a wick,"), and
rapid single-word hallucination storms.

**A fresh Model per utterance — fixed 2026-10-12**: `STT` builds a new
`pywhispercpp.model.Model` for every `transcribe()` call rather than
reusing one for the process's whole life. A reused Model's decode drifts
across calls (`no_context=True` only disables *text* context carryover,
not whatever else whisper.cpp's native buffers carry between decodes) —
found live as the real cause of "frequently repeated and garbled" text:
the same phrase came back as different, sometimes wrong, text on
different attempts within one long-running session. A fresh Model costs
about 0.08-0.1s to construct (either model size, Pi 5), trivial against
decode time. See log.md's 4.2 history for the full diagnosis.

**The household-names prompt can itself trigger a repeat-loop — found
and fixed 2026-10-12**: the names-spelling hint passed as whisper.cpp's
`initial_prompt` (below) measurably raises confidence on ordinary
speech, but on some short utterances pushes the decoder into a genuine
repeat-loop hallucination instead — reproduced live, deterministically,
and confirmed it's any non-empty prompt (not specific wording) that
triggers it, on audio that decodes perfectly cleanly with no prompt at
all. Rather than drop the prompt (losing its benefit on the common
case), `STT.transcribe()` retries once without it specifically when the
first attempt is rejected as a repetition loop — another fresh Model,
same trivial cost, paid only on an already-rejected utterance. See
log.md's 4.2 history.

**Gibberish — decided 2026-09-25**: Whisper turns mumbles into plausible
words, and its average token probability doesn't separate them from
speech (gibberish scored 0.55 and 0.69; clear speech 0.60–0.80 with the
names hint). So three layers: the repetition rule above; a confidence
floor (starting at 0.3) for the extreme cases ("P" at 0.02); and a line
in `identity.md` telling Jack that a line which doesn't make sense may be
garbled and he should ask again. On the recorded runs, the two local
filters rejected all three gibberish samples and none of Chip's ten real
utterances. The `identity.md` line had no visible effect on its own:
without a signal, Haiku can't tell garbled text from an odd sentence.
Passing low-confidence lines to Haiku marked as unclear is a candidate
follow-up. Numbers are starting points, per the usual methodology.
**Name spelling**: Whisper spells unfamiliar names phonetically
("Kath's" came out "Cat's"). The Coordinator passes Whisper a spelling
hint naming the household members from `memory.md`, which fixes that
and also raises Whisper's confidence on ordinary speech. Nautical words
still slip ("bilges" came out "buildges"); adding a few to the hint is
an easy later tweak.

**Intended function**: transcribe household speech to text for the
orchestrator during an On Watch session.

**Interfaces**: reads VAD-segmented audio from the XVF3800 (via the Pi —
already usable, see [3.2](#32-seeed-respeaker-xvf3800)); outputs
transcribed text to the
[Conversation Orchestrator](#43-conversation-orchestrator).

### 4.3 Conversation Orchestrator

History: [log.md#43-conversation-orchestrator](log.md#43-conversation-orchestrator).

**Status: Implemented** — `orchestrate.py`'s `take_turn()`, called by
the text CLI, and `stream_turn()` (2026-10-12), called by the voice
Coordinator (`coordinator.py`) instead.

**Description**: the central Python loop tying persona, memory, and the
Haiku API together. Currently a text CLI (`input()`/`print()`); live-tested
end to end against the real Anthropic API.

**Intended function**: each turn, load
[the persona/identity prompt](#44-persona-and-identity-prompt) and
[memory](#45-memory-subsystem) into the system prompt, send the growing
conversation history to Haiku (`claude-haiku-4-5`), split the model's
trailing `MEMORY:` line from the spoken reply, validate/save any proposed
memory fact (see [Memory Subsystem](#45-memory-subsystem)), and return the
spoken reply for output.

**Streamed replies (2026-10-12)**: `stream_turn()` is the same turn, but
calls the Messages API's streaming endpoint and speaks the reply
sentence by sentence as its text arrives, via a new `SpeechStreamer`
(incremental version of [TTS](#47-text-to-speech-tts)'s own
`split_sentences()`), instead of waiting for Haiku to finish the whole
reply - including the trailing `MODE:`/`MEMORY:` lines - before any of
it can be spoken. `SpeechStreamer` stops at the first line that starts
like a tag (`MODE:`, `MEMORY:`, or a ` ``` ` fence around one) - so no
tag text can ever reach TTS, without needing to wait for the tags
themselves to fully arrive first - and treats any other line break as
ordinary whitespace, since Haiku does sometimes split a spoken reply
into paragraphs.
`take_turn()` is unchanged and still used by the text CLI, where there's
no TTS to feed incrementally; both share the same tag-parsing/memory-
saving tail (`_finish_turn()`). See [4.16](#416-runtime-integration-end-to-end-turn)
build step 5 for the latency rationale.

**Interfaces**: reads `memory/identity.md` and the live `~/jack-data/memory.md` directly
(file I/O lives in orchestration code by design, never delegated to the
model as an autonomous tool call); calls the Anthropic Messages API; will
eventually also call the
[home-automation tool schema](#46-home-automation-tool-schema) mid-turn -
that wiring doesn't exist yet. In the full program its per-turn logic
is called by the Coordinator thread (see
[4.16](#416-runtime-integration-end-to-end-turn)).

### 4.4 Persona and Identity Prompt

History: [log.md#issue-2](log.md#issue-2), [log.md#44-persona-and-identity-prompt](log.md#44-persona-and-identity-prompt).

**Status: Implemented, including the full persona design** —
`memory/identity.md`'s `## Persona` section, encoding the backstory,
pirate speech style, deference protocol, and conversational-intensity
fade from [Use Case 2.2](#22-persona-captain-jack-the-parrot)/
[2.1](#21-companionable-conversation). Written as concrete traits + a
handful of example lines rather than narrative prose, on the theory that a
small model like Haiku follows short, concrete instructions more reliably
than it "acts out" backstory lore. Untested against the live API; treated
as a first baseline to iterate on, not a final version.

**Description**: a short, human-edited boot document establishing Jack as
a light, humorous, household-wide social companion, his backstory and
in-character voice, his action boundary (home-automation allowlist only,
no open-ended tool access), the no-voice-ID trust stance, and the exact
`MEMORY:` proposal format/tag rules.

**Intended function**: injected verbatim as (the first part of) the system
prompt every turn, establishing tone and hard behavioral rules.

**Interfaces**: read by the [Conversation Orchestrator](#43-conversation-orchestrator)
every turn.

**Persona portability** (rule restated 2026-10-18): **everything Haiku is
told about the character lives in `identity.md`.** `orchestrate.py`
treats it as an opaque file it reads and injects verbatim
(`load_system_prompt()`); code-generated prompt text (e.g. `home.py`'s
"Devices you control" section) states mechanisms only - what to do, never
how Jack sounds - and any in-character examples for it go in
`identity.md` instead (the tool lead-in lines, moved there 2026-10-18
after first being written into `home.py`). Nothing in the `memory.md`
schema is Captain-Jack-specific either.

A persona swap is therefore replacing `identity.md` **plus** the
persona's non-prompt assets, which by nature live elsewhere:
- `coordinator.py`'s `DIDNT_CATCH` - the one spoken line that bypasses
  Haiku (said when STT rejects an utterance);
- the idle/ambient clips in `wavFiles/` and their `manifest.yaml`
  (spec 4.10);
- the filler squawks in `wavFiles/fillers/`;
- the TTS voice (`tts.py`, `am_santa`, spec 4.7);
- the gesture catalog (`gesture-catalog.yaml`, spec 4.12).

Cosmetic only: `orchestrate.py`/`coordinator.py` print "Captain Jack"/
"Jack:" labels, and `tts.py`'s audition lines are pirate test phrases
- neither affects behavior.

### 4.5 Memory Subsystem

History: [log.md#45-memory-subsystem](log.md#45-memory-subsystem).

**Status: Implemented** — `memory/memory.md` +
[captain-jack-memory-design.md](captain-jack-memory-design.md) + the
save/parse logic in `orchestrate.py`.

**Where it lives** (2026-11-09): Jack's live memory is
`~/jack-data/memory.md`, outside the repo (`datadir.py`; `JACK_DATA`
overrides), so a pull or a second checkout never touches it. It is seeded
once from the repo's `memory/memory.md`, which stays as the template, and
never overwritten after. `identity.md` stays in the repo (it's edited
like code and arrives by pull). Each save is atomic (temp file, fsync,
rename), so a power cut leaves the old file or the new one, never a
truncated one. `--scratch-memory` copies the repo template, not the live
file. Speaker-ID voiceprints moved alongside, to `~/jack-data/voiceprints/`.
Backups: daily snapshots on the Pi, pulled to Chip's desktop - see
section 4.17, "Backups".

**Description**: a deliberately simple, tag-based, plain-markdown memory
store — an identity/boot doc plus one running facts file, no daily notes,
frontmatter, or wikilinks (unlike the fuller `ai-memory-vault` pattern used
by the separate Jarvis project). Exactly four allowed tags:
`household:<Name>`, `joke`, `automation`, `home`; anything else is
discarded. Household facts can only be filed under a name with a
pre-existing `###` heading — Jack can never mint a new household member
himself. Each household subsection may also carry
leading `- gender: ...` and `- honorific: ...` lines — hand-set only,
same as the heading itself, never proposed or inferred by the model, and
independent of each other (honorific is not derived from gender); see
[Open Issues](#5-open-issues) issue 3.

**Intended function**: let Jack recall durable per-person facts, running
jokes, and stated automation preferences across sessions, without giving a
lightweight model (Haiku) autonomous file-write authority — the model
*proposes* a tagged fact in its reply; orchestration code deterministically
validates (regex match against the allowlist, case-insensitive substring
dedup, known-household-name check) and appends it, or discards it,
fail-closed on anything malformed or unrecognized.

**Interfaces**: read in full by the
[Conversation Orchestrator](#43-conversation-orchestrator) every turn and
injected into the system prompt; written only by orchestration code
(`save_memory` in `orchestrate.py`), never by the model directly.

Confirmed via live testing: tag parsing, allowlist enforcement, and dedup
all work correctly against the real API; the *decision* to propose a save
is itself non-deterministic model behavior (an identical automation-
preference statement got `NONE` once and a correct tag on retry) — accepted
as normal model variance, not a bug.

The `home` tag covers the durable-location
half of [Use Case 2.3](#23-environmental-and-self-awareness). Still doesn't
cover "current location" (deferred — see
[Possible Future Enhancements](#6-possible-future-enhancements)) or
appointment/calendar facts called for by
[Use Case 2.7](#27-personalized-memory) — see [Open Issues](#5-open-issues).

### 4.6 Home-Automation Tool Schema

History: [log.md#46-home-automation-tool-schema](log.md#46-home-automation-tool-schema).

**Status: Implemented, 2026-10-18** (`home.py`, `vendors.py`) - tested
offline (`tests/test_home_tools.py`); first live control confirmed the
same day via the text CLI, Chip watching: plain switch (Office Light),
dimmer (Pendant Lights 20/100/66%/off), fan speed (Office Fan 1/4/2/off)
and Govee color + brightness (Office Strip Lights red, blue at 30%,
white), and irrigation (Courtyard started for 3 minutes, stopped by
voice at 2), and the fountain pump's ask-first rule (held, asked about
water, "No" left it off).

**Description**: the fixed, small tool schema Haiku uses to request
home-automation actions, scoped exactly to
[home-automation-allowlist.md](home-automation-allowlist.md) and the
devices marked `Jack controls = yes` in
[home-automation-device-list.csv](home-automation-device-list.csv).
Six tools: `set_power`, `set_brightness`, `set_color`, `set_fan_speed`,
`water_zone`, `stop_watering`. Each takes device names from an enum
built from the CSV; which tools a device appears in follows its `Type`
(what it controls - dimmer, rope light, fan, pump, irrigation valve,
etc.). Thermostats are excluded (no ecobee API access, see the
allowlist); scenes are deferred to a future update (Chip, 2026-10-18 -
little used in the house; see section 6).

**Intended function**: same enforcement pattern as memory - Haiku
proposes, code decides. `Home.run_tool()` refuses (with a reason Haiku
can relay, and no vendor call) any unknown device, action the device's
Type doesn't allow, or out-of-range value; irrigation is capped at
`MAX_ZONE_MINUTES` (5, Chip 2026-10-18) and the duration is enforced by the
Rachio controller itself, with one watering run per turn (a second call
is refused - it would only restart or replace the first). The fountain pump switches off freely but on
only in the turn right after Jack asked whether it has water in it: the
first request is held and Haiku told to ask; code enforces the turn
order, Haiku judges whether the answer was yes. A group request ("all
the courtyard lights") is one call listing each device, run in
parallel; each device gets its own result line, and a failure is
reported as one (Jack is told not to claim success before the result).
The device list also goes into the system prompt ("Devices you
control"), so Haiku knows names, types and locations.

**Interfaces**: called mid-turn by the
[Conversation Orchestrator](#43-conversation-orchestrator)
(`take_turn()`/`stream_turn()` with `home=`): Haiku -> tool_use ->
`run_tool()` -> tool_result -> Haiku, up to `MAX_TOOL_ROUNDS` (4) per
turn; text before a tool call is spoken right away
(`SpeechStreamer.flush()`). Vendor calls (`vendors.py`, stdlib HTTP):
Govee Platform API, Tuya IoT Platform OpenAPI (Smart Life, signed
requests), Rachio public API. Vendor ids are looked up by name on first
use, so starting Jack never depends on a vendor's cloud being up -
and warmed in a background thread at startup (`Home.warm_up()`), so the
first command doesn't wait on them either. Keys
from the environment (`GOVEE_API_KEY`, `RACHIO_API_KEY`,
`TUYA_ACCESS_ID`/`TUYA_ACCESS_SECRET`). `coordinator.py`/
`orchestrate.py` take `--no-home` to leave the tools out.
`list_devices.py` is a read-only listing of what each vendor sees.

### 4.7 Text to Speech (TTS)

History: [log.md#issue-16](log.md#issue-16), [log.md#47-text-to-speech-tts](log.md#47-text-to-speech-tts).

**Status: Implemented with `kokoro-pi`** (2026-09-25) — `tts.py`, voice
`am_santa`, Chip's pick by ear from an 8-voice audition (runners-up
`bm_george`, `am_michael`; `tts.py --audition` reruns it). Synthesizes at
about 0.37× real time on the Pi 5. The bake-off against Supertonic-3
hasn't run; `kokoro-pi` is in place and sounds good, so the bake-off is
now optional rather than a blocker. [Open Issues](#5-open-issues) issue
26's output headroom is now resolved, so nothing blocks running the
bake-off if Chip still wants the comparison.

**Description**: local TTS rendering Jack's spoken reply to audio.
Candidates narrowed to two, both local/offline/no-API-key, comparably
small (Kokoro-82M vs. Supertonic-3's 99M params): **`kokoro-pi`** (a
Raspberry-Pi-optimized build of Kokoro — the same engine
[jaredrhod/backtalk](https://github.com/jaredrhod/backtalk) uses for
Jarvis, independently validated elsewhere as the best available choice
for genuinely local/edge deployment, not chosen just because Jarvis uses
it) and **Supertonic-3** (ONNX-native, competitive-or-faster than Kokoro
in CPU benchmarks, but without a confirmed Pi/ARM-specific benchmark the
way `kokoro-pi` has one). Final choice deferred to an empirical bake-off
on the real Pi rather than decided on paper — see [Open
Issues](#5-open-issues) issue 16. A clearly higher-quality option,
Chatterbox (MIT, beats ElevenLabs in blind preference tests), was
considered and set aside for now: at 0.5B params and built for GPU
inference, with no Pi-optimized port available, it doesn't fit this
project's CPU-only hardware today.

**Output format — decided 2026-09-23**: 16kHz, 16-bit signed PCM
(`S16_LE`), 2 channels (mono content duplicated across both) — the
connected XVF3800 board has a fixed, non-negotiable playback format at
exactly that spec (verified via ALSA `hw_params`, see
[3.2](#32-seeed-respeaker-xvf3800)), not a range to choose within.
Neither TTS candidate outputs this natively (Kokoro-82M: 24kHz;
Supertonic-3: 44.1kHz), so both need a resample-down step regardless of
which wins the bake-off — this isn't itself a factor in that decision.
The same canonical format applies to
[idle/ambient clips](#410-idle-and-ambient-audio-player), so
[beak-sync](#48-beak-sync-rms-envelope-extraction) has one uniform PCM
stream to process regardless of source.

Storage and processing (idle clips, beak-sync's RMS extraction, and TTS
engine output) stay **mono** throughout — the 2-channel requirement above
is purely this board's USB-audio-interface quirk, not real stereo
content (Jack has one physical speaker, see [3.3](#33-speaker)), so
duplication to 2 channels happens as a single shared step at the point
of writing to the ALSA device, not baked into stored assets or done
per-source.

**Intended function**: convert the orchestrator's spoken-text output to an
audio stream for playback through the XVF3800/speaker, feeding both the
listener and the [beak-sync](#48-beak-sync-rms-envelope-extraction) module.

**Interfaces**: consumes text from the
[Conversation Orchestrator](#43-conversation-orchestrator); outputs an
audio stream to the XVF3800 output path and to
[Beak-Sync](#48-beak-sync-rms-envelope-extraction).

### 4.8 Beak-Sync (RMS Envelope Extraction)

History: [log.md#48-beak-sync-rms-envelope-extraction](log.md#48-beak-sync-rms-envelope-extraction).

**Status: Implemented (build step 6), 2026-10-06** — `playback.py` +
`serial_link.py`; automatic correctness tests pass
(`tests/test_beak_sync.py`). Watched live against
`wavFiles/AlignmentTone.wav`: all 8 tone/silence cycles look
well-synced by eye, including the first, after the two experiments from
the first watch (see **First-cycle late start** below). Frame-matched
video measurement confirmed a consistent ~30ms response lag on every
cycle and `ALIGNMENT_FUDGE_S` is now set accordingly (see
**`ALIGNMENT_FUDGE_S` measured** below). The envelope mapping's release
time constant, initially a secondary lower-confidence open question
from that same measurement, was confirmed against real conversational
speech once beak-sync was wired into the live loop (step 7, see
**Tunable defaults** below) — `BEAK_RELEASE_S` stands as shipped.

**Description**: real-time RMS amplitude envelope extraction from whatever
audio is currently playing — idle clip or live TTS — at 50Hz (one
beak-sync update per 20ms output block, the top of the spec's 30-50Hz
range, falling out for free from Playback's existing block size),
replacing the MY1690's old dual-channel pre-encoded beak-track trick with
one code path for both cases. Operates on the canonical 16kHz/16-bit PCM
stream established in [TTS](#47-text-to-speech-tts) — both sources are
normalized to that one format before playback, so this module never
needs source-specific handling: Playback's audio callback computes the
envelope from whatever it's actually writing to the device, with no
notion of where that audio came from.

**Intended function**: produce a live beak-position value from audio
amplitude and stream it to the Arduino as `b<BB>` commands (nominal
0–48, 0 = open / 48 = closed — rest is closed — see
[4.13](#413-pi-to-arduino-serial-link)). Each 20ms block's dBFS level
feeds a one-pole attack/release envelope follower (fast attack, ~20ms,
so the beak opens promptly; slower release, ~100ms, so it doesn't
stutter between syllables — starting time constants, not measured, see
**Tunable defaults** below), then linearly maps the smoothed envelope
between a floor (beak fully closed) and a ceiling (fully open) dBFS
value, clamped outside that range. All beak smoothing happens here, as
part of extracting the envelope itself — not as a separate easing step
on either side (see [Open Issues](#5-open-issues) issue 8). The Arduino
applies the `b` value it receives directly to PWM, no interpolation; see
[Arduino Firmware](#414-arduino-firmware).

**Only while audio plays** (2026-11-13): Playback's stream runs nonstop,
silent between clips. Beak-sync sends a value only from a clip's first
block until its envelope has closed again, then stops until the next
clip. That leaves the beak free for gestures between clips. Sending
"closed" every 20ms through silence used to override every gesture's
beak move within a block - the Asleep clack (log.md 4.8).

**Output-latency delay**: because the envelope is computed as a block is
handed to the output device, not when that block's sound actually
leaves the speaker, the beak command carries the block's `dac_time`
(Playback's stream clock, already computed for other purposes — see
[4.16](#416-runtime-integration-end-to-end-turn)) and is held by the
Serial writer until that time arrives, rather than sent immediately —
this falls out of data Playback already has, rather than needing a
separate calibration pass of its own. A small additional fixed
correction (`ALIGNMENT_FUDGE_S` in `serial_link.py`, covering serial
transmission and servo mechanical response) is layered on top.

**`ALIGNMENT_FUDGE_S` measured, 2026-10-06 — `0.03` (30ms)**: Chip
filmed `wavFiles/AlignmentTone.wav` playing through `playback.py --beak`
at 30fps and matched frames against the audio waveform. Cross-checked
against the file's own precisely-measured tone-on/off timing (each rep
turns on at +106ms and off at +608ms, not the nominal 0/500ms — found
by threshold-crossing the RMS at 2ms resolution) rather than trusting
eyeballed timestamps alone. With `ALIGNMENT_FUDGE_S` still at its
assumed-near-zero default, the beak visibly started moving about one
video frame (~30ms) *after* the sound it was responding to, on both the
opening and closing edge — not sent too early or too late in the
direction originally guessed, but consistently late by about that much.
Once that delay is subtracted, the shape of the opening ramp (barely
started at +33ms, essentially fully open by +100ms) is a reasonable
match for the existing 20ms attack time constant, so that constant
isn't suspected of needing a change. Updated `ALIGNMENT_FUDGE_S` from
`0.0` to `0.03` accordingly.

**First-cycle late start — found and visually fixed 2026-10-06, not
root-caused**: in the first live run, the first tone/silence cycle
after the Arduino boots started late (the beak opened after the tone
had already started, then closed on time) — the remaining cycles were
well-synced. Repeatable across multiple runs that day, so not random
scheduling jitter. Ruled out: (a) a Python-side timing bug — a
controlled run through the identical code path, logging the delay
between Playback queuing a value and the Serial writer actually sending
it, showed the *same* ~100-125ms latency on the very first command as on
every later one, no anomaly; (b) servo stiction from sitting idle — the
beak was already moving seconds earlier, finishing the boot self-test,
not cold. Likely cause, per Chip's suggestion: something specific to the
very first command actually reaching the Arduino over serial —
`ServoControl.ino`'s `parseInt()` waits up to its 5ms timeout for a
terminating character after a bare `b<BB>` (nothing follows it on the
wire), and a first-call quirk in that path isn't ruled out. Two cheap
experiments applied together in `serial_link.py`, not isolated: widened
`ARDUINO_BOOT_DELAY_S` (3.5s → 5.0s, more settle time after reset) and
added `WARMUP_CMD` (`t100`, sent once right after boot — stages a move
duration without triggering or touching the beak, so it's invisible if
it does nothing, but gives the parser one full cycle to settle before a
command that needs to look right). **Re-watched after both changes**: all
8 cycles, including the first, now look evenly timed by eye — visually
fixed, and confirmed by the frame-matched video measurement too (see
**`ALIGNMENT_FUDGE_S` measured** above): the video Chip analyzed shows
the same consistent ~30ms lag on *every* one of the 8 cycles, first
included, with no cycle standing out as different from the rest. Still
not root-caused (don't know which of the two experiments mattered, or
whether it was really the suspected `parseInt()` quirk at all) — but no
longer a live concern for this clip, since the behavior that prompted
the question is gone.

**Tunable defaults** (`playback.py`): envelope floor −40dBFS (rest
closed), ceiling −15dBFS (fully open), attack time constant 20ms (see
above — the alignment-tone measurement is consistent with this one),
release 100ms. Picked from general reasoning about typical speech RMS
levels and a natural-looking mouth-flap rhythm, not derived from real
recordings at first. A test tone's single on/off edge had suggested the
closing edge might look faster by eye than 100ms predicts, but Chip
flagged that reading as harder to judge from the waveform than the
opening edge, so it was deliberately left unconfirmed rather than
applied — release's whole purpose is avoiding a stutter between
syllables in continuous speech, not a single on/off edge, so the real
test was always real conversational speech once beak-sync reached the
live loop (step 7). **Confirmed, 2026-10-07**: watched
`playback.py wavFiles/BilgePumpForAnger.wav --beak` (a clean, dry
`kokoro-pi/am_santa` clip, the same voice/engine Jack speaks with) —
"looks about right, closing does not seem too early." `BEAK_RELEASE_S`
stands as shipped; floor/ceiling/attack remain informal defaults, not
yet separately stress-tested against real speech.

**Interfaces**: reads the live audio stream from
[TTS](#47-text-to-speech-tts) or the
[idle/ambient player](#410-idle-and-ambient-audio-player) — in practice,
whatever `playback.py`'s `Playback` is currently writing to the device,
regardless of source; writes `b` commands to the
[Pi-to-Arduino Serial Link](#413-pi-to-arduino-serial-link) via
`serial_link.py`'s `SerialWriter` (a small bounded FIFO delay line,
oldest-sent-first, dropping only the oldest if it ever backs up past
capacity — see [4.16](#416-runtime-integration-end-to-end-turn)(f)).

### 4.9 Direction of Arrival (DoA) Reader

History: [log.md#49-direction-of-arrival-doa-reader](log.md#49-direction-of-arrival-doa-reader).

**Status: Reader built, calibrated and wired in (2026-10-21)** - Jack
turns toward each utterance's speaker. Not yet watched live.

**Description**: Pi-side code reading direction from the XVF3800 with
USB vendor control requests on endpoint 0 (`doa.py`; parameter ids from
Seeed's `python_control/respeaker_get_doa.py`, which stands in for
`xvf_host`): `DOA_VALUE` (one azimuth in degrees plus a speech-detected
flag) and `AEC_AZIMUTH_VALUES` (four per-beam azimuths). Reading needs
no driver and doesn't touch the audio streams; it does need the udev
rule in `doa.py`'s docstring for non-root access. The board holds its
last value while nobody's talking, Jack's own speech included, and
swings round to a new direction over ~1-2s rather than jumping.

**Calibration (measured 2026-10-21)**: with the bird at the rear of the
enclosure (centered, it partly blocks the array's left-rear mic and
skews every reading), `DOA_VALUE` puts Jack's front at board 84°,
matching the layout's 90°, with the angle increasing toward Jack's
right. Settled readings tell left from right 87-100% of the time
(median error 17°). Behind reads as left or front. The reading lags a
new talker by 2-6s. Beam 2 of `AEC_AZIMUTH_VALUES` is worse and isn't
used. Good enough for the squawk cock's left/right and a once-per-
utterance turn; not for continuous yaw tracking.

**Recalibrated 2026-11-08**: the XVF3800 now sits in its own closed box
inside the electronics enclosure, modeled on Seeed's case (3mm walls and
back cover, foam mic rings compressed ~0.5mm against the top face, quilt
batting front and back). Walk-around: front at board 180 (median error
4°), angle increasing toward Jack's right; settled positions repeat lap to
lap within about 3-17°, and front-left/left are now distinct (~135/~98);
left/right correct 82-100%. The board (USB to the rear) hasn't moved in
any enclosure, and three runs since the 2026-11-07 rebuild all fit
180-194, so `JACK_FRONT_DEG` = 180; the October 84 is the outlier, cause
unknown. Right-side talkers still sometimes read briefly as left before
settling, likely a reflection off the nearer wall on the bird's left.
The batting insulates the board, so its temperature needs watching
(docs/log.md 4.9).

**Once-per-utterance turn - built 2026-10-21** (instead of the
continuous tracking below, which the board's reading can't support):
`doa.py`'s `DoaTracker` polls at 10Hz; when an utterance ends, it
reports Jack's angle to the speaker as the direction the board held
longest while they spoke (speech-flagged readings from the second half
of the utterance - before that the board can still be on the previous
talker or the person's old spot - skipping the last 0.5s, grouped in 15° bins, the biggest holding at least 40% of
at least 5), or nothing - including when the board is still where
Jack's own sound (squawk, reply, beep) left it, so it never heard them.
Whether his sound moved it is checked each time the mic reopens (after
the squawk, after the reply): the board's value then against where the
person was last heard. Every value his sound moved it to since their last
line is refused - his own sound reads at a different angle each time
(reflections). If it didn't move, the reading is still that person and
is trusted, so someone talking from one spot keeps getting turned toward. Revised
2026-10-21 after the first two live runs, and 2026-11-08 after sessions
24 and 25 (log.md 4.9). With `--save`, `doa_stream.csv` logs every reading all
session, with each mic reopen and each utterance's answer, and
`tests/doa_replay.py` replays it through the current rules. `coordinator.py` then calls `Motion.turn_toward()`,
which moves the baseline yaw that way (capped at 50°, one 600ms move -
the squawk's lead-in silence) so every later gesture plays facing them,
and the squawk cocks toward them when they're 20° or more to his left
(the catalog cocks right otherwise). An unsure direction leaves the head
where it is; leaving On Watch faces front again. All starting values,
to judge by eye. `--no-doa` turns it off; it needs `--port`.

**Early turn - built 2026-11-08** (Chip: "a live animal turns when they
hear a sound"). Once the Listener hears an utterance start, `DoaTracker`
watches for the board to move off where it was when the mic reopened and
hold one direction (5 speech-flagged readings, 0.5s, within 15° of each
other), unless that's where Jack's own sound left it; the first time it
does, `coordinator.py` turns the head that way at once, by at most 50°
per move (a 100° swing mid-line measurably hurt STT; 30-50° didn't), and
not at all if he already faces within 15° of it. Once per line; Jack's
own sound disarms it. When the line ends, the end-of-line direction
above finishes or corrects the turn during the squawk, and the squawk
cocks toward the early direction if the end-of-line one is unsure.
Replayed on session25: early turns 8 of 8 right, 0.5-1.7s into the line
(about 3s just after the person moved). Live (session26) Chip found it
"more life-like"; a stray noise turning the head is lifelike too, as long
as the next line recovers. Since then: no early direction more than 4s
into the speech, and "Jack's sound moved the board" means it moved off
both its value when that sound started and the person's last spot, so
someone speaking up between the squawk and the reply still gets turned
toward. And when STT rejects a line (noise, no words), the head turns back
to where it faced when the line started, unless speaker-ID names a
household voice (a real person STT failed on, not a noise). log.md 4.9.

**Intended function (original design; continuous tracking not built -
see above)**: supply a continuous sound-direction cue that pulls
On Watch's and Off Watch's baseline yaw toward whoever's currently
talking or making noise — not a one-shot "turn to face" gesture. Asleep
deliberately doesn't use it (see
[Gesture Engine and Catalog](#412-gesture-engine-and-catalog)). Replaces
the old electret-mic-based triangulation entirely.

**Interfaces**: reads from the XVF3800 over USB; feeds the
[Gesture Engine](#412-gesture-engine-and-catalog)'s baseline-yaw tracking
for whichever mode has `doa_yaw_tracking` enabled
([gesture-catalog.yaml](gesture-catalog.yaml)), and (Chip, 2026-10-15)
which side the filler squawk's head cock leans (`Motion.squawk_tilt()`) -
left or right of front only, read as the speaker finishes.

### 4.10 Idle and Ambient Audio Player

History: [log.md#410-idle-and-ambient-audio-player](log.md#410-idle-and-ambient-audio-player).

**Status: Clip library complete (163 clips, 2026-10-07); playback/
scheduling code itself still unwritten.** The `wavFiles/` folder holds
19 mono, 16kHz signed-16-bit-PCM recorded/movie-line clips (converted
from their original 44100Hz 2026-09-23, per [TTS](#47-text-to-speech-tts)'s
canonical output format) plus `AlignmentTone.wav` — a 0.5s
880Hz-tone/0.5s-silence pattern repeated 8x, used for measuring timing
offset between audio output and beak movement (see
[4.8](#48-beak-sync-rms-envelope-extraction)) — plus 144 TTS-sourced
one-liners and philosophical quotes (see **TTS-sourced clips** below),
rendered 2026-10-07. More clips, including short recordings of notable
live Captain Jack responses, are expected to be added over time,
including after project end. Clips stay **mono** on disk, not the
2-channel format the XVF3800 needs at playback time — that duplication
happens once, shared, in the playback code rather than being baked into
the files. Clips are normalized to peaks near 0dBFS; output headroom
([Open Issues](#5-open-issues) issue 26) is resolved via an external
amp, so they play clean at full digital scale without a digital gain
cap.

**TTS-sourced clips — pre-rendered once, not synthesized live, decided
2026-10-06, rendered 2026-10-07**: Off Watch's one-liner repertoire is
supplemented with philosophical quotes (outside Jack's pirate character,
but there's a large supply of them) alongside Chip's own hand-picked
jokes, plus a batch of Claude-written additions (pirate-flavored
remixes of a few of the quotes above, a handful of new quotes treated
the same way, and original lines in Jack's own voice — attributed
"Claude as Captain Jack[, misquoting/paraphrasing X]" in the manifest).
All of it is authored text run through [TTS](#47-text-to-speech-tts)
**once**, offline, and stored as ordinary `wavFiles/` clips in the
canonical format — not synthesized live at playback time — for reasons
distinct from the earlier recorded/movie-line clips (which were never a
TTS question at all):
- **Compute contention**: Off Watch is exactly the mode where
  [openWakeWord](#41-wake-word-spotter) is running continuously,
  listening for the wake phrase. Live synthesis (`kokoro-pi` runs at
  roughly 0.37x real-time on the Pi 5 — comfortably faster than
  real-time, but still real CPU work) would repeatedly compete with that
  always-on detection every 1-3 minutes; a pre-rendered clip costs
  nothing at playback beyond reading bytes.
- **Fixed duration for gesture pairing**: [Wav-Paired
  gestures](#412-gesture-engine-and-catalog) are scripted against a
  *known* clip length. Live synthesis time varies with text length and
  system load; a pre-rendered clip has a fixed duration to script
  against, like every other entry in the Wav Library.
- **Quality control before anyone hears it**: philosophical quotes bring
  in exactly the vocabulary TTS mispronounces — archaic phrasing,
  foreign philosophers' names, Latin phrases. Pre-rendering means each
  line gets listened to once during curation and re-rendered or dropped
  if it sounds wrong, rather than a bad pronunciation surfacing live in
  front of whoever's in the room.
- **Storage is not a real cost**: at the canonical 16kHz/16-bit mono
  format, even a few hundred clips at a handful of seconds each is tens
  of MB, not a meaningful tradeoff against the above.
- **One real downside, mitigated by a manifest**: if the TTS voice or
  engine ever changes, every pre-rendered clip needs regenerating. The
  source text (and, for quotes, attribution) is tracked in
  [`wavFiles/manifest.yaml`](../wavFiles/manifest.yaml) specifically so
  this is a batch re-run, not a search for what each clip originally
  said. The rendering step itself reuses `tts.py`'s existing
  synthesize-and-resample pipeline (already built and tested for live
  speech), just run once rather than live.

**Rendered 2026-10-07**: `generate_idle_clips.py` reads
`wavFiles/manifest.yaml` and writes each entry's `wavFiles/<file>` via
`tts.py`'s `TTS.synthesize()` — a small, one-directional tool (manifest
→ wav files) that never edits the manifest itself, so its hand-written
comments and formatting are never at risk from a render pass. Supports
`--only <file>` for a single re-render and `--dry-run` to preview.
144 clips rendered in ~5.3 minutes (~2.2s/clip average). The manifest
itself was also reviewed before this render: it hadn't actually parsed
as YAML (a structural bug), had three sets of accidentally-duplicated
filenames that would have silently overwritten each other, and had a
handful of unbalanced quote marks inside `text` fields — all fixed; see
[log.md](log.md#410-idle-and-ambient-audio-player) for the detail.

**Description**: Pi-side playback of local audio clip files (one-liners,
movie quotes, pirate sayings) during Off Watch mode, and the sparser
breathing/snore/shift clips during Asleep.

**Intended function**: drive Off-Watch and Asleep ambient behavior —
periodic playback of a clip, paired with either a random gesture or a
predefined gesture script, beak-synced via the same
[RMS envelope path](#48-beak-sync-rms-envelope-extraction) used for live
TTS.

**Asleep's behavior loop**: a plain repeating
sequence, not independent wav/gesture timers — deliberately simpler than
Off Watch's, since Asleep only has a handful of clips/gestures and
nothing in it ever needs to play at the same time as anything else (no
layering/blending question here, unlike [Open Issues](#5-open-issues)
issue 24, which remains open for On Watch):

```
On entering Asleep:
    play the going-to-sleep transition gesture (sl-settle-to-sleep) —
      always, regardless of how Asleep was entered
    if entered via the "Goodnight, Jack" phrase (Off Watch):
        play one random wav from the "goodnight acknowledgment" pool
          (context: goodnight_phrase) alongside it
    else if entered via Off Watch's 30-minute idle timeout:
        play one random wav from the "drifting off" pool
          (context: idle_timeout) alongside it
    else (entered via On Watch's nap-intent meta-tag):
        no wav — Haiku's own live reply already gave the sleep-flavored
          exit line moments earlier (see Session Boundaries, 2.5);
          playing a second canned line here would step on it

Loop:
    play the "breath" gesture (sl-idle-breathing-quiet in
      gesture-catalog.yaml) all the way through
    if wake phrase "Ahoy, Captain Jack" detected:
        play the "waking up" gesture (sl-waking-up)
        go to On Watch state
    else, with some (tunable) chance:
        play one random extra gesture from {sl-snore, sl-snort,
          sl-micro-twitch-quiet ("shift to get comfortable")}
        if wake phrase detected: play "waking up", go to On Watch
    # otherwise loop back to the next breath
```

The wake-phrase check happens only *between* completed gestures, never
mid-playback — nothing here needs true interruption (see issue 24),
since everything is a few seconds long at most. Playing "waking up" in
full before actually transitioning is deliberate, not a latency
compromise: a real animal is slow to react right out of sleep, so the
delay reads as in-character. `sl-settle-to-sleep` deliberately runs
longer (~2.3s: yawn, release the stretch, a tuck toward one side —
loosely evoking the head-under-wing stereotype, which the fixed-wing
build can't actually do — then a droop that isn't forced back to
neutral, physically continuous either way since ServoEasing always
eases from wherever the servo actually is, not from a stored baseline)
than `sl-waking-up`'s ~530ms startle, matching how falling asleep is
gradual while waking is a quick reflex. `sl-snore` is a slow pitch lift
with a little beak movement, settling back; `sl-snort` is snappier — a
small twitch, a sharp pitch jerk, a beak flap, then resettle. All of
Asleep's named gestures are now wired to a real `sl-*` id in
[gesture-catalog.yaml](gesture-catalog.yaml).

`sl-settle-to-sleep`'s two wav pools (see `wavs.asleep` in
[gesture-catalog.yaml](gesture-catalog.yaml); rendered 2026-10-10 via
`wavFiles/manifest.yaml`, except the mumble, which is to be a recorded
clip — TTS spelled "Mmph" out letter by letter). The `idle_timeout`
lines use the manifest's `to_self` delivery (slower, quieter, blended
with a calmer voice) so they read as said to himself. **Implemented
2026-10-10**: `coordinator.py`'s `start_nap()` passes how Asleep was
entered to `motion.py`'s `fall_asleep()`, which plays the settle
gesture plus one random line from the matching pool, skipping listed
files that don't exist yet (so the mumble is never picked until it's
recorded). Like Off Watch's idle clips, this runs in Motion, so only
with `--port`/`--dry-run`:
- **`idle_timeout`** — unprompted, Jack narrating to himself, nobody to
  address: "Eight bells... my watch is done." / "Furl the sails, Cap'n's
  turnin' in." / "Even an old parrot's got to perch and rest sometime."
  / "Droppin' anchor for the night, mateys." / a trailing mumble that
  doesn't resolve into a full sentence, e.g. "Mmph... 'nother day
  done..."
- **`goodnight_phrase`** — a direct reciprocal reply to whoever just
  said "Goodnight, Jack," generic since there's no speaker ID (same
  "Matey" default as the honorific system, [Open Issues](#5-open-issues)
  issue 3): "Goodnight, Matey." A short courtesy reply tolerates
  repetition much better than a personality monologue does — real
  people say "goodnight" the same way every night without it reading as
  stale — so one line may be enough here, but "'Night, Matey — sleep
  tight" and "Sweet dreams, ye scallywag" are on hand if more variety is
  wanted later.

A grumbling-about-being-woken line is a candidate for `sl-waking-up`'s
wav pairing, not yet tackled.

One open question noted
in the catalog: `sl-settle-to-sleep`'s roll tuck will ease back toward
upright over breath's own oscillation (which is centered on a fixed
`resting`, not wherever the tuck left off) — worth watching once this
can actually run.

**Off Watch's (and On Watch's) behavior loop**: not Asleep's plain
sequence — both Off Watch and On Watch use the **ambient/excursion
model** described in
[Gesture Engine and Catalog](#412-gesture-engine-and-catalog): a
designated ambient gesture runs continuously as the default state (Idle
Breathing for Off Watch, Attentive Sway for On Watch —
[gesture-catalog.yaml](gesture-catalog.yaml)'s `ambient:` map), its
baseline drifting with live DoA yaw rather than sitting at a fixed point
([DoA Reader](#49-direction-of-arrival-doa-reader)), and excursion
gestures/wavs are chosen at random intervals to briefly interrupt it,
handing control back to the ambient gesture's own next step when they
finish rather than snapping to a stored constant.

**On Watch listening hold (2026-10-14)**: in On Watch the head holds
still for exactly as long as the mic is open - from the session's start
and from the end of each reply until Jack's next reply starts playing.
Moving servos measurably drown out speech (about 15dB above a still
head even for the small Attentive Sway; `tests/measure_servo_noise.py`),
while held servos are quiet. The hold takes effect between moves, since
the Arduino has no "stop here" command, so a move already sent finishes
first. Off Watch, where Jack has to move and listen for the wake phrase
at once, has no equivalent yet - open, see `docs/log.md`'s 4.2 history.

**Off Watch excursion tuning**: a random interval of 60-180 seconds
between completed ambient-motion steps (`excursion_interval_seconds` in
[gesture-catalog.yaml](gesture-catalog.yaml)), plus a rule never to pick
the same excursion id twice in a row — an explicit starting point to
tighten as the gesture library grows, not a final number. Entering Off
Watch waits one such interval before the first excursion and clip, so
one doesn't follow Jack's exit line or boot greeting at once.

**Interfaces**: outputs audio through the XVF3800; feeds
[Beak-Sync](#48-beak-sync-rms-envelope-extraction); triggers the
[Gesture Engine](#412-gesture-engine-and-catalog); orchestrated by whatever
implements the [On Watch/Off Watch/Asleep mode logic](#411-sleep-mode-state-machine),
which doesn't yet exist as a discrete module.

### 4.11 Sleep-Mode State Machine

History: [log.md#issue-5](log.md#issue-5), [log.md#issue-6](log.md#issue-6),
[log.md#411-sleep-mode-state-machine](log.md#411-sleep-mode-state-machine).

**Status: Implemented (2026-10-07), as part of build step 7** —
`orchestrate.py`'s `MODE:` meta-tag and `coordinator.py`'s full
Off Watch/On Watch/Asleep state machine. Not yet confirmed by a live
voice conversation (tested against a fake Haiku client); the real
wake-word spotter is still the keyboard stand-ins below, pending
GPU-trained models.

**Description**: the mode-transition logic among the three
[Operational Modes](#24-operational-modes). This section covers
transitions only — each mode's own internal behavior (Off Watch's idle
catalog, Asleep's quieter subset, On Watch's conversation loop) is
specified elsewhere ([4.10](#410-idle-and-ambient-audio-player),
[4.12](#412-gesture-engine-and-catalog),
[4.3](#43-conversation-orchestrator)).

Key design principle: the local, always-on
[Wake Word Spotter](#41-wake-word-spotter) only needs to listen for a
small fixed set of exact phrases, and only while Jack **isn't** On
Watch — while On Watch, Haiku is already in the loop for every turn, so
mode-exit intent is read from the model's own understanding of whatever
phrasing a household member actually used (a meta-tag on the reply,
same mechanism as the `MEMORY:` line — see
[Memory Subsystem](#45-memory-subsystem)), not a second fixed-phrase
listener running in parallel. This keeps the zero-marginal-cost local
spotter simple while still tolerating varied phrasing where it matters
(mid-conversation), consistent with the project's local-spotting-only,
network-for-the-LLM-turn-only principle (see `CLAUDE.md`).

**Transitions:**

- **→ On Watch**
  - From Off Watch or Asleep: wake phrase **"Ahoy, Captain Jack"**
    detected by the local spotter. Same phrase from either mode — Asleep
    always wakes directly into a full conversation, never into Off
    Watch first (Chip's call: no reason to pass through ambient idle
    behavior on the way out of a nap).
- **→ Off Watch**
  - From On Watch: no fixed phrase. Haiku recognizes session-end intent
    from natural phrasing (e.g. "Thanks, Jack, that's enough," "Goodbye,
    Jack," or any equivalent) and emits an end-session meta-tag with its
    reply; that reply *is* the in-context exit line — see
    [Session Boundaries](#25-session-boundaries). No transition into Off
    Watch from Asleep exists (see Asleep, below).
  - From On Watch, also on a **2-minute no-prompt timeout**. The clock
    starts when Jack's reply (including TTS playback) finishes, not when
    the household member's last prompt was received — so a slow reply
    doesn't eat into the timeout window. **Not yet validated against a
    real long-form reply** (see the deferred community-lecture scenario,
    [2.8](#28-deferred-and-speculative-scenarios)).
- **→ Asleep**
  - From On Watch: no fixed phrase, same meta-tag mechanism as the Off
    Watch exit above, but for nap/sleep intent (e.g. "Time for a nap,
    Jack," "Go to sleep, Jack.") — reply carries the sleep-flavored exit
    line.
  - From Off Watch: fixed phrase **"Goodnight, Jack"**, detected by the
    local spotter (no Haiku call).
  - From Off Watch, also on an **idle timeout of 30 minutes** with no
    wake phrase detected.

**Listening cue**: entering On Watch plays one quiet macaw squawk from
`wavFiles/fillers/` (12dB down, never the same twice running), and the mic
opens when it ends. It is the only sign Jack heard the wake phrase, so it
replaced the original beep rather than being removed. `--no-filler` has no
squawks and keeps the beep.

Timeout values: 2 minutes On Watch, 30 minutes Off Watch (doubled from
15 on 2026-11-10, from real use in the trial). The On Watch value is
Chip's initial number, **kept as-is, decided 2026-10-12**: a deliberate test
session doesn't reproduce real social-conversation pacing, so "feel"
from testing isn't trustworthy evidence either way — and the known
comparable failure mode (a too-short timeout cutting off conversation
mid-flow, as other voice assistants visibly do) argues against erring
short. Still undefined: exact match/variant tolerance for the two fixed
phrases (see [Wake Word Spotter](#41-wake-word-spotter), now partly
calibrated — the threshold itself is most of what "tolerance" means
here), and the Asleep-specific gesture/sound catalog subset (see
[Open Issues](#5-open-issues) issue 5).

**Intended function**: own overall mode state, gate which of
[Idle and Ambient Audio Player](#410-idle-and-ambient-audio-player)'s
catalogs is active, and hand off to/from the
[Wake Word Spotter](#41-wake-word-spotter) and
[Conversation Orchestrator](#43-conversation-orchestrator) on transitions.

**Interfaces**: sits "above" the orchestrator, wake-word spotter, and
idle player, coordinating all three — runs in the Coordinator thread (see
[4.16](#416-runtime-integration-end-to-end-turn)). `coordinator.py`'s
`Coordinator` owns `self.mode`, switches [Motion](#412-gesture-engine-and-catalog)'s
catalog on every transition, and (via `--port`/`--dry-run`) wires in the
Serial writer; `orchestrate.py`'s `MODE:` meta-tag is how the
Conversation Orchestrator signals an exit back up to it.

**Shutdown** (Chip, 2026-11-09; built and confirmed live): leaving all
three modes for a powered-off Pi. Two ways in. The back-panel button
held 5s (`button.py`, GPIO26 to ground, debounced in software) works from
any mode with no confirmation: Jack is cut off mid-word, squawks and says
a pre-rendered farewell (`wavFiles/shutdown/`), and the head goes to
rest. By voice, On Watch only: Jack asks to confirm (`MODE:
SHUTDOWN_ASK`) and a yes on the very next line gets a farewell and
`MODE: SHUTDOWN`. Code, not Haiku, enforces the rules: the ask counts only
when speaker-ID names the voice asking, and the shutdown only right after
a counted ask - so a guest or the TV can't shut him down. Either way the
coordinator does the same clean stop as Ctrl+C or SIGTERM and exits 42,
which the systemd service ([4.17](#417-running-at-boot)) takes as
"power off". History: [log.md#416-runtime-integration-end-to-end-turn](log.md#416-runtime-integration-end-to-end-turn)
(2026-11-09 entries).

### 4.12 Gesture Engine and Catalog

History: [log.md#412-gesture-engine-and-catalog](log.md#412-gesture-engine-and-catalog),
[log.md#416-runtime-integration-end-to-end-turn](log.md#416-runtime-integration-end-to-end-turn).

**Status: Catalog content drafted; execution engine implemented
(2026-10-07)** — `motion.py`, ported from `exercise_hardware.py`'s
already hardware-validated ambient/excursion logic. Not yet done: On
Watch excursions (content/DoA/emotion-triggered, ambient-only today;
reply-cued gestures designed 2026-11-13, see the end of this section),
gesture interruptibility/preemption (Open Issues issue 24), and the
Asleep gesture subset content itself (Open Issues issue 5).

**Description**: a library of named motion primitives (speech-driven,
emotional, idle, conversational, and "expressive" categories) — each a
short timed sequence of pitch/roll/yaw/beak targets — drafted in
[gesture-library.md](archive/gesture-library-2026-10-10.md).

Gestures are stored and composed on the **Pi**, not the Arduino, to keep
the Arduino as thin as possible (see [Open Issues](#5-open-issues) issue
7) — the catalog lives in [gesture-catalog.yaml](gesture-catalog.yaml),
entirely Pi-side. The Arduino never sees a gesture as a named unit, only
the same primitive timed servo commands it always takes. A consequence:
since the Arduino has no queue and acts on each command immediately as it
arrives, gesture **interruptibility/preemption and layering/blending are
entirely this engine's problem to solve, Pi-side** — not something the
serial link or firmware need any awareness of. Undesigned — see
[Open Issues](#5-open-issues) issue 24.

**Intended function**: provide reusable, named gesture sequences triggered
by DoA, text content/tags, random idle selection, or explicit request; the
Pi looks up the named sequence and sends it to the Arduino as a series of
primitive, timed servo commands — not a single opaque `GESTURE <id>`.

**Interfaces**: triggered by the
[Conversation Orchestrator](#43-conversation-orchestrator) (in-session),
the [Idle/Ambient Audio Player](#410-idle-and-ambient-audio-player) (offline),
or [DoA](#49-direction-of-arrival-doa-reader); emits a decomposed sequence
of `p`/`r`/`y`/`t`/`s` and `b` commands over the
[serial link](#413-pi-to-arduino-serial-link), per
[Arduino-command-structure.md](archive/Arduino-command-structure-2026-10-10.md) — never a
single opaque `GESTURE <id>`.

**Data structures**:

- **Gesture Library**: one array of Gestures each for **On Watch**,
  **Off Watch**, and **Asleep**, plus a fourth, separate **Wav-Paired**
  library — gestures scripted to accompany one specific wav clip's
  timing, a distinct *purpose* from the three mode libraries, not a
  fourth mode.
  - **Gesture**: `id` (stable, assigned once, never reused), human-
    readable name/description, array of **Move**.
  - **Move**: signed per-axis deltas (`dp`/`dr`/`dy`, each relative to a
    live **baseline** pose, not a fixed resting position — see below;
    omitted = 0, i.e. matches baseline on that axis), an optional
    absolute `beak` value (0-48; omitted = don't touch the beak, which is
    normally RMS-driven, not gesture-driven), a duration `t` (ms), and a
    `wait_ms` before advancing to the next Move or exiting the gesture.
    A Move with only `beak` and `wait_ms` sends the beak alone and leaves
    any head ease running, for closing the beak in steps: the beak moves
    at full servo speed, and a snap to fully closed clacks.
    Not a literal Arduino command string — see "Baseline and
    the ambient/excursion model" below for why.
- **Wav Library**: one array of Wavs each for On Watch, Off Watch, and
  Asleep (no Wav-Paired variant — that would be circular).
  - **Wav**: filename of the clip to play (path to `wavFiles/` stored
    separately), the `id` of the Wav-Paired Gesture to play alongside it
    (empty/`null` means none — an integer sentinel like -1 no longer
    fits now that Gestures are id-keyed, not index-keyed), and an
    optional `context` tag distinguishing which
    Wavs paired to the *same* gesture apply to which trigger — e.g.
    several Wavs can all pair to `sl-settle-to-sleep` while only being
    valid for one specific way Asleep was entered. Most Wavs won't need
    it at all; it only matters where a gesture's wav pairing depends on
    context, which right now is only true for `sl-settle-to-sleep` (see
    [Idle and Ambient Audio Player](#410-idle-and-ambient-audio-player)).

**Baseline and the ambient/excursion model**: baseline tracks the ambient
gesture's own live center rather than a fixed resting position, so a
sequence of gestures composes without drifting into a servo's physical
travel limit.

Applied uniformly to all three mode libraries:
- Each mode has exactly one designated **ambient gesture** (see
  `ambient:` in [gesture-catalog.yaml](gesture-catalog.yaml)) that the
  engine treats as its default/base state — it never "finishes"; the
  engine just keeps re-triggering it whenever nothing else is queued.
  Everything else in that mode's library is an **excursion**: it
  temporarily takes over, and once its own Move list ends, control
  simply resumes the ambient gesture's next step. This is still
  sequential, not concurrent — the Arduino only ever has one eased move
  in flight — so this doesn't reopen [Open Issues](#5-open-issues) issue
  24, which stays scoped to true simultaneous layering/blending
  (currently still only a live question for On Watch — see
  [Idle and Ambient Audio Player](#410-idle-and-ambient-audio-player)).
- **Baseline is the ambient gesture's own current center**, not a stored
  constant. Baseline yaw is pulled toward the live DoA azimuth wherever
  `doa_yaw_tracking` is true for that mode (On Watch and Off Watch, not
  Asleep — a sleeping bird isn't meant to track household noise; see
  [DoA Reader](#49-direction-of-arrival-doa-reader)). Baseline pitch/roll
  has no DoA input and only moves via the ambient gesture's own gentle
  oscillation, centered on `resting` as a fallback before anything has
  nudged it.
- The engine composes the real wire string only at send time:
  `P = clamp(baseline.pitch + dp, 0, 50)`, and likewise for roll/yaw —
  meaning a gesture's authored delta is the *original* magnitude from
  the archived gesture-library.md, and how much of it actually lands depends on
  where baseline is right now, not a value pre-clamped against an
  assumed-resting baseline.
- Most excursions still end with an explicit delta-(0,0,0) Move for
  tight control over how fast they snap back — but "back" now means
  "current baseline," which is always drifting, not a hardcoded number.
  A few gestures (Look Back) don't need a separate return move at all,
  because "recover to baseline" is already their described motion.
- Off Watch's Ambient Scanning is an ordinary (larger) excursion, not a
  special case.
- Turn Toward Speaker is realized via continuous DoA-tracked baseline yaw
  plus a deliberate, fixed-delta *emphasis* turn layered on top (e.g.
  noticeably acknowledging a new speaker) — not runtime parameterization.
  Vowel Drift is unrelated (duration tied to live TTS phoneme timing) and
  is marked `NEEDS-RUNTIME-PARAM` (see Known gaps below), still open.

Other design decisions:
- Gestures usable in more than one mode are **duplicated** into each
  mode's library rather than shared via a common catalog + per-mode
  allowlist. Deliberate: the system isn't memory-constrained, and
  duplication is the simpler structure to author and reason about.
- Gestures are referenced by a stable **id**, not array position —
  chosen specifically so hand-editing/reordering a library over time
  can't silently repoint a Wav's paired-gesture reference the way an
  index would.
- The Move's `wait_ms` is **intentionally independent of** (and
  typically ≥) its own `t` duration — not a redundant encoding of the
  same number. Two reasons: (1) it avoids the engine ever needing to
  parse timing back out of something it already knows the timing of at
  authoring time, and (2) the
  [serial link](#413-pi-to-arduino-serial-link) is one-directional with
  no Arduino→Pi "done" acknowledgment, and whether the ServoEasing
  library ignores a new command sent before the previous easing
  finishes, or instead interrupts it, is unverified either way — so the
  wait is a deliberate safety margin, not just an optimization. Directly
  relevant to [Open Issues](#5-open-issues) issue 24.

Known gaps, left for a later pass (not blocking this one):
- No representation for frequency-based oscillation (e.g. "Excited Bob,"
  4–6Hz) — still hand-unrolled into repeated fixed Moves, so a gesture
  plays identically every time.
- No machine-matchable selection tag on Gesture beyond the human-readable
  name/description — this section's own "Intended function" above lists
  four trigger sources (DoA, text content/tags, random idle selection,
  explicit request); picking a gesture programmatically from any of
  those will eventually need more structure than a free-text name.
- "Vowel Drift" still can't be expressed as static data — its duration is
  real TTS phoneme timing, not knowable at authoring time. Still marked
  `NEEDS-RUNTIME-PARAM`.

Every entry in [gesture-library.md](archive/gesture-library-2026-10-10.md) is translated
into this structure — see [gesture-catalog.yaml](gesture-catalog.yaml).

**On Watch gestures from the reply — designed 2026-11-13, built 2026-12-08**
(`orchestrate.py` `SpeechStreamer`/`split_gesture_lines()`, `coordinator.py`
`on_cue`, `motion.py` `play_cue()`; `tests/test_gesture_cues.py`). First
watched live 2026-12-08 (session30).
Chip's decisions: hybrid (Haiku picks the meaning, code handles timing
and limits), a leading tag line, and a gesture only when the reply calls
for it. Reasoning and alternatives in log.md 4.12.

- **Tag:** an optional first line, `GESTURE: <cue>`, before the spoken
  reply. At most one per reply, by construction. No line means no
  gesture, which should be the usual case: `identity.md` tells Haiku to
  use it only when the reply clearly has a feeling or stance to show, not
  out of habit.
- **Streaming:** `SpeechStreamer` reads a `GESTURE:` line off when it
  opens a stretch of speech - the start of the reply, or, in a
  home-automation turn, the start of the text after a tool result (where
  Haiku is likely to put it: the gesture belongs with "Done, lights are
  on", not with "Leave it to me."). The cue is handed over and the reply
  streams as now. A `GESTURE:` line anywhere else is removed from the
  speech and logged as misplaced; unlike `MODE:`/`MEMORY:`, it never ends
  the speech. Still at most one gesture per stretch of speech. The text
  CLI (`take_turn()`) strips the line the same way.
- **Cues:** a small fixed vocabulary of plain words, recorded in the
  catalog as a `cue:` key on each On Watch gesture. This fills the
  "selection tag" gap listed above. Starting set: `nod`
  (em-affirmation-nod, cv-agreement-motion), `shake` (em-negation-shake,
  cv-disagreement-motion), `curious` (em-curious-tilt; ex-head-cock dropped at the 2026-12-08
  audition as too similar),
  `skeptical` (em-skeptical-lean), `excited` (em-excited-bob), `thinking`
  (em-thinking-sway), `proud` (ex-showmanship-bob), `surprised`
  (em-alert-perk). Where a cue has several gestures, code picks one at
  random, never the same one twice in a row. Code ignores any cue that
  isn't in the catalog, the same allowlist-in-code rule as home
  automation. Haiku never sees gesture IDs or servo values.
- **Unknown cues are logged (Chip, 2026-11-13):** a cue not in the
  catalog plays nothing, but goes to the journal on its own marked line
  (e.g. `[gesture] unknown cue "wink" - not played`), so it's easy to pick
  out. The journal review can then find cues Haiku reaches for that the
  vocabulary lacks, and add a gesture for them.
- **Head only:** beak-sync owns the beak while Jack speaks, so a cued
  gesture never sends a beak value. `ex-rapid-chatter`, the only On Watch
  gesture that moves the beak, gets no cue.
- **Timing:** the gesture starts when the reply's first sentence starts
  playing (Playback's `started` event), relative to the current
  baseline, so it layers on any DoA turn already made. It runs as a
  Motion one-shot, like `squawk_tilt()`: its own short thread, with the
  ambient sway paused until it ends. It is skipped if another one-shot is
  still running. This is the minimum answer to issue 24 for On Watch;
  blending stays open.
- **Noise:** gestures run only while Jack is speaking, with the mic
  closed (turn-taking), so servo noise can't reach recognition.
- **Frequency:** no code cooldown at first. Every cue (or its absence) is
  logged, and the journal review decides whether Haiku over-uses them.
  If it does, add a cooldown; the number is set from that data.
- **Speech rhythm (code-only, second step):** sentence-start lift and
  end settle (`sd-*`) driven by Playback's per-sentence events, with no
  Haiku involvement. Built after the cued gestures have been watched
  live, since it changes how busy the head looks while he talks.
  `sd-vowel-drift` stays out (`NEEDS-RUNTIME-PARAM`).

**Before building (Chip, 2026-11-13): audition the cued gestures
first.** None of the 11 gestures above has ever been watched on the bird -
they are straight translations from the early gesture library - and some
are large (showmanship bob +-25 pitch, negation shake +-25 yaw). Order:

1. **New head on** (CLAUDE.md work-list item 13), then rerun
   `tests/exercise_yaw.py` at both tip extremes, `--roll 20` (right, the
   side that rubbed) and `--roll -30` (left, clean on the old head), each
   at `--swing 40` and `--swing 50`. The reprint narrows the neck 2mm in
   diameter inside the collar (1mm more clearance all round), so both
   sides are rechecked. Head cock (+30 roll) and
   curious tilt (+25) reach roll 50, fully right, from the rest of 30 - the
   position that rubbed with the old head when turned left, and DoA turns
   reach 50 deg left. Both are also cut off at the 50 limit today, so they
   flatten; their size gets settled in step 2.
2. **Audition the 11 cued gestures** - **done 2026-12-08** (results in
   the catalog and log.md 4.12; head cock dropped, curious tilt and
   skeptical lean mirrored, `mirror: toward|away`) - (and mirroring/resting-side
   candidates, below) on the bird with the **audition checklist** below,
   Chip watching: the
   slice of work-list item 12 these depend on, brought forward. Each at
   rest and after a DoA turn to both sides (the baseline they'll really
   start from). Tune in the catalog; no servo-noise measurement needed,
   since they only play with the mic closed. Needs neither the amp nor
   new code.
3. **Build** per the design above - **built 2026-12-08** (live-Haiku
   check `tests/gesture_cue_haiku.py`: 26/26 well-formed; shutdown check
   still 30/30). Step 4, live watch: done 2026-12-08 (session30). Then rerun the live-Haiku tag checks
   (`tests/voice_shutdown_haiku.py` and a new gesture-cue check) after the
   `identity.md` change, since a new leading line could disturb `MODE:` and
   `MEMORY:` placement.
4. **Live watch** with headphones or the replacement amp.

Not a dependency: the amp. The head swap was being held for it only to
do all the disassembly at once.

**Mirrored gestures and resting sides — designed 2026-11-13, not built.**
Chip: opt-in, and decided by eye at the audition - "as much artistic as
programmatic". Two separate mechanisms:

- **Mirroring (one gesture, either side):** Motion flips the signs of
  `dr` and `dy` at play time - no duplicate catalog entries.
  `squawk_tilt()` already does this for roll. Opt-in per gesture with a
  `mirror:` key naming how the side is picked - `toward` or `away` from
  the speaker (built 2026-12-08 for reply cues; `random` not yet), left
  when there's no clear side; without it a gesture always plays as written (some
  have a direction on purpose - `ex-look-away`/`ex-look-back` are a
  pair). The side is chosen one of two ways: **toward** something (the
  speaker's DoA side, as the squawk does - e.g. curious tilt, head cock in
  On Watch; **away** for skeptical lean, decided at the 2026-12-08
  audition) or **at random**, 50/50, for gestures with no reason to favor a
  side (twitches, preening, snorts, Off Watch excursions). Which way each
  mirrored gesture picks is recorded in the catalog with it.
- **Resting side (posture):** a small roll lean, perhaps a little pitch
  droop, that the ambient motion rocks around - a baseline shift, like
  the DoA turn's on yaw. **Asleep:** settle-to-sleep picks a side; after a
  snort or twitch (his "getting comfortable" moments) he sometimes settles
  back on the other side, otherwise the same one. **Off Watch:** perhaps a
  gentler version - after an excursion, sometimes a slightly different
  rest pose instead of dead center. **On Watch:** none; the DoA turn sets
  where he faces, and a lean on top could read as ignoring the speaker.
  Numbers (lean size, flip chance; a starting guess is a small lean and
  about half the snorts/twitches) are set by eye at the audition. The
  catalog comment on `sl-settle-to-sleep` ("breath continues from wherever
  this leaves off") isn't true today - deltas resolve against the
  baseline, so breathing returns to it; the resting side makes it true.

Independent of reply cues: the resting side needs no Haiku change and
could be built before or after them.

**Audition checklist** (the 11 reply-cued gestures, any gesture proposed
for `mirror: true`, and the resting sides; Chip watching, after the new
head is on):

1. **Range is lopsided.** Roll rests at 30 of 0-47: 30 deg available to
   the left, only 17 to the right (backed off from 20, 2026-11-29). A gesture asking for more is cut off at
   the limit and flattens. Check each one at its written size, and watch
   for a flattened end, especially on right tips.
2. **Mirrored is a new gesture.** Mirroring a left lean sends it right,
   into the shorter range and onto the side that rubbed. Watch both sides
   of every `mirror: true` candidate, not just the catalog's own.
3. **Starting baseline.** Run each from rest and from a DoA turn about 50
   deg each way (where On Watch gestures really start), plus the planned
   sleeping lean for Asleep gestures. A gesture's tip adds to wherever
   the head already is.
4. **Rub and catch.** Full right tip with a left turn was the old head's
   rub; listen and watch for rubbing, and for the neck catching on the
   collar on the way back upright.
5. **Beak stays still** in On Watch gestures - beak-sync owns it while he
   talks (`ex-rapid-chatter` gets no cue).
6. **Direction on purpose?** Decide per gesture: `mirror: true` (and
   toward or random), or fixed as written.
7. **Size and speed by eye.** Translated from the early library, never
   watched; large ones (showmanship bob +-25 pitch, negation shake +-25
   yaw) may need shrinking. Small, slow ones: watch for PWM stepping
   (Open Issues issue 25).
8. **Resting side** (Asleep, maybe Off Watch): lean size, how it looks
   rocking around a lean, and whether a flip after a snort reads as
   "getting comfortable" or as a jerk.
9. **Noise only where the mic listens.** On Watch gestures play with the
   mic closed - no measurement needed. Asleep/Off Watch changes play while
   the wake-word spotter listens: measure any that grow with
   `tests/measure_servo_noise.py --catalog`.
10. **Record the outcome** in the catalog (sizes, `mirror:`, side choice)
    and the reasons in log.md 4.12.

### 4.13 Pi to Arduino Serial Link

History: [log.md#issue-9](log.md#issue-9),
[log.md#413-pi-to-arduino-serial-link](log.md#413-pi-to-arduino-serial-link).

**Status: Command syntax locked down, servo actuation validated.**
Implemented in `arduino/ServoControl/ServoControl.ino` and code-reviewed
(see [Open Issues](#5-open-issues) issue 21) — the wire format below is
settled; further testing is expected to refine implementation details
(calibration offsets, exact timing bounds), not the syntax itself.

**Description**: one-directional serial protocol, Pi → Arduino only (no
upstream sensor relay in the new design):

- Variable-length, self-delimiting integers — no fixed field width, no
  zero-padding. Each field is a command-type character immediately
  followed by a variable-length decimal integer, terminated by whatever
  non-numeric character follows (typically the next command character,
  or a line terminator). No spaces, no literal `HEAD`/`BEAK`/`GESTURE`
  keyword — the leading character *is* the command type, same principle
  as the superseded fixed-width design, just without the fixed width:
  - **Beak position**: `b<BB>` — moves the beak servo immediately on
    receipt, no easing (per [Open Issues](#5-open-issues) issue 8). `BB`
    is a nominal 0–48 value (0 = open, 48 = fully closed; rest is
    closed), clamped, then offset in firmware onto the physical PWM
    range.
  - **Head motion axes**: `p<PP>` (nominal 0–50), `r<RR>` (nominal 0–47; 0–50 until 2026-11-29),
    and `y<YY>` (nominal 0–130) each stage a pitch/roll/yaw target —
    clamped, then offset in firmware onto their physical PWM ranges —
    without moving anything yet. `t<TTTT>` (0–9999ms, clamped) stages
    the move duration. Any of `b`/`p`/`r`/`y`/`t` can arrive
    individually or concatenated on one line, in any order; repeating
    one before the move is triggered overwrites the staged value
    rather than moving anything.
  - **Move trigger**: `s` — starts an eased, synchronized pitch/roll/yaw
    move to the currently staged targets over the currently staged
    duration. Sending `s` alone repeats the last staged move. `b` is
    independent of `s` and never eased, per Open Issues issue 8.
  - Any character that isn't a recognized command char or digit
    (including `\r`/`\n` and stray digits not immediately following a
    command char) is simply discarded — the stream is self-resyncing by
    construction, so there's no positional/framing state to get out of
    sync, unlike the fixed-width proposal it replaced.
  - Per-axis nominal ranges and their offsets onto the physical PWM range
    are pinned by the constants in
    `arduino/ServoControl/ServoControl.ino`: beak 0–48 → 91–139, pitch
    0–50 → 70–120, roll 0–50 → 55–105, yaw 0–130 → 33–163. (Corrected
    2026-10-06 — this text had drifted from the shipped firmware's actual
    constants; the firmware itself was never wrong. Updated 2026-11-07 for
    the replacement beak servo and the 2026-10-30 yaw trim.) On the Pi,
    `serial_link.py`'s `BEAK_RANGE` is the one copy of the beak range;
    `playback.py`, `motion.py` and the tests import it.
  - `GESTURE <id>` is still dropped entirely, not just superseded in
    wording: gesture storage lives on the Pi (issue 7), so the
    Arduino never receives anything but the primitives above, whether a
    given line came from a gesture sequence, DoA, or beak-sync makes no
    difference to it.
- Worst-case transmission time and ACK/timeout-retry are accepted as
  non-blocking — see [Open Issues](#5-open-issues) issue 9.
- **Connection and reset**: only the first port open after the Pi boots
  resets the Arduino (DTR auto-reset, rerunning `setup()`'s rest pose
  and beak self-test). `serial_link.py` clears the port's HUPCL flag on
  open, so later closes and opens leave DTR asserted and don't reset it
  — two resets a few seconds apart reliably snap the head full forward
  (cause unknown, see History). Since closing no longer resets the board
  to rest, `Motion.stop()` sends the head and beak to rest (1s move) and
  `SerialWriter.stop()` sends anything still queued before closing.
  Firmware uploads are unaffected: `arduino-cli` pulses DTR itself.
- Gesture interruptibility/preemption vs.
  queuing and layering/blending are **not** link-level or Arduino-level
  concerns. Each line the Arduino receives is acted on immediately, as
  soon as it arrives — the Arduino has no queue, no concept of "gesture"
  as a unit, and nothing to preempt (per
  [Open Issues](#5-open-issues) issue 7). Whatever "interruptibility"
  means is entirely a question of what the Pi chooses to send and when —
  see [Gesture Engine and Catalog](#412-gesture-engine-and-catalog) and
  [Open Issues](#5-open-issues) issue 24.

**Intended function**: carry all motion commands from the Pi to the
Arduino — head orientation and beak position — fast enough to support
smooth, eased, ~30–50Hz beak-sync and lifelike head motion without
exceeding the Arduino servo loop's minimum 20ms update period.

**Interfaces**: written to by
[Beak-Sync](#48-beak-sync-rms-envelope-extraction),
[DoA](#49-direction-of-arrival-doa-reader)-driven head movement, and the
[Gesture Engine](#412-gesture-engine-and-catalog) (as ordinary head-motion
lines, per above); read by [Arduino Firmware](#414-arduino-firmware).

### 4.14 Arduino Firmware

History: [log.md#issue-21](log.md#issue-21), [log.md#414-arduino-firmware](log.md#414-arduino-firmware).

**Status: Implemented and validated against real actuation** —
`arduino/ServoControl/ServoControl.ino`, written by Chip. `arduino/TestBlink/TestBlink.ino`
is a minimal onboard-LED blink sketch used earlier to confirm the
`arduino-cli` toolchain — see [Arduino Servo
Controller](#34-arduino-servo-controller).

**Description**: the real-time sketch that parses incoming serial
commands and drives the four servos, layering the ServoEasing library
over the standard Arduino servo library for smooth, synchronized head
motion (gestures are just `p`/`r`/`y`/`t`/`b`/`s` command sequences from
the Pi — see
[Gesture Engine and Catalog](#412-gesture-engine-and-catalog) — not a
distinct command type).

**Intended function**: execute `p`/`r`/`y`/`t`/`b`/`s` commands from the
Pi at a real-time loop rate no slower than the servos' 20ms PWM period,
easing pitch/roll/yaw transitions together (cubic easing, kept to integer
math where possible for speed) once triggered by `s`. Beak (`b`) is
applied directly to PWM with **no** easing — that smoothing is done
Pi-side, in [Beak-Sync](#48-beak-sync-rms-envelope-extraction) — see
[Open Issues](#5-open-issues) issue 8. Notably must **not** reintroduce
SoftwareSerial alongside the easing library without further research. The
beak servo is attached as a plain `Servo` rather than `ServoEasing` (it was
only ever driven via `.write()`, never eased).

**Interfaces**: reads the
[Pi-to-Arduino Serial Link](#413-pi-to-arduino-serial-link); writes PWM to
the [head and beak servos](#35-servos-head-and-beak) — wired and
validated, see [Arduino Servo Controller](#34-arduino-servo-controller).

### 4.15 Speaker Recognition (Voice ID)

History: [log.md#issue-1](log.md#issue-1), [log.md#415-speaker-recognition-voice-id](log.md#415-speaker-recognition-voice-id).

**Status: Engine chosen and enrollment built (2026-10-21); Chip and
Kath enrolled; threshold calibrated (0.40 / 0.10); wired into
`coordinator.py` and confirmed in a live conversation with Chip and
Kath, 2026-10-21.**

**Description**: the software half of tier 1 in [Use Case
2.7](#27-personalized-memory)'s speaker-resolution priority (see [Open
Issues](#5-open-issues) issue 1) — a local speaker-embedding model
identifying which enrolled household member (Chip, Kath, or Liz) is
currently speaking, without requiring self-identification. Engine
(**changed 2026-10-21**): **NVIDIA NeMo's TitaNet-small**, run through
`sherpa-onnx` on the same ONNX runtime as wake word and TTS - no
PyTorch. Picked by measurement over CAM++ (the first replacement pick),
ResNet34 and ERes2Net: it alone scored Chip's recordings well above
every other voice while also being the fastest (about 0.1s per
utterance). Implemented in `speaker_id.py`; enrollment is
`enroll_speaker.py`. The original pick, below, was **ECAPA-TDNN**, the standard speaker-verification architecture since 2020
and still current; start with a mainstream pretrained implementation
(e.g. SpeechBrain's `spkrec-ecapa-voxceleb`) for the prototype, moving to
a purpose-trained tiny variant (ECAPA-TDNNLite/TinyECAPA-class, roughly
150k-320k params) only if real compute pressure shows up in practice —
the same ship-the-known-good-stock-thing-first, optimize-later approach
used for the Arduino's ServoEasing library. Considered and rejected:
Picovoice's Falcon, which solves a different problem (speaker
*diarization* — anonymous "who spoke when" turn segmentation, no
enrollment or identity matching) and is the same vendor whose Porcupine
free tier was discontinued, making it a poor fit twice over.

**Intended function**: enroll each household member once (a short
reference recording → one stored embedding vector per person); at
runtime, extract an embedding from each VAD-segmented utterance (see
[STT](#42-speech-to-text-stt)) and compare it by cosine similarity
against the enrolled vectors — the best match above a confidence
threshold resolves who's speaking, and below it falls through to tier 2
(explicit self-identification, already implemented) per Issue 1's
existing fail-closed design. Enrollment happens rarely and can afford a
larger, slower model; runtime verification happens on every utterance and
needs the cheap one — an asymmetric enroll/verify split already
established in the speaker-verification literature.

**Enrollment flow — decided 2026-09-23**:
- **Trigger**: a standalone script (e.g. `enroll_speaker.py <name>`), run
  directly, not an in-conversation voice flow. Matches the project's
  ship-the-simple-thing-first pattern (stock ServoEasing before trimming
  it, stock Kokoro before chasing the tiniest variant) and keeps
  enrollment out of the core conversation loop's scope while that loop
  isn't working yet, consistent with home-automation also being
  deliberately deferred for the same reason. An in-conversation "Jack,
  enroll my voice" flow is a reasonable future enhancement, not the MVP.
- **Closed set**: only names with a pre-existing `### Name` heading in
  `memory.md` (Chip, Kath, Liz) can be enrolled — the same rule already
  governing household memory facts (Jack/the tooling never mints a new
  household member; see [Memory Subsystem](#45-memory-subsystem)),
  applied here too.
- **Multiple enrollment utterances, not one**: research on this exact
  setup shows Equal Error Rate dropping from ~17.6% at a single
  enrollment utterance to ~8% at five or more, using the mean (centroid)
  of the individual embeddings as the stored profile, with roughly 20
  seconds of total speech as practical guidance. The script should
  prompt for ~5 short, varied utterances and store their averaged
  embedding, not a single-shot recording.
- **Storage: separate from `memory.md`, not folded into it.** Embeddings
  are opaque 192-256-dimension float vectors — the opposite of
  `memory.md`'s plain-markdown, human-readable, hand-editable design
  contract. They live in their own small data store, keyed by the same
  name used in `memory.md`, written only by the enrollment script and
  read only by orchestration code at runtime — never touched by Haiku
  directly, same as `memory.md`'s own file I/O being orchestration-owned
  rather than delegated to the model.
- **Re-enrollment is free**: re-running the script for a name overwrites
  their stored embedding; no separate design needed for a bad initial
  enrollment or a voice changing over time.
- **Explicitly out of scope here**: the runtime match-confidence
  threshold, decided separately below.

**Runtime match rule — decided and calibrated 2026-10-21**: a name is returned only when the best cosine score
reaches `MATCH_THRESHOLD` *and* beats the runner-up by `MATCH_MARGIN`;
utterances under `MIN_SCORE_S` (1s) aren't scored. Biased strict, the
same as [4.1](#41-wake-word-spotter)/[4.2](#42-speech-to-text-stt):
filing a memory under the wrong person is worse than falling through to
tier 2. **0.40 / 0.10**, calibrated on conversational lines through
Jack's mic with the head swaying (`tests/speaker_lines.py`): 11 of
Chip's, 11 of Kath's, 13 of two men on a TV clip - no wrong names; one
of Chip's lines unsure. Re-run `score` after any re-enrollment or model
change. Liz isn't enrolled, so she's treated like any other voice.

**Runtime wiring — 2026-10-21**: `coordinator.py` scores each
utterance on a worker thread while Whisper transcribes it (about 0.1s
against STT's 0.5-0.8s, so no added wait), and every line sent to Haiku
starts with `[voice: Name]` or `[voice: unknown]`. Unrecognized lines
are marked, not left bare: bare lines let Haiku carry the last name
forward and file a new speaker's memory under it. `identity.md` tells
Jack to use the name for the honorific, never mention the note, and on
`[voice: unknown]` ask who's speaking before promising to remember
anything about them. `--no-speaker-id` turns it off (no notes at all);
it's also off if nobody is enrolled. Memory filing is still Haiku's
call, guided by the note - not enforced in code.

**Interfaces**: reads VAD-segmented audio alongside
[STT](#42-speech-to-text-stt) — the XVF3800's mic array is already
electrically usable for this, see [3.2](#32-seeed-respeaker-xvf3800);
resolves a speaker identity for the [Conversation
Orchestrator](#43-conversation-orchestrator) to use when addressing
[Memory Subsystem](#45-memory-subsystem) facts.

### 4.16 Runtime Integration (End-to-End Turn)

History: [log.md#416-runtime-integration-end-to-end-turn](log.md#416-runtime-integration-end-to-end-turn).

**Status: Designed 2026-09-25; build steps 1-7 implemented** — the
full thread set now runs together: `playback.py`, `capture.py`,
`listener.py`, `stt.py`, `coordinator.py`, `tts.py`, `serial_link.py`,
`motion.py`. First live voice conversations 2026-09-25. Beak-sync
(step 6) and Motion/the state machine (step 7, 2026-10-07) are wired
into `coordinator.py`'s live loop behind `--port`/`--dry-run` — see
[4.8](#48-beak-sync-rms-envelope-extraction) and
[4.11](#411-sleep-mode-state-machine). Still open: real wake-word
models (GPU-blocked, keyboard stand-ins remain) and a live voice
conversation actually exercising a `MODE:` transition or beak-sync
together (tested separately so far, not confirmed together by ear/eye
in one run).

**Description**: how the modules in 4.1–4.15 run together as one
program. Each module section above states its own interfaces; this
section describes a whole turn from start to finish, and which part of
the program owns each shared resource.

**Process model — decided 2026-09-25**: one Python process with a small
fixed set of long-lived threads, each owning one resource, handing data
to each other only through thread-safe queues (no shared mutable state
beyond the current mode). Heavy compute (whisper.cpp, openWakeWord,
TTS) runs inside native libraries that release Python's interpreter
lock, so threads genuinely run in parallel where it matters.

```
 mic ─► Capture ─► Listener ─► Coordinator ─► TTS ─► Playback ─► speaker
          (a)   frames (b) events (c)  sentences (d) audio (e)
                                  │                    ▲    │ b<BB>
                                  │ mode    idle clips │    ▼
                                  └──► Motion & idle ──┘  Serial ─► Arduino
                                           (g) ── p/r/y/t/s ─► writer (f)
```

**Threads and what each owns:**

- **(a) Capture** — sole reader of the XVF3800's capture device (fixed
  16kHz/S16_LE/2ch, see [3.2](#32-seeed-respeaker-xvf3800)). Keeps one
  of the two channels (which one carries the XVF3800's processed voice
  output is not yet determined — a record-and-compare test) and emits
  mono 80ms frames (1280 samples, openWakeWord's native frame size) to
  the Listener. **Channel 1 chosen 2026-09-25**: channel 0 is more
  heavily processed (automatic gain drove a normal speaking voice into
  digital clipping, and noise suppression gates the background after
  speech); channel 1 has steady levels and headroom, and sounded cleaner
  by ear. Seeed's documentation of what each channel carries is still
  missing (see CLAUDE.md work list item 7). Never stops reading, even while input is being ignored,
  so the device buffer can't overrun.
- **(b) Listener** — turns frames into events for the Coordinator.
  Behavior depends on the current mode: in Off Watch/Asleep it runs
  [openWakeWord](#41-wake-word-spotter) and posts *wake* or
  *sleep-phrase* events; in On Watch it runs
  [Silero VAD](#42-speech-to-text-stt), assembles one complete utterance
  (including a short pre-roll buffer, so the first syllable isn't
  clipped by VAD's detection lag), and posts it as an *utterance* event.
  **Turn-taking, not barge-in (decided 2026-09-25)**: while anything is
  playing, and for a short hold-off after playback ends (room echo
  tail, length to be tuned), the Listener discards frames rather than
  acting on them — in every mode, including idle clips in Off Watch.
  Interruption is a possible later addition once AEC has been validated
  on the mounted board (see [Possible Future
  Enhancements](#6-possible-future-enhancements)).
- **(c) Coordinator** (main thread) — owns the mode (the
  [Sleep-Mode State Machine](#411-sleep-mode-state-machine)) and runs
  the On Watch turn in sequence, blocking while it works (nothing else
  needs it meanwhile, since the Listener is ignoring input while Jack
  speaks):
  1. utterance → [STT](#42-speech-to-text-stt) (whisper.cpp + its
     confidence thresholds). A reject plays an in-character "say again"
     clip instead of calling Haiku.
  2. (later) same utterance audio → [speaker ID](#415-speaker-recognition-voice-id).
  3. transcript → the [Conversation Orchestrator](#43-conversation-orchestrator)'s
     turn function → spoken reply + optional `MEMORY:` proposal +
     optional end-session/nap meta-tag (the meta-tag isn't implemented
     yet in `orchestrate.py`). Memory is saved here, in orchestration
     code, as today.
  4. spoken reply → split into sentences → queued to TTS.
  5. if the reply carried a meta-tag, switch mode once its playback
     finishes; otherwise start On Watch's 2-minute no-prompt timer when
     the last sentence finishes playing (per 4.11).
  The orchestrator's per-turn logic, currently inline in
  `orchestrate.py`'s `main()`, gets factored into a callable turn
  function; the text CLI stays as a thin wrapper around it for testing
  without audio.
- **(d) TTS** — takes sentences one at a time, synthesizes each, and
  resamples to the canonical 16kHz mono (see
  [4.7](#47-text-to-speech-tts)), queuing each finished sentence to
  Playback. **Sentence by sentence (decided 2026-09-25)**: sentence 1
  starts playing while sentence 2 is being synthesized, so the wait
  before Jack starts talking is roughly one sentence's synthesis time,
  not the whole reply's. **First sentence split (2026-10-15)**: a long
  first sentence (10+ words) is spoken as two pieces at its earliest
  natural break (comma, dash, etc.) that leaves the second piece short
  enough to synthesize while the first plays
  (`tts.split_first_sentence()`), so the wait is one *piece's* synthesis
  time; the join is inaudible in practice.
- **(e) Playback** — sole writer to the XVF3800's playback device. Takes
  mono 16kHz buffers from any source (TTS sentences, idle clips, canned
  clips) through one queue and plays them in order. Per output block it
  applies the output gain cap (see below), computes the
  [beak-sync](#48-beak-sync-rms-envelope-extraction) RMS value and sends
  a `b<BB>` command to the Serial writer, then duplicates mono to the
  device's 2 channels and writes it — the "one shared step at the ALSA
  write" from 4.7, and the one place every played sound passes through.
  Beak commands are delayed by the measured device output latency so
  the beak moves when the sound actually leaves the speaker
  (calibrated with `AlignmentTone.wav`). Posts *playback started* and
  *playback finished* events, which drive the Listener's gating and the
  Coordinator's timers.
- **(f) Serial writer** — sole owner of the Arduino serial port. Accepts
  command strings from Playback (beak) and Motion (head) and writes
  them. Beak commands go through a small bounded FIFO delay line
  (oldest-sent-first), dropping only the oldest if it ever backs up
  past capacity — a single "latest wins" slot was tried first and found
  to never send anything at all against a continuous 50Hz stream (see
  [4.8](#48-beak-sync-rms-envelope-extraction)'s history for why).
  **Done** — `serial_link.py`'s `SerialWriter`; the Motion/head path
  (`send_head()`, an ordinary FIFO) is used by Motion as of build step 7.
- **(g) Motion & idle** — runs the current mode's gesture behavior from
  [gesture-catalog.yaml](gesture-catalog.yaml) (the ambient/excursion
  loops, ported from `exercise_hardware.py`'s already hardware-validated
  logic) and, in Off Watch/Asleep, schedules idle clips into the
  Playback queue per [4.10](#410-idle-and-ambient-audio-player). Later,
  DoA-driven baseline yaw ([4.9](#49-direction-of-arrival-doa-reader))
  feeds in here. Switches catalogs when the Coordinator changes mode
  (`set_mode()`, called from every transition method). **Done** —
  `motion.py`; On Watch's conversation/DoA/emotion-triggered excursions
  are the one piece not implemented yet (ambient-only for now).

**Output gain — decided 2026-10-06**: Playback applies `OUTPUT_GAIN_DB`
(`0.0` — no digital attenuation) with the XVF3800's ALSA `PCM Playback
Volume` at max (60/60); headroom is handled by the external amp (see
[3.3](#33-speaker)) at a fixed strap-pin gain, not a digital cap.
[Open Issues](#5-open-issues) issue 26 is resolved; this supersedes the
interim −10dB cap used before the amp was wired.

**First build — a stand-in for the wake word**: until the custom
openWakeWord models for "Ahoy, Captain Jack" and "Goodnight, Jack" are
trained (see [4.1](#41-wake-word-spotter)), a keyboard trigger (Enter
in the terminal) posts the same *wake* event the Listener would. Because
it's just another source of the same event, swapping in the real
spotter later changes nothing downstream.

**Build order** (each step runnable and testable on its own):
1. Playback thread: gain cap + mono→2ch; play a `wavFiles/` clip.
   **Done** — `playback.py` (PortAudio via `sounddevice`, callback
   mode, 20ms blocks).
2. Capture thread; determine which of the two capture channels to use.
   **Done** — `capture.py`, channel 1. Runs alongside Playback on the
   same board, sharing one stream clock.
3. Listener VAD + whisper.cpp: print transcripts of spoken utterances.
   **Done** — `listener.py` + `stt.py`; `listener.py` run standalone
   beeps when it starts listening, and the Listener stays deaf while
   the beep plays (the turn-taking gate, working end to end).
4. Coordinator with the keyboard wake stand-in: speak → transcript →
   Haiku turn → printed reply (orchestrator turn function factored out).
   **Done** — `coordinator.py`; `orchestrate.py`'s turn logic is now
   `take_turn()`. Whisper gets a spelling hint naming the household
   members from `memory.md` ("Kath's", not "Cat's"). `--scratch-memory`
   runs against a temporary copy of `memory/` for testing.
5. TTS thread (`kokoro-pi` to start, pending the bake-off), sentence by
   sentence — the thin end-to-end voice loop is complete here.
   **Done** — `tts.py`; two live conversations. Delay from end of speech
   to Jack's first sound: 2.6–3.8s (end-pointing ~0.7s, Whisper ~0.5s,
   Haiku ~1.1–1.9s, first sentence's synthesis), 1.75s for the local
   "say again" line. Streaming Haiku's reply into TTS (2026-10-12,
   `orchestrate.py`'s `stream_turn()`, see [4.3](#43-conversation-orchestrator))
   cuts this further for any reply with 2+ sentences, by starting
   synthesis of the first one while Haiku is still generating the rest -
   automated-tested (`tests/test_streaming_reply.py`), real-device
   latency improvement still to be confirmed live.
6. Beak-sync in Playback + Serial writer. **Done** — `serial_link.py`
   (the Serial writer, a bounded FIFO delay line for beak commands) and
   beak-sync in
   `playback.py` (RMS envelope → beak angle, timed against the block's
   dac_time). Automatic tests pass (`tests/test_beak_sync.py`);
   `ALIGNMENT_FUDGE_S` is now measured against the real bird (see
   [4.8](#48-beak-sync-rms-envelope-extraction)).
7. Motion & idle thread, state machine and timeouts, real wake-word
   models. **Done (2026-10-07) except real wake-word models** —
   `motion.py` (ported from `exercise_hardware.py`, live-watched against
   the real bird) and the full state machine
   ([4.11](#411-sleep-mode-state-machine)) are both wired into
   `coordinator.py` behind `--port`/`--dry-run`, so the no-hardware test
   suite is unaffected. Real wake-word models remain GPU-blocked; the
   keyboard stand-ins (Enter / typing `sleep`) cover both fixed phrases
   until then.

**Interfaces**: this section *is* the wiring between 4.1–4.15; each
module's own Interfaces paragraph remains the source for what it
consumes and produces.

### 4.17 Running at Boot

History: [log.md#417-running-at-boot](log.md#417-running-at-boot).

**Status: Built, enabled and live-confirmed 2026-11-09** (reboot
starts Jack by itself; a 5s button hold powers the Pi off cleanly).
CLAUDE.md work list item 11; decisions are Chip's, 2026-11-09).

**Description**: the Pi boots to the console (no desktop) and systemd
starts Jack (`deploy/captain-jack.service`, user `chips`). Pieces:

- **Separate checkout**: the service runs `~/jack-live`, a clone of the
  GitHub repo with its own `venv/` and a copy of `models/`, so a
  half-finished edit in the dev tree never goes live. Updating Jack is
  an explicit `git pull` there (it only sees what's been pushed - the
  push stays the review step) and `sudo systemctl restart captain-jack`;
  a `requirements.txt` change also needs `venv/bin/pip install -r
  requirements.txt` there.
- **Live data** lives in `~/jack-data` ([4.5](#45-memory-subsystem)),
  shared by both checkouts, plus `jack.env`: the API keys, mode 600, read
  by the service as its environment (the keys also stay in `~/.bashrc`
  for dev runs - replace both when one expires).
- **Start-up order**: after `network-online.target`, but
  `deploy/wait-for-jack.sh` does the real waiting: up to 60s for the
  Arduino (`/dev/serial/by-id/...`) and the XVF3800 sound card (failing
  the start if either never appears, so it's retried), then up to 45s for
  the clock to sync - after that Jack starts anyway. He never waits for
  the internet.
- **Boot state** (`coordinator.py --boot`): local time 22:00-06:00, or a
  clock that hasn't synced (no RTC battery, so the hour can't be
  trusted), starts Asleep with a silent stretch then the settle-in;
  otherwise Off Watch with a squawk 12dB under normal and a stretch, so
  you know he's up. `--boot` also drops the keyboard stand-ins: the wake
  phrase is the only way in.
- **Restarts**: on a crash only, 30s apart - an Arduino reset within
  seconds of the last one snaps the head (Done-so-far item 45). A
  SIGTERM (`systemctl stop`, `sudo poweroff`) does the clean stop, head
  to rest.
- **Shutdown**: exit 42 ([4.11](#411-sleep-mode-state-machine)
  "Shutdown") is a success that is never restarted, and the unit's
  `ExecStopPost` powers the Pi off.
- **Internet down**: Jack still starts and runs (wake, sleep, idle clips,
  STT and TTS are all local); a turn whose Haiku call fails with nothing
  yet spoken gets an in-character line (`OFFLINE_LINE`) instead of
  silence.
- **API key rejected or account empty** (Chip, 2026-12-08; `apicheck.py`):
  told apart from a network blip, since retrying can't fix them.
  `apicheck.classify()`: 401/403 = key, a 400 about the credit balance =
  credit, all else transient. A failed turn then says `KEY_LINE` ("...
  Tell Chip me key needs seeing to") or `CREDIT_LINE` instead of
  `OFFLINE_LINE`, and journals a marked `[api] KEY REJECTED` / `[api] OUT
  OF CREDIT` line. `KeyWatch` also checks the key at startup and daily at
  10:00 (the model-list call - free, fails the same way): a bad result is
  journaled every time and said aloud only in Off Watch outside quiet
  hours; a network failure there says nothing; a later good result is
  journaled as recovered. `--no-key-check` turns the watch off. An
  in-persona backup to Anthropic's own expiry emails.
- **Dev mode**: `sudo systemctl stop captain-jack` (Jack holds the audio
  device and serial port exclusively, so every dev tool needs him
  stopped); `touch ~/jack-data/dev-mode` also skips him at boot, for when
  he misbehaves at start-up.
- **Logs**: stdout to journald (`journalctl -u captain-jack`), for
  debugging only - Jack never reads them. Raspberry Pi OS keeps the
  journal in RAM; `deploy/journald-captain-jack.conf` makes it persistent,
  7 days, capped at 200MB.
- **Install**: `sudo deploy/install.sh [--now]` copies the units and
  journald drop-in into `/etc`, enables the service and starts the
  backup timer.

- **After shutdown**: the servos hold the rest pose. Halting the Pi cuts
  no power (Pi, Arduino, servo supply), and the Arduino isn't reset, so
  it keeps the clean stop's last command. Full power-off is at the mains.
- **Backups** (2026-11-09, both layers set up and working): two layers, for two ways to lose
  `memory.md`.
  - *On the Pi, against bad saves*: `captain-jack-backup.timer` runs
    `deploy/backup-jack-data.sh` daily at 03:30 (or at the next boot if
    the Pi was off then, after the clock syncs). It copies `memory.md`
    and `voiceprints/` to `~/jack-data/backups/<date>_<time>/`, only when
    something changed since the newest snapshot, and keeps the newest 30.
    `jack.env` is left out (keys can be reissued). Each snapshot is built
    in a temp dir and renamed into place. A snapshot is ~2.4MB (the
    voiceprints include their enrollment WAVs). Restore: stop Jack, copy
    the file back, start Jack.
  - *On Chip's desktop, against the SD card dying*: a Windows scheduled
    task runs `deploy/windows/pull-jack-backups.cmd` daily, which fetches
    `backups/` over SSH as a tar stream and unpacks it into
    `E:\captain-jack-backups` (outside the repo clone - private data),
    logging to `pull-log.txt` there. If the Pi is off, it fails and logs;
    the next day catches up. The desktop keeps every snapshot it sees.
  - *The desktop's key is least-privilege* (the `.cmd` passes `ssh -T`: no terminal is asked for, so `restrict` has none to refuse): its line in the Pi's
    `~/.ssh/authorized_keys` is
    `command="tar -C /home/chips/jack-data -cf - backups",restrict ssh-ed25519 ... jack-backup-pull`,
    so it can fetch the backups and nothing else - no shell, no
    forwarding. Household facts never leave the house (no GitHub).
  - *One-time desktop setup*: `ssh-keygen -t ed25519 -f
    %USERPROFILE%\.ssh\jack_backup_pull -N "" -C jack-backup-pull`; put
    the `.pub` on the Pi with the restricted line above; copy the `.cmd`
    to `E:\captain-jack-backups`, set `HOST` there, run it once by hand,
    then schedule that copy daily with "run as soon as possible after a
    missed start".

**Interfaces**: systemd runs `coordinator.py --boot --port ...`;
coordinator exit codes: 0 clean stop, 42 power off, anything else a crash.

## 5. Open Issues

History: [log.md#open-issues-history](log.md#open-issues-history).

Full resolution history, rationale, and alternatives considered for every
issue below — including the ones still marked open here — live there,
keyed by issue number. Issue numbers are permanent identifiers, assigned
once and never reused or renumbered; a resolved issue keeps its number
and is tagged **[RESOLVED]** in place.

1. Resolving who's speaking uses a three-tier priority: (1) voice ID —
  preferred; implemented and wired into `coordinator.py` 2026-10-21
  (TitaNet-small, calibrated on Chip's and Kath's conversational lines,
  see [4.15](#415-speaker-recognition-voice-id)); (2) explicit self-identification — today's working
  fallback, fail-closed by design, workable but untested against real
  conversation at length; (3) contextual inference — not implemented, in
  tension with the project's fail-closed memory principle, the riskiest
  tier. **Left open**: whether tier 1 works well enough that tiers 2–3
  rarely matter in practice is an empirical question for the XVF3800
  test, not a design question. History: [log.md#issue-1](log.md#issue-1).
2. **[RESOLVED]** Persona and Identity Prompt was a minimal stub, missing
  backstory, pirate speech style, deference protocol, and
  conversational-intensity fade. History: [log.md#issue-2](log.md#issue-2).
3. Gendered deference phrasing ("Captain" vs. "Mistress") is resolved via
  explicit, hand-set `gender`/`honorific` facts in `memory.md`, independent
  of each other (Jack never proposes or infers either) — default
  honorific for anyone unset is the gender-neutral "Matey." **Left open**,
  a genuinely harder question Chip is still thinking through: even given
  only as an explicit, narrowly-instructed fact, does gender still leak
  into broader conversational tone/word choice no instruction ever asked
  for? A real, not fully predictable LLM-behavior question — Liz's case is
  a live, deliberate test of exactly this, not yet observed in practice.
  History: [log.md#issue-3](log.md#issue-3).
4. **[RESOLVED]** No memory category existed for location/environment or
  appointment/calendar facts, though [Use Cases
  2.3](#23-environmental-and-self-awareness) and
  [2.7](#27-personalized-memory) assume Jack tracks both. History:
  [log.md#issue-4](log.md#issue-4).
5. Off Watch/Asleep behavior design: transition logic and each mode's
  behavior-loop mechanism are both designed (ambient/excursion model for
  Off Watch/On Watch, plain sequence for Asleep — see
  [4.10](#410-idle-and-ambient-audio-player)/[4.11](#411-sleep-mode-state-machine)).
  **Left open**: Off Watch's excursion-frequency tuning, and none of this
  (transitions, ambient/excursion engine, or gesture catalog) is
  implemented in code yet — only On Watch's conversation loop is. History:
  [log.md#issue-5](log.md#issue-5).
6. **[RESOLVED]** Wake word, end-session phrase, and go-to-sleep phrase
  were all unchosen — no mode-transition trigger existed. History:
  [log.md#issue-6](log.md#issue-6).
7. **[RESOLVED]** Gesture storage location (Arduino-resident vs.
  Pi-composed primitive sequences) was unresolved, blocking a final
  [serial protocol](#413-pi-to-arduino-serial-link) spec. History:
  [log.md#issue-7](log.md#issue-7).
8. **[RESOLVED]** Beak-easing ownership (Pi's RMS extraction vs. the
  Arduino's easing library vs. both vs. neither) was unresolved. History:
  [log.md#issue-8](log.md#issue-8).
9. **[RESOLVED]** The [Pi→Arduino serial
  framing](#413-pi-to-arduino-serial-link) had two unreconciled
  descriptions, plus open questions on ACK/retry, per-axis offsets, and
  worst-case transmission time. History: [log.md#issue-9](log.md#issue-9).
10. **[RESOLVED 2026-10-18]** [Home-Automation Tool Schema](#46-home-automation-tool-schema)
  is wired into `orchestrate.py` (`home.py`).
11. **[RESOLVED 2026-10-19]** Minoston's integration path - moot: Minoston
  dropped from the project. History: [log.md#issue-11](log.md#issue-11).
12. **[RESOLVED 2026-10-18]** The per-outlet "automation-safe" allowlist is
  the inventory CSV's `Jack controls` column, per
  [home-automation-allowlist.md](home-automation-allowlist.md#switched-outlets).
13. Numeric safety bounds (thermostat clamp range, irrigation max duration)
  are marked TBD in
  [home-automation-allowlist.md](home-automation-allowlist.md).
  Thermostat is moot for now (excluded, 2026-10-18); irrigation cap set
  to 5 minutes per run (Chip, 2026-10-18; `MAX_ZONE_MINUTES` in `home.py`).
14. Automation authoring — both vendor-executed schedules and Jack-sensed/
  Jack-executed triggers (see [Use Case 2.6](#26-home-automation)) — is
  deferred with no allowlist of its own.
15. Test coverage is short of "one test per use case and per functional
  block" per the goals document — [tests.md](tests.md) exists with its
  first test (the `home` memory tag), but most implemented blocks (memory
  save/dedup beyond `home`, the orchestrator's conversation loop, persona/
  identity behavior) have none yet. History:
  [log.md#issue-15](log.md#issue-15).
16. **Narrowed 2026-09-23**: wake-word engine (openWakeWord) and STT engine
  (Whisper via `whisper.cpp` + Silero VAD; model size tiny vs. base still
  pending on-device experimentation) are now chosen — see
  [4.1](#41-wake-word-spotter)/[4.2](#42-speech-to-text-stt). **Narrowed
  further, same day**: TTS candidates narrowed to `kokoro-pi` vs.
  Supertonic-3 (see [4.7](#47-text-to-speech-tts)); plan of record is an
  empirical bake-off on the real Pi, judged primarily on voice quality
  per Chip's call, once the speaker is wired. **Unblocked 2026-09-25**:
  speaker wired and playing. **Left open**: which of the two wins the
  bake-off — `kokoro-pi` is in place and sounds good (see
  [4.7](#47-text-to-speech-tts)), so running the bake-off is now
  optional rather than required; issue 26's output headroom (which would
  have muddied the comparison) is resolved, so nothing blocks it if
  Chip still wants to run it.
  History:
  [log.md#issue-16](log.md#issue-16).
17. **[RESOLVED]** Idle-audio-on-Pi tradeoff (ambient sound depends on the
  Pi being up, unlike the removed MY1690-on-Arduino design) was noted,
  unmitigated. History: [log.md#issue-17](log.md#issue-17).
18. **[RESOLVED]** Conversational-privacy/oversharing risk (a fact told by
  one household member surfacing in front of another) was listed as an
  open design question. History: [log.md#issue-18](log.md#issue-18).
19. **[RESOLVED]** The scope of "anything Haiku can do" beyond home
  automation was explicitly undefined in the goals document. History:
  [log.md#issue-19](log.md#issue-19).
20. **[RESOLVED]** Speculative scenarios (Alexa flirtation, community-
  lecture demo) were recorded but unscoped. History:
  [log.md#issue-20](log.md#issue-20).
21. **[RESOLVED]** Servo-only firmware needed to be written for the new
  Arduino Uno; couldn't be validated against real actuation until the
  board was wired to the head/beak servos. History:
  [log.md#issue-21](log.md#issue-21).
22. **Downgraded 2026-09-14, low risk per analysis, not closed** (pending
  empirical confirmation): the ATmega328P runs at 16MHz with a hardware
  8-bit multiplier; only 3 servos need easing math per update (pitch/
  roll/yaw — beak has none, per issue 8); a cubic-easing evaluation per
  axis kept to integer math (already the plan, per
  [Arduino-command-structure.md](archive/Arduino-command-structure-2026-10-10.md)) is on the
  order of tens of cycles — call it 100-300 cycles for all three, roughly
  10-20 microseconds. Even 10x pessimistic, that's under 1% of the 20ms
  (20,000 microsecond) budget; PWM generation itself runs on a hardware
  timer interrupt, not the main loop, and serial reception is
  interrupt-driven rather than blocking. Separately, 20ms is a 50Hz
  update rate — comfortably above typical human motion-smoothness
  perception thresholds (better than standard 24-30fps video), so there's
  good general reason to expect it reads as smooth. What this reasoning
  can't settle: whether a specific easing curve/timing/amplitude choice
  actually looks *lifelike* — that's a tuning judgment only real servo
  motion can confirm, once the board is wired (see
  [Open Issues](#5-open-issues) issue 21).
23. **[RESOLVED]** No memory category existed for appointment/calendar
  facts, split from issue 4. History:
  [log.md#issue-23](log.md#issue-23).
24. Gesture interruptibility/preemption vs. queuing, and layering/
  blending, are undesigned — purely a Pi-side
  [Gesture Engine](#412-gesture-engine-and-catalog) question, not a
  link/firmware-level one (per issue 7). **Resolved for Asleep**
  specifically — its [behavior loop](#410-idle-and-ambient-audio-player)
  is a plain sequence with no concurrency. Off Watch's ambient/excursion
  loop is also sequential, not concurrent, so it doesn't reopen this
  issue either (see [4.12](#412-gesture-engine-and-catalog)). **Left
  open** for On Watch, where true simultaneous layering/blending is
  still a live question. History: [log.md#issue-24](log.md#issue-24).
25. Small-amplitude, slow gestures (e.g. `id-idle-breathing`'s 5° pitch
  swing over 2000ms) visibly move in discrete steps on the real bird
  rather than gliding smoothly — root-caused to servo pulse-width
  resolution (~10.4 microseconds of pulse width per commanded degree on
  the pitch servo tested), not an easing bug; a real amplitude/duration/
  stepped-look design tradeoff, not a code fix. **Resolved for
  `id-idle-breathing`** via an asymmetric swing (+13°/-28°, ~41° total)
  at 1600ms, confirmed smooth on the real bird; its roll flourish was
  dropped rather than scaled up. **Left open**: `sl-idle-breathing-quiet`
  (Asleep), `sl-snore`, and other single-digit-degree/multi-second
  gestures haven't been retuned — Asleep's case is sharper, since it
  should read *quieter and slower* than Off Watch, cutting against the
  amplitude/duration fix. History: [log.md#issue-25](log.md#issue-25).
26. **[RESOLVED]** Speaker output headroom: the XVF3800's onboard amp
  clipped above roughly −10dBFS, well below where `wavFiles/` clips and
  TTS output peak. Fixed with an external amp fed from the XVF3800's
  3.5mm jack, set to the lowest of its 4 strap-pin gain settings — clean
  and adequately loud at full digital scale; the interim −10dB digital
  gain cap in [4.16](#416-runtime-integration-end-to-end-turn) is removed.
  History: [log.md#issue-26](log.md#issue-26).

## 6. Possible Future Enhancements

Ideas noted as worth doing eventually, deliberately not designed or
scheduled now — distinct from [Open Issues](#5-open-issues), which are
gaps or conflicts that need resolving, not optional extras.

1. **Volatile/overwrite-style memory.** Every current memory category
   (`household:<Name>`, `joke`, `automation`, `home`) is append-only —
   dated facts accumulate and old ones stay true forever, which fits all
   four. "Current location" (the perch is portable — see
   [Use Case 2.3](#23-environmental-and-self-awareness) and
   [Open Issues](#5-open-issues) issue 4) doesn't fit that pattern: it
   needs a single value that gets replaced on each update, not a growing
   log, or Jack will eventually treat a stale location as still current.
   Adding this well means a second save mechanism alongside the existing
   append-and-dedup one in `orchestrate.py` — worth designing as a general
   "current value" mechanism rather than a location-only special case,
   since other future volatile facts would hit the same problem.
2. **Secondary capabilities beyond home automation.** A brainstorm list,
   not a design — per
   [Goals and Objectives](#1-goals-and-objectives)/former
   [Open Issue](#5-open-issues) 19, none of this is scoped or scheduled:
   - Email reminders/notifications, given appropriate permissions —
     **deferred until much later, Chip's call 2026-09-14**, along with
     any calendar or financial account access/interaction. Not rejected
     outright, just far enough out that they're not worth designing
     against yet.
   - Appointment/calendar awareness (former
     [Open Issue](#5-open-issues) 23) — no memory-allowlist tag or schema
     exists for it, though [Use Case 2.7](#27-personalized-memory)
     assumes Jack tracks it; same deferral as above. **Closed as an Open
     Issue 2026-09-14, Chip's call**: keeping the current feature set
     focused gives a better chance of actually finishing it — whether
     this ends up as a new memory tag or an actual tool Jack calls,
     either is more scope than is worth taking on now.
   - Proactive mid-session behavior — Jack bringing up something on his
     own (a reminder, a follow-up) rather than only ever responding. Not
     deferred the same way as the above — just unscoped.
3. **Speculative demo scenarios.** Recorded for continuity, not designed
   or scheduled — see
   [Use Case 2.8](#28-deferred-and-speculative-scenarios)/former
   [Open Issue](#5-open-issues) 20. Discussed 2026-09-14:
   - **Alexa flirtation easter egg**: cheapest version is a scripted
     one-liner in the existing idle-audio catalog
     ([4.10](#410-idle-and-ambient-audio-player)) — needs no new
     capability. Concrete risk: if the line literally says "Alexa" as
     its first word, a real Amazon Echo in the house could start
     listening/responding to it as its actual wake word, turning the
     joke into Jack accidentally addressing a real device — write around
     that, or test against a real Echo before shipping. If the intent is
     instead for Jack to notice a lull and speak up unprompted, that's
     the same "proactive mid-session behavior" idea already listed in
     item 2 above, not a separate problem.
   - **Community lecture demo**: three concrete issues, not just
     undiscussed:
     - Network provisioning is a real failure mode, not just a TBD —
       there's no on-device WiFi UI (SSH or a keyboard/monitor only),
       and a venue's captive-portal guest WiFi can't be completed
       headless at all. A live demo depending on venue WiFi risks
       silent API failure on stage; default to a cellular hotspot as
       the plan, not a fallback.
     - `orchestrate.py`'s `MAX_TOKENS = 1024` caps every reply to
       roughly 750-800 words — incompatible with sustained monologue
       delivery as-is. Would need either raising it (cost/latency
       tradeoff) or restructuring into a scripted multi-turn sequence,
       which undercuts the "lecture" format the idea was going for.
     - Interacts with [Open Issues](#5-open-issues) issue 18 (closed):
       that closure accepted conversational-privacy risk in a
       *household* context. A public audience of strangers is a
       different blast radius for the same risk (a household joke or
       health detail surfacing to a room of strangers) — worth its own
       narrow mitigation (e.g. a blank/demo `memory.md` for public
       appearances) if this is ever actually scheduled, not a reason to
       reopen issue 18 generally.
4. **Trim the ServoEasing library to just the algorithm(s) actually used.**
   Noted 2026-09-14, per [Open Issues](#5-open-issues) issue 21. The
   installed library (see
   [Arduino Servo Controller](#34-arduino-servo-controller)) bundles
   multiple easing algorithms (e.g. bounce) when Jack's head motion will
   realistically only ever use one or two — carrying the rest costs
   Arduino flash/memory for no benefit, and may slow per-update easing
   math too. Sequencing matters here: get the sketch running against the
   stock, known-good library first (Chip's task — see issue 21); only
   once real use has settled which algorithm(s) to keep does trimming
   make sense. A good task to hand to Claude: fork a local copy of the
   ServoEasing repo and strip everything not in use.
5. **Barge-in (interrupting Jack mid-reply).** Set aside 2026-09-25 in
   favor of strict turn-taking for the first build (see
   [4.16](#416-runtime-integration-end-to-end-turn)). Letting a household
   member cut Jack off mid-sentence would feel more natural, but it
   depends on AEC keeping Jack's own voice out of the mic well enough
   that he doesn't interrupt himself — not validated until the board is
   mounted — and adds cancel/cleanup paths through TTS, Playback, and
   beak-sync. Revisit after AEC validation.
6. **Stage directions as gesture cues.** Haiku naturally writes stage
   directions (`*squawks and bobs head*`, `*ruffles feathers*`) — first
   seen 2026-09-25 in voice testing. They're banned for now by
   `identity.md`'s "Speaking aloud" section, because TTS would read them
   out. Chip wants them back when gesture work resumes: a small fixed
   set of action tags that the orchestrator strips from the spoken text
   and turns into real gestures from
   [gesture-catalog.yaml](gesture-catalog.yaml) (see
   [4.12](#412-gesture-engine-and-catalog)), timed to where they fall in
   the reply. Needs its own design: the tag vocabulary, the syntax
   (distinct from markdown emphasis), and how a mid-reply gesture lines
   up with sentence-by-sentence TTS.
7. **Scene activation (home automation).** The allowlist already scopes
   it - activate an existing vendor scene by name, never create or edit
   one - but it was deferred 2026-10-18 rather than built with the rest
   of [4.6](#46-home-automation-tool-schema): Chip rarely uses scenes.
   Would be one more tool in `home.py`, listing each vendor's scenes
   (Tuya/Smart Life, Govee) the way devices are listed now.
