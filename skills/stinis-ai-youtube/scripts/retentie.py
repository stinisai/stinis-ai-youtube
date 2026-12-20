"""Lees retentie uit CSV of een Studio-archief zonder het uit te pakken."""

import csv
import io
import itertools
import math
import statistics
import zipfile
from pathlib import Path

from transcript import clock, parse_ts, read_transcript


def series(text, axis, unit):
    header = text.splitlines()[0] if text.strip() else ""
    delimiter = ";" if ";" in header else "\t" if "\t" in header else ","
    rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    if not rows or len(rows[0]) < 2:
        raise ValueError("Verwacht kolommen voor positie en kijkersloyaliteit.")
    xname, yname = (s.lower() for s in rows[0][:2])
    pairs = []
    for line, row in enumerate(rows, 1):
        if not any(s.strip() for s in row):
            continue
        try:
            x, y = (s.strip() for s in row[:2])
            a = parse_ts(x.rstrip("%"))
            b = float(y.rstrip("%").replace(",", "."))
        except ValueError:
            if line == 1:
                continue
            raise ValueError(f"Ongeldige meting op regel {line}.") from None
        if not (math.isfinite(a) and math.isfinite(b) and min(a, b) >= 0):
            raise ValueError(f"Ongeldige waarde op regel {line}.")
        pairs.append((a, b, x, y))
    if len(pairs) < 3:
        raise ValueError("Minstens drie metingen nodig.")
    if axis == "auto":
        if (
            ":" in pairs[0][2]
            or "sec" in xname
            or "tijd" in xname
            and "%" not in xname
            and "percentage" not in xname
        ):
            axis = "seconden"
        elif "%" in xname or "percent" in xname or "%" in pairs[0][2]:
            axis = "procent"
        elif max(p[0] for p in pairs) <= 1:
            axis = "fractie"
        else:
            raise ValueError(
                "Geef --as seconden of --as procent op bij onduidelijke posities."
            )
    if unit == "auto":
        pct = "%" in yname or "percent" in yname or "%" in pairs[0][3]
        unit = "fractie" if not pct and max(p[1] for p in pairs) <= 1.5 else "procent"
    data = sorted(
        (a * (100 if axis == "fractie" else 1), b * (100 if unit == "fractie" else 1))
        for a, b, _, _ in pairs
    )
    if len({a for a, b in data}) < len(data):
        raise ValueError("Meerdere metingen op hetzelfde tijdstip. Kies één reeks.")
    if axis != "seconden" and data[-1][0] > 100:
        raise ValueError("Posities lopen voorbij 100%. Controleer --as.")
    return data, axis, unit


def load(path, axis, unit):
    if not zipfile.is_zipfile(path):
        return series(Path(path).read_text(encoding="utf-8-sig"), axis, unit)
    found = []
    with zipfile.ZipFile(path) as archive:
        files = [f for f in archive.infolist() if f.filename.lower().endswith(".csv")]
        if sum(f.file_size for f in files) > 25_000_000:
            raise ValueError("Exporteer de retentie als losse CSV van maximaal 25 MB.")
        for f in files:
            try:
                found.append(series(archive.read(f).decode("utf-8-sig"), axis, unit))
            except ValueError:
                continue
    if len(found) != 1:
        raise ValueError(
            "Geen unieke retentiereeks in ZIP. Kies de losse CSV en controleer --as."
        )
    return found[0]


def analyse(path, duration=None, transcript=None, axis="auto", unit="auto"):
    data, axis, unit = load(path, axis, unit)
    timed = axis == "seconden"
    if duration and timed and data[-1][0] > duration:
        raise ValueError("Er staat een meting na het einde van de video.")
    if duration and not timed:
        data = [(x * duration / 100, y) for x, y in data]
        timed = True
    if transcript and not timed:
        raise ValueError("Geef --duur om het transcript aan percentages te koppelen.")
    cues = read_transcript(transcript)[0] if transcript else []
    opening = min(30, (duration or data[-1][0]) / 5) if timed else 10
    cut = (
        max(i for i, (x, _) in enumerate(data) if x <= opening)
        if data[0][0] <= opening
        else -1
    )
    leak = round(data[0][1] - data[cut][1], 2) if cut > 0 else None
    steps = [
        (a, b, y - z) for (a, y), (b, z) in itertools.pairwise(data) if b > opening
    ]
    threshold = max(0.8, 3 * statistics.median([max(0, d) for a, b, d in steps] or [0]))
    falls, slope, span = [], 0, 0
    end = 0.95 * (duration or data[-1][0] if timed else 100)
    for a, b, d in steps:
        if d >= threshold:
            if falls and falls[-1][1] == a:
                falls[-1][1] = b
                falls[-1][2] += d
            else:
                falls.append([a, b, d])
        elif b <= end:
            slope += d
            span += b - a

    def label(x):
        return clock(x) if timed else f"{x:g}%"

    peaks = []
    for a, b, d in sorted(falls, key=lambda p: -p[2])[:5]:
        text = " ".join(t for s, e, t in cues if s < b and e > a - 2)
        peaks.append(
            {
                "van": label(a),
                "tot": label(b),
                "daling_pp": round(d, 2),
                "tekst": text[:200],
            }
        )
    return {
        "meetpunten": len(data),
        "invoeras": axis,
        "retentie_eenheid": unit,
        "start": label(data[0][0]),
        "einde": label(data[-1][0]),
        "eindpercentage": round(data[-1][1], 2),
        "opening_tot": label(data[cut][0]) if cut > 0 else None,
        "openingsverlies_pp": leak,
        "drempel_pp": round(threshold, 2),
        "dalingen": peaks,
        "geleidelijk_verlies_pp": round(slope / span * (60 if timed else 10), 2)
        if span
        else None,
        "per": "minuut" if timed else "10% van de video",
    }
