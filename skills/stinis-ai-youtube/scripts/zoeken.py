"""Publieke kanaalzoeker."""

import json
import re
import urllib.parse

from kanalen import fetch


def subscribers(text):
    m = re.search(
        r"([\d.,]+)\s*(K|M|B|thousand|million|billion)?\s+subscribers?",
        text,
        re.IGNORECASE,
    )
    if not m:
        return None
    n = float(m.group(1).replace(",", ""))
    mult = {
        "k": 1e3,
        "thousand": 1e3,
        "m": 1e6,
        "million": 1e6,
        "b": 1e9,
        "billion": 1e9,
    }
    return int(n * mult.get((m.group(2) or "").lower(), 1))


def find_channels(query, minimum=0):
    """Channels YouTube's own search shows for the niche's words. Best effort: if YouTube changes the page
    and this can't read it, it says so and returns nothing."""
    url = "https://www.youtube.com/results?" + urllib.parse.urlencode(
        {"search_query": query, "sp": "EgIQAg=="}
    )
    page = fetch(url)
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", page, re.DOTALL)
    if not m:
        return []
    try:
        data = json.loads(m.group(1))
    except ValueError:
        return []
    found = []

    def walk(o):
        if isinstance(o, dict):
            r = o.get("channelRenderer")
            if isinstance(r, dict) and r.get("channelId"):
                blob = json.dumps(r, ensure_ascii=False).replace("\u00a0", " ")
                path = (
                    (r.get("navigationEndpoint") or {}).get("browseEndpoint") or {}
                ).get("canonicalBaseUrl") or ""
                found.append(
                    {
                        "name": (
                            (r.get("title") or {}).get("simpleText") or ""
                        ).strip(),
                        "handle": urllib.parse.unquote(path.lstrip("/"))
                        if path.startswith("/@")
                        else "",
                        "channel_id": r["channelId"],
                        "subscribers": subscribers(blob),
                    }
                )
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(data)
    seen, out = set(), []
    for c in found:
        if c["channel_id"] in seen or (c["subscribers"] or 0) < minimum:
            continue
        seen.add(c["channel_id"])
        out.append(c)
    return out
