"""Ondertitels en montagevoorstellen, bewerkt naar de MIT-versie van deadair.py."""

import html
import json
import math
import re

FILLER_ONLY = re.compile(
    r"^(?:[\s,.!?-]|\b(?:euh+|eh+|uhm+|eum+|um+|uh+|dus ja|allee|zeg maar|even kijken|"
    r"ok\u00e9|erm|ah+|hmm+|mm+|so|okay|ok|right|yeah|like|anyway|basically|actually|"
    r"you know|i mean|let me see|hold on)\b)+$",
    re.IGNORECASE,
)
SOUND_ONLY = re.compile(r"^\s*[\[(][^\])]*[\])]\s*$")  # [Music], (laughs)
CUE = re.compile(r"(\d[\d:.,]*)\s*-->\s*(\d[\d:.,]*)")
SBV = re.compile(r"^\s*(\d+:\d{2}:\d{2}\.\d+),(\d+:\d{2}:\d{2}\.\d+)\s*$")
STAMP = re.compile(r"^\s*\[?((?:\d{1,2}:)?\d{1,2}:\d{2})\]?\s*$")
STAMP_LEAD = re.compile(
    r"^\s*\[?((?:\d{1,2}:)?\d{1,2}:\d{2})\]?\s*[-:\u2013\u2014]?\s+(\S.*)$"
)
SPOKEN_TIME = re.compile(
    r"^\d+ (uur|minuten?|seconden?|hours?|minutes?|seconds?)(,? \d+ (uur|minuten?|seconden?|hours?|minutes?|seconds?))*$",
    re.IGNORECASE,
)
TAG = re.compile(r"<[^>]*>")
WORDS_PER_SECOND = 2.5  # 150 words a minute, for the last line of a pasted transcript
MIN_CUT = 0.1


def parse_ts(s):
    """'00:01:02,500', '01:02.5', '1:02' or '62.5' -> seconds."""
    p = s.strip().replace(",", ".").split(":")
    if (
        len(p) > 3
        or (len(p) > 1 and not 0 <= float(p[-1]) < 60)
        or (len(p) == 3 and not 0 <= int(p[1]) < 60)
    ):
        raise ValueError(f"Ongeldige tijdcode {s}.")
    if len(p) == 3:
        return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2])
    if len(p) == 2:
        return int(p[0]) * 60 + float(p[1])
    return float(p[0])


def clock(t, frac=True):
    """Seconds -> 1:02.50 (or 1:02:03.50 past an hour). frac=False rounds to whole seconds."""
    t = max(0.0, float(t))
    whole = int(t) if frac else round(t)
    cs = round((t - whole) * 100) if frac else 0
    if cs >= 100:
        whole, cs = whole + 1, 0
    h, m, s = whole // 3600, whole % 3600 // 60, whole % 60
    base = f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
    return f"{base}.{cs:02d}" if frac else base


def clean(t):
    t = html.unescape(TAG.sub("", t)).replace("’", "'").replace("\u200b", "")
    return re.sub(r"\s+", " ", t).strip()


def _from_json(d):
    if isinstance(d, dict):
        segs = d.get("segments") or d.get("chunks") or []
    else:
        segs = d
    out = []
    for s in segs if isinstance(segs, list) else []:
        if not isinstance(s, dict):
            continue
        if "start" in s and "end" in s:
            a, b = s["start"], s["end"]
        elif isinstance(s.get("timestamp"), (list, tuple)) and len(s["timestamp"]) == 2:
            a, b = s["timestamp"]
        else:
            continue
        if a is None or b is None:
            continue
        text = clean(s.get("text") or "")
        if text:
            out.append((float(a), float(b), text))
    return out


def _from_srt_vtt(raw):
    # Read cue by cue rather than splitting on blank lines: YouTube's own .vtt puts a line holding a
    # single space between the timing and the words, which looks like a blank line.
    blocks, cur = [], None
    for line in raw.split("\n"):
        m = CUE.search(line) if "-->" in line else None
        if m:
            cur = [m.group(1), m.group(2), []]
            blocks.append(cur)
        elif cur is not None:
            cur[2].append(line)
    out, prev = [], []
    for a, b, body in blocks:
        while body and not body[-1].strip():
            body.pop()
        if len(body) > 1 and body[-1].strip().isdigit() and not body[-2].strip():
            body.pop()  # the next cue's number in an .srt
        try:
            a, b = parse_ts(a), parse_ts(b)
        except ValueError:
            continue
        text = [x for x in (clean(l) for l in body) if x]
        # YouTube's automatic captions roll: every cue repeats the line before it, and 10ms cues
        # repeat it again. Drop the repeat so each line is read once, the way it was said.
        if text and prev and text[0] == prev[-1] and (len(text) > 1 or b - a < 0.1):
            text = text[1:]
        if text:
            out.append((a, b, " ".join(text)))
            prev = text
    return out


def _from_sbv(raw):
    out = []
    for block in re.split(r"\n\s*\n", raw):
        lines = block.strip().split("\n")
        m = SBV.match(lines[0]) if lines else None
        if not m:
            continue
        text = " ".join(x for x in (clean(l) for l in lines[1:]) if x)
        if text:
            out.append((parse_ts(m.group(1)), parse_ts(m.group(2)), text))
    return out


def _from_pasted(raw):
    """YouTube's Show transcript, copied: a time on its own line (or at the start of one), then text."""
    starts = []
    for line in raw.split("\n"):
        s = line.strip()
        if not s:
            continue
        m = STAMP.match(s)
        if m:
            starts.append([parse_ts(m.group(1)), []])
            continue
        m = STAMP_LEAD.match(s)
        if m:
            starts.append([parse_ts(m.group(1)), [m.group(2)]])
            continue
        if SPOKEN_TIME.match(s):  # "2 seconds", the screen-reader label
            continue
        if starts:
            starts[-1][1].append(s)
    out = []
    for i, (a, words) in enumerate(starts):
        text = clean(" ".join(words))
        if not text:
            continue
        nxt = starts[i + 1][0] if i + 1 < len(starts) else None
        b = (
            nxt
            if (nxt is not None and nxt > a)
            else a + max(1.0, len(text.split()) / WORDS_PER_SECOND)
        )
        out.append((a, b, text))
    return out if len(out) >= 2 else []


def _read(path):
    """Returns (cues, has_end_times, kind). Each cue is (start_seconds, end_seconds, text)."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        raw = fh.read().lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n")
    first = raw.lstrip()[:1]
    if first in ("{", "["):
        try:
            return _from_json(json.loads(raw)), True, "whisper json"
        except ValueError:
            pass
    if "-->" in raw:
        return _from_srt_vtt(raw), True, "subtitles"
    if any(SBV.match(l) for l in raw.split("\n")[:50]):
        return _from_sbv(raw), True, "sbv subtitles"
    return _from_pasted(raw), False, "pasted transcript"


def read_transcript(path):
    cues, exact, kind = _read(path)
    if not cues:
        raise ValueError("Geen tekst met tijdcodes gevonden.")
    if any(not (0 <= a < b and math.isfinite(b)) for a, b, _ in cues):
        raise ValueError("Ongeldige begin- of eindtijd in transcript.")
    return sorted(cues), exact, kind


def norm(t):
    return re.sub(r"[^\w ]", "", t.lower().replace("'", "")).split()


def is_speech(t):
    return bool(t.strip()) and not FILLER_ONLY.match(t) and not SOUND_ONLY.match(t)


def is_retake(first, second):
    """True when `second` starts the same sentence `first` started."""
    a, b = norm(first), norm(second)
    same = 0
    for x, y in zip(a, b):
        if x != y:
            break
        same += 1
    if same >= 4:
        return True
    # a short first attempt that the second one starts with: "So the thing is" -> "So the thing is, ..."
    return 3 <= len(a) <= 4 and b[: len(a)] == a


def find_cuts(cues, floor, has_end):
    cuts = []
    last_end = 0
    for i, (s, e, t) in enumerate(cues):
        if FILLER_ONLY.match(t):
            cuts.append(
                {
                    "kind": "stopwoord",
                    "start": s,
                    "end": e,
                    "why": f'"{t.strip()[:48]}"',
                }
            )
        if i and has_end:
            gap = s - last_end
            if gap > floor:
                keep = floor / 2
                a, b = round(last_end + keep, 3), round(s - keep, 3)
                if b - a >= MIN_CUT:
                    cuts.append(
                        {
                            "kind": "pauze",
                            "start": a,
                            "end": b,
                            "why": f"{gap:.2f} s tussen ondertitels",
                        }
                    )
        last_end = max(last_end, e)
        if is_speech(t):
            j = i - 1
            while j >= 0 and not is_speech(cues[j][2]):
                j -= 1
            if j >= 0 and is_retake(cues[j][2], t):
                words = " ".join(norm(cues[j][2])[:5])
                cuts.append(
                    {
                        "kind": "herstart",
                        "start": cues[j][0],
                        "end": cues[j][1],
                        "why": f'herhaling van "{words}"',
                    }
                )
    cuts = [c for c in cuts if c["end"] > c["start"]]
    cuts.sort(key=lambda c: (c["start"], c["kind"]))
    return cuts
