"""Redactionele controles. De scores zijn leesregels, geen voorspellingen."""

import re
from collections import Counter

from transcript import clock

STOP = {
    "de",
    "het",
    "een",
    "van",
    "voor",
    "op",
    "met",
    "en",
    "te",
    "ik",
    "je",
    "jij",
    "dit",
    "dat",
    "deze",
    "mijn",
    "zijn",
    "hoe",
    "kan",
    "zo",
    "naar",
    "die",
    "wat",
    "we",
    "bij",
    "uit",
    "als",
    "om",
    "dan",
    "dus",
    "maar",
    "aan",
    "ook",
    "of",
    "is",
    "in",
    "door",
    "over",
    "nog",
    "gaat",
    "gaan",
    "maakt",
    "maken",
    "kunt",
    "hier",
    "daar",
    "even",
    "heel",
    "doen",
    "hebben",
    "weer",
    "wordt",
    "the",
    "that",
    "this",
    "from",
    "with",
    "your",
    "you",
    "what",
    "how",
    "and",
    "are",
    "for",
    "have",
    "just",
    "about",
}


def woorden(text):
    return re.findall(r"\w+", text.lower())


def hook(text):
    n = len(woorden(text))

    def hits(pattern):
        return bool(re.search(pattern, text, re.IGNORECASE))

    checks = {
        "concreet": hits(r"\d|€")
        or bool(re.search(r"\b[A-Z][a-z]+[A-Z]\w*|\b[A-Z]{2,}\b", text)),
        "aanspreking": hits(r"\b(je|jij|jou|jouw|jullie|u|uw|ge|gij|you|your)\b"),
        "belang": hits(
            r"\b(tijd|kost\w*|geld|fout\w*|winst|verlies|verliest|bespaar\w*|kwijt|mis|zonder|sneller|gratis|save|lose|without)\b"
        ),
        "nieuwsgierigheid": hits(
            r"\?|\b(hoe|waarom|maar|toch|totdat|blijkt|waardoor|welke|wat|why|how|but)\b"
        ),
        "spreeklengte": 4 <= n <= 32,
    }
    return {
        "zin": text,
        "woorden": n,
        "score": sum(checks.values()) * 20,
        "signalen": checks,
    }


def title(text, thumb):
    shared = (set(woorden(text)) & set(woorden(thumb))) - STOP
    notes = []
    if len(text) > 100:
        notes.append("Kort in tot maximaal 100 tekens.")
    if shared:
        notes.append("Controleer herhaling van " + ", ".join(sorted(shared)) + ".")
    if len(woorden(thumb)) > 4:
        notes.append("Test minder tekst op de thumbnail.")
    if re.search(
        r"\b(ultieme|waanzinnig|beste|ongelooflijk|revolutionair|amazing|ultimate)\b",
        text,
        re.IGNORECASE,
    ):
        notes.append("Maak de belofte aantoonbaar.")
    return {
        "titel": text,
        "tekens": len(text),
        "voorbeeld_40": text[:40],
        "voorbeeld_60": text[:60],
        "thumbnail": thumb,
        "opmerkingen": notes,
    }


def keywords(cues):
    return Counter(
        w for _, _, text in cues for w in woorden(text) if w not in STOP and len(w) > 2
    )


def chapters(cues, exact, duration=None, target=None):
    if duration and duration < max(a for a, b, t in cues):
        raise ValueError("Transcript loopt voorbij de videoduur.")
    end = int(duration or max(b for a, b, t in cues))
    count = min(target or min(12, max(3, round(end / 120))), end // 10)
    boundaries = [0]
    candidates = []
    for i, (a, _, _) in enumerate(cues[1:], 1):
        left = set(keywords(cues[max(0, i - 6) : i]))
        right = set(keywords(cues[i : i + 6]))
        shift = 1 - len(left & right) / max(1, len(left | right))
        gap = min(4, max(0, a - cues[i - 1][1])) if exact else 0
        candidates.append((int(a), gap + shift * 3))
    for k in range(1, count):
        ideal = k * end / count
        options = [
            (score - abs(a - ideal) / (end / count) * 5, a)
            for a, score in candidates
            if boundaries[-1] + 10 <= a <= end - 10 * (count - k)
        ]
        if options:
            boundaries.append(max(options)[1])
    blocks = []
    all_words = keywords(cues)
    for a, b in zip(boundaries, boundaries[1:] + [end]):
        local = keywords([cue for cue in cues if a <= cue[0] < b])
        keys = sorted(local, key=lambda w: -(local[w] ** 2) / all_words[w])[:3]
        blocks.append(
            {
                "tijd": "00:00" if not a else clock(a, False).zfill(5),
                "duur": b - a,
                "trefwoorden": keys,
            }
        )
    return {
        "tijden_geldig": len(blocks) >= 3 and all(c["duur"] >= 10 for c in blocks),
        "duur_geschat": duration is None,
        "hoofdstukken": blocks,
    }
