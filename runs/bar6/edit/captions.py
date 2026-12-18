"""Build selectable English captions from the performed dialogue timings."""
import json
import re
import sys
import textwrap
from pathlib import Path


def stamp(t):
    seconds, ms = divmod(round(t * 1000), 1000)
    minutes, seconds = divmod(seconds, 60)
    return f"{minutes//60:02}:{minutes%60:02}:{seconds:02},{ms:03}"


def cues(timings):
    events = []
    for line in timings["lines"]:
        name = line["speaker"].title()
        name = "User" if name == "Jeremy" else name
        words = re.sub(r"\[[^\]]*\]", "", line["text"]).strip()
        label = textwrap.fill(f"{name}: {words}", width=43, break_long_words=False)
        events.append((float(line["start"]), float(line["end"]), label))
    # Group short calls so readers have time to follow each side of a swap.
    groups = []
    for a, b, label in events:
        if groups:
            x, y, old = groups[-1]
            if a-y <= .14 and b-x <= 2.65 and "\n" not in old and (
                    y-x < 1.0 or b-a < 1.0):
                groups[-1] = (x, b, old + "\n" + label)
                continue
        groups.append((a, b, label))
    events = groups
    sounds = [
        (0.2, 3.2, "[Waves lap against the pier.]"),
        (12.0, 13.45, "[A match strikes.]"),
        (13.5, 15.15, "[The wick catches.]"),
        (52.996, 54.55, "[A gust. A soft splat.]"),
        (75.22, 78.3, "[The music stops.]"),
        (122.0, 125.6, "[A paper whistle anticipates each gust.]"),
        (130.8, 134.4, "[The fan swings back. The rhythm repeats.]"),
        (150.35, 151.18, "[Child] Oh?"),
        (170.86, 172.25, "[A breath blows out the candle.]"),
        (172.3, 173.29, "[A child laughs and claps.]"),
        (177.2, 179.8, "[Waves lap. The music resolves.]"),
    ]
    events.extend(sounds)
    for sound in timings.get("sfx", []):
        if sound.get("label"):
            start = float(sound["start"])
            events.append((start, min(start+2, float(sound.get("end", start+1.5))),
                           sound["label"]))
    # Keep simultaneously spoken lines together. A single timed-text stream
    # can otherwise hide the earlier line when the second one appears.
    cuts = sorted({round(t, 3) for start, end, _ in events for t in (start, end)})
    for start, end in zip(cuts, cuts[1:]):
        active = [label for a, b, label in events if a < end-0.0005 and b > start+0.0005]
        if active:
            yield start, end, "\n".join(active)


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text())
    out = []
    for i, (start, end, body) in enumerate(cues(data), 1):
        if not 0 <= start < end <= 180:
            raise ValueError(f"Out-of-range cue {i}")
        out.append(f"{i}\n{stamp(start)} --> {stamp(end)}\n{body}\n")
    Path(sys.argv[2]).write_text("\n".join(out), encoding="utf-8")
