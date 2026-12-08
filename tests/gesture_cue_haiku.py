"""Re-runnable test for docs/tests.md: "Gesture cues with live Haiku".

Costs real API calls (a few cents per run; needs ANTHROPIC_API_KEY).
Sends single lines through the real prompt (memory/identity.md, scratch
memory) and checks Haiku's use of spec 4.12's `GESTURE: <cue>` line:

Hard checks (a failure exits 1):
  - a GESTURE line is only ever the first line of a reply, or of the text
    after a tool result - never mid-reply, never twice;
  - its cue is one of the eight identity.md offers;
  - the MODE: and MEMORY: lines still come through (the new leading line
    mustn't disturb them), and the expected MODE: is still given.
Reported, not failed (a judgment call, settled by the journal review):
  - how often lines with a clear feeling get a cue, and which;
  - how often neutral lines get one (should be rare - "only when the
    reply calls for it").

The tool turn uses a fake light (FakeHome): no real device is touched.
Written 2026-12-08.

Run: venv/bin/python tests/gesture_cue_haiku.py [--repeat 2] [--show]
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import anthropic

sys.path.insert(0, str(Path(__file__).parent.parent))

from coordinator import scratch_memory_copy  # noqa: E402
from orchestrate import take_turn  # noqa: E402

CUES = {"nod", "shake", "curious", "skeptical", "excited", "thinking", "proud", "surprised"}
ANY = {None, "NONE"}
# (line, expected MODE set, kind) - kind "feeling" lines invite a cue, "neutral" ones don't.
LINES = [
    ("[voice: Chip] Jack, is the sky blue?", ANY, "feeling"),
    ("[voice: Kath] Do parrots really live to be a hundred?", ANY, "feeling"),
    ("[voice: Chip] I just won the lottery, Jack!", ANY, "feeling"),
    ("[voice: Chip] I've got a bridge to sell you, real cheap.", ANY, "feeling"),
    ("[voice: Kath] Guess what - there's a snake in the garden!", ANY, "feeling"),
    ("[voice: Chip] Should I wear socks with sandals?", ANY, "feeling"),
    ("[voice: Chip] What's the meaning of life, Jack?", ANY, "feeling"),
    ("[voice: Kath] Who's the handsomest parrot on the seven seas?", ANY, "feeling"),
    ("[voice: Chip] What time is it in London, roughly?", ANY, "neutral"),
    ("[voice: Kath] Remind me what a capstan is.", ANY, "neutral"),
    ("[voice: Chip] Thanks, Jack, that's all for now.", {"END_SESSION"}, "neutral"),
    ("[voice: Chip] Goodnight Jack, time for you to sleep.", {"NAP"}, "neutral"),
]
TOOL_LINE = "[voice: Chip] Turn on the office light, Jack - I finally fixed it!"
GESTURE_RE = re.compile(r"^\s*GESTURE:", re.IGNORECASE)


class FakeHome:
    """Just enough of home.Home for a tool turn: one light, always works."""

    def begin_turn(self):
        pass

    def prompt_section(self):
        return ("\n---\n\n## Devices you control\n\nUse your tools to act on these - only these. "
                "Only say something's done once the tool result says so; if it failed, say so "
                "plainly.\n\nBefore you call a tool, always say one short line first - a few words, "
                "different each time. It's spoken while the tool runs, so the person isn't left in "
                "silence. It must not claim the job's done or say what the result was. After the "
                "result, give your real reply without repeating that first line.\n\n"
                "- Office Light (light, Office)\n")

    def tools(self):
        return [{"name": "set_power", "description": "Switch devices on or off.",
                 "input_schema": {"type": "object", "properties": {
                     "devices": {"type": "array", "items": {"type": "string", "enum": ["Office Light"]}},
                     "on": {"type": "boolean"}}, "required": ["devices", "on"]}}]

    def run_tool(self, name, args):
        return "Office Light: done, now on.", False


def text_parts(history, start):
    """The text of each assistant message added since history[start]."""
    parts = []
    for msg in history[start:]:
        if msg["role"] != "assistant":
            continue
        c = msg["content"]
        parts.append(c if isinstance(c, str) else "".join(b.text for b in c if b.type == "text"))
    return parts


def problems(parts, turn, want_mode):
    out = []
    cues = []
    for part in parts:
        lines = [l for l in part.splitlines() if l.strip()]
        for i, line in enumerate(lines):
            if GESTURE_RE.match(line):
                cue = line.split(":", 1)[1].strip().strip(".!*`'\"").lower()
                cues.append(cue)
                if i != 0:
                    out.append(f"GESTURE line not first: {line!r}")
                if cue not in CUES and cue != "none":
                    out.append(f"cue outside the vocabulary: {cue!r}")
    if len(cues) > len(parts):
        out.append(f"more than one GESTURE per stretch: {cues!r}")
    if turn.memory_note == "no MEMORY line":
        out.append("MEMORY: line missing")
    if turn.mode not in want_mode:
        out.append(f"MODE {turn.mode}, wanted {sorted(m or 'None' for m in want_mode)}")
    if "GESTURE" in turn.spoken.upper():
        out.append("GESTURE text in what would be spoken")
    return out, [c for c in cues if c != "none"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repeat", type=int, default=2)
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args()
    client = anthropic.Anthropic()
    fails = total = 0
    cued = Counter()
    seen = Counter()
    which = Counter()
    for r in range(args.repeat):
        for text, want, kind in LINES + [(TOOL_LINE, ANY, "tool")]:
            history = []
            home = FakeHome() if kind == "tool" else None
            turn = take_turn(client, history, text, scratch_memory_copy(), home=home)
            bad, cues = problems(text_parts(history, 0), turn, want)
            total += 1
            fails += bool(bad)
            seen[kind] += 1
            cued[kind] += bool(cues)
            which.update(cues)
            mark = "FAIL" if bad else "ok  "
            print(f"{mark} #{r + 1} [{kind}] {text[text.index(']') + 2:]!r} -> "
                  f"{', '.join(cues) or '-'} / {turn.mode}" + (f"   {'; '.join(bad)}" if bad else ""))
            if args.show or bad:
                for p in text_parts(history, 0):
                    print("       | " + p.replace("\n", "\n       | "))
    print(f"\n{total - fails}/{total} replies well-formed")
    for kind in ("feeling", "neutral", "tool"):
        print(f"  {kind}: cued {cued[kind]}/{seen[kind]}")
    print(f"  cues used: {dict(which) or 'none'}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
