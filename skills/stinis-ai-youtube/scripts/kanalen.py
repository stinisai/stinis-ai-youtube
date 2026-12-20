"""Lees publieke YouTube-feeds en vergelijk uploads binnen hetzelfde kanaal en formaat."""

import datetime as dt
import re
import statistics
import time
import urllib.parse
import urllib.request
from xml.etree import ElementTree as ET

BASE = "https://www.youtube.com"
ID = r"UC[A-Za-z0-9_-]{22}"


def fetch(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; StinisAI/1.0; +https://stinis.be)",
            "Accept-Language": "en-US,en;q=0.8",
        },
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        if urllib.parse.urlsplit(response.url).hostname == "consent.youtube.com":
            raise ValueError("Toestemmingspagina ontvangen. Probeer een UC-kanaal-ID.")
        return response.read(6_000_000).decode("utf-8", "replace")


def resolve(ref):
    path = re.sub(r"^(?:https?://)?(?:(?:www|m)\.)?youtube\.com/", "", ref.strip())
    path = re.split("[?#]", path)[0].strip("/")
    if re.fullmatch(r"(?:channel/)?(" + ID + r")(?:/.*)?", path):
        return re.search(ID, path).group()
    match = re.fullmatch(
        r"(?:@|c/|user/)?([\w.-]+)(?:/(?:videos|shorts|featured))?", path
    )
    if not match:
        raise ValueError("Gebruik een @kanaal, kanaallink of UC-kanaal-ID.")
    prefix = path.split("/")[0] + "/" if path.startswith(("c/", "user/")) else "@"
    page = fetch(BASE + "/" + prefix + urllib.parse.quote(match[1]))
    for pattern in [
        r'<link rel="canonical" href="https://www.youtube.com/channel/',
        r'<meta itemprop="identifier" content="',
        r'"externalId":"',
    ]:
        found = re.search(pattern + "(" + ID + ')"', page)
        if found:
            return found[1]
    raise ValueError("Kanaal niet gevonden. Probeer de UC-kanaal-ID.")


def feed(cid, kind):
    playlist = ("UUSH" if kind == "short" else "UULF") + cid[2:]
    root = ET.fromstring(fetch(BASE + "/feeds/videos.xml?playlist_id=" + playlist))
    rows = []
    for item in root.findall("{*}entry"):
        stats = item.find(".//{*}statistics")
        vid = item.findtext("{*}videoId", "")
        if stats is None or not stats.get("views", "").isdigit() or not vid:
            continue
        rows.append(
            {
                "channel": item.findtext("{*}author/{*}name") or cid,
                "channel_id": cid,
                "title": item.findtext("{*}title"),
                "published": item.findtext("{*}published", "")[:10],
                "url": BASE + "/watch?v=" + vid,
                "views": int(stats.get("views")),
                "type": kind,
            }
        )
    if not rows:
        raise ValueError("Geen openbare video's met weergaven in deze feed.")
    return rows


def collect(refs, kind):
    rows, problems, seen = [], [], set()
    for i, ref in enumerate(refs):
        if i:
            time.sleep(0.4)
        try:
            cid = resolve(ref)
            if cid not in seen:
                rows.extend(feed(cid, kind))
                seen.add(cid)
        except (OSError, ValueError, ET.ParseError) as error:
            problems.append(f"{ref} — {error}")
    if not rows:
        raise ValueError(
            " | ".join(problems) + " Gebruik eventueel een lokaal JSON-bestand."
        )
    return rows, problems


TRAITS = {
    "getal": r"\b\d+",
    "vraag": r"\?$",
    "uitleg": r"^(?:hoe|zo|how)\b",
    "tijd": r"\b(?:minuten?|uur|dagen|minutes?|hours?|days?)\b",
    "persoonlijk": r"\b(?:ik|mijn|we|i|my)\b",
    "kijker": r"\b(?:je|jij|jouw|you|your)\b",
}


def rank(rows, kind, minimum, limit, today=None):
    if not isinstance(rows, list):
        raise TypeError("Verwacht een JSON-lijst met video's.")
    today = today or dt.date.today()
    groups, ranked, issues, seen = {}, [], [], set()
    for i, v in enumerate(rows, 1):
        if not isinstance(v, dict) or any(
            v.get(field) is not None and not isinstance(v[field], str)
            for field in ("channel", "channel_id", "title", "url", "published")
        ):
            raise ValueError(f"Ongeldige video op rij {i}.")
        url = v.get("url") or ""
        if v.get("type", "short" if "/shorts/" in url else "video") != kind:
            continue
        if (
            not v.get("channel")
            or not v.get("title")
            or not re.fullmatch(r"\d+", str(v.get("views")))
        ):
            raise ValueError(f"Rij {i} mist channel, title of een geheel aantal views.")
        if url and url in seen:
            continue
        seen.add(url)
        age = (
            (today - dt.date.fromisoformat(v["published"][:10])).days
            if v.get("published")
            else None
        )
        if age is not None and age < 0:
            issues.append(f"Toekomstige upload overgeslagen op rij {i}.")
            continue
        key = v.get("channel_id") or v["channel"]
        groups.setdefault(key, []).append(dict(v, views=int(v["views"]), dagen=age))

    for channel, videos in groups.items():
        base = [v["views"] for v in videos if v["dagen"] is None or v["dagen"] >= 7]
        if len(base) < 4 or not statistics.median(base):
            issues.append(
                f"{channel} — onvoldoende vergelijkbare uploads of mediaan nul."
            )
            continue
        median = statistics.median(base)
        for v in videos:
            ranked.append(
                dict(v, mediaan=median, basis=len(base), factor=v["views"] / median)
            )
    ranked.sort(key=lambda v: -v["factor"])
    top = [v for v in ranked if v["factor"] >= minimum][:limit]
    patterns = []
    for name, pattern in TRAITS.items():

        def count(items, pattern=pattern):
            return sum(
                bool(re.search(pattern, v["title"], re.IGNORECASE)) for v in items
            )

        hits, total = count(top), count(ranked)
        if hits >= 2 and hits / len(top) >= max(0.6, total / len(ranked) + 0.15):
            patterns.append({"kenmerk": name, "top": hits, "totaal": total})
    for v in top:
        v["factor"] = round(v["factor"], 3)
    return {
        "formaat": kind,
        "vergeleken": len(ranked),
        "resultaten": top,
        "patronen": patterns,
        "meldingen": issues,
    }
