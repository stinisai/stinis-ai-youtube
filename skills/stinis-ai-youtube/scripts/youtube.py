"""Stinis AI | YouTube. Gebruik --help per opdracht. Uitvoer is UTF-8 JSON."""

import argparse
import json
import math
import sys
import zipfile
from pathlib import Path

import kanalen
import redactie
import retentie
import transcript
import zoeken


def duration(value):
    seconds = transcript.parse_ts(value)
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Gebruik een positieve duur in seconden of mm:ss.")
    return seconds


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="task", required=True)
    for task in ("hook", "titel"):
        p = commands.add_parser(task, help="Controleer één of meer teksten.")
        p.add_argument("tekst", nargs="*")
        p.add_argument("--bestand", type=Path, help="Eén tekst per regel.")
        if task == "titel":
            p.add_argument("--beeld", default="", help="Tekst op de thumbnail.")
    p = commands.add_parser("zoek", help="Zoek openbare YouTube-kanalen.")
    p.add_argument("onderwerp")
    for task in ("feed", "uitschieters"):
        p = commands.add_parser(
            task,
            help="Lees recente uploads."
            if task == "feed"
            else "Vergelijk met de kanaalmediaan.",
        )
        p.add_argument("kanalen", nargs="+" if task == "feed" else "*")
        p.add_argument("--shorts", action="store_true")
        if task == "uitschieters":
            p.add_argument(
                "--bestand", type=Path, help="JSON-lijst of uitvoer van feed."
            )
            p.add_argument("--top", type=int, default=5)
            p.add_argument("--min", type=float, default=2)
    p = commands.add_parser("montage", help="Vind pauzes, stopwoorden en herstarts.")
    p.add_argument("bestand")
    p.add_argument(
        "--adem", type=float, default=0.45, help="Te behouden pauze in seconden."
    )
    p = commands.add_parser("hoofdstukken", help="Vind overgangen in ondertitels.")
    p.add_argument("bestand")
    p.add_argument("--duur", type=duration)
    p.add_argument("--aantal", type=int)
    p = commands.add_parser(
        "retentie", help="Analyseer kijkersloyaliteit in CSV of ZIP."
    )
    p.add_argument("bestand")
    p.add_argument("--duur", type=duration)
    p.add_argument("--transcript")
    p.add_argument(
        "--as",
        dest="axis",
        choices=["auto", "seconden", "procent", "fractie"],
        default="auto",
    )
    p.add_argument("--eenheid", choices=["auto", "procent", "fractie"], default="auto")
    return cli


def run(args):
    task = args.task
    if task in ("hook", "titel"):
        lines = list(args.tekst)
        if args.bestand:
            lines.extend(args.bestand.read_text(encoding="utf-8-sig").splitlines())
        lines = [s.strip() for s in lines if s.strip()]
        if not lines:
            raise ValueError("Geef tekst of een bestand mee.")
        if task == "hook":
            return [redactie.hook(t) for t in lines]
        return [redactie.title(t, args.beeld) for t in lines]
    if task == "zoek":
        results = zoeken.find_channels(args.onderwerp)
        if not results:
            raise ValueError(
                "Geen kanalen kunnen lezen. Probeer een @kanaal of UC-kanaal-ID."
            )
        return results
    if task in ("feed", "uitschieters"):
        kind = "short" if args.shorts else "video"
        if task == "uitschieters" and args.bestand:
            if args.kanalen:
                raise ValueError("Kies een bestand of kanalen.")
            rows = json.loads(args.bestand.read_text(encoding="utf-8-sig"))
            problems = []
            if isinstance(rows, dict):
                problems = rows.get("meldingen", [])
                rows = rows.get("videos")
        elif args.kanalen:
            rows, problems = kanalen.collect(args.kanalen, kind)
        else:
            raise ValueError("Geef een @kanaal of --bestand op.")
        if task == "feed":
            return {"videos": rows, "meldingen": problems}
        if not math.isfinite(args.min) or args.min < 0 or args.top < 1:
            raise ValueError("Gebruik --min vanaf 0 en --top vanaf 1.")
        result = kanalen.rank(rows, kind, args.min, args.top)
        result["meldingen"].extend(problems)
        return result
    if task == "retentie":
        return retentie.analyse(
            args.bestand, args.duur, args.transcript, args.axis, args.eenheid
        )
    cues, exact, kind = transcript.read_transcript(args.bestand)
    if task == "hoofdstukken":
        if args.aantal is not None and not 3 <= args.aantal <= 100:
            raise ValueError("Kies 3 tot 100 hoofdstukken.")
        return redactie.chapters(cues, exact, args.duur, args.aantal)
    if not math.isfinite(args.adem) or args.adem < 0:
        raise ValueError("Gebruik een niet-negatieve pauze.")
    cuts = transcript.find_cuts(cues, args.adem, exact)
    return {
        "bron": kind,
        "eindtijden_bekend": exact,
        "regels": len(cues),
        "voorstellen": cuts,
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cli = parser()
    try:
        print(
            json.dumps(
                run(cli.parse_args()), indent=2, ensure_ascii=False, allow_nan=False
            )
        )
    except (OSError, TypeError, ValueError, zipfile.BadZipFile, RuntimeError) as error:
        cli.exit(1, f"Stinis AI | {error}\n")
