import datetime as dt
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "stinis-ai-youtube"
SAMPLES = ROOT / "voorbeelden"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
import kanalen
import redactie
import retentie
import transcript
import zoeken


class SkillTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def cli(self, *args, ok=True):
        cmd = [sys.executable, str(SCRIPTS / "youtube.py"), *map(str, args)]
        result = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            cwd=self.tmp,
            encoding="utf-8",
            errors="replace",
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)

    def test_links(self):
        for path in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)#]+)", path.read_text("utf-8")):
                if not link.startswith("https:"):
                    self.assertTrue((path.parent / link).is_file(), link)

    def test_hooks(self):
        rows = self.cli("hook", "Welkom", "Hoe maak jij 3 offertes zonder fouten?")
        self.assertGreater(rows[1]["score"], rows[0]["score"])
        self.assertTrue(rows[1]["signalen"]["aanspreking"])

    def test_title(self):
        result = self.cli("titel", "Zo maak je een offerte", "--beeld", "DE OFFERTE")[0]
        self.assertIn("offerte", result["opmerkingen"][0])

    def test_srt(self):
        result = self.cli("montage", SAMPLES / "offerte.srt")
        self.assertEqual(result["regels"], 7)
        filler, pause = result["voorstellen"][:2]
        self.assertEqual(filler["kind"], "stopwoord")
        self.assertAlmostEqual(pause["end"] - pause["start"], 1.55)

    def test_pasted_has_no_pauses(self):
        p = self.tmp / "opname.txt"
        p.write_text("0:00 Ik maak een\n0:04 Euh\n0:10 Ik maak een offerte", "utf-8")
        cuts = self.cli("montage", p)
        self.assertFalse(cuts["eindtijden_bekend"])
        self.assertEqual(
            [x["kind"] for x in cuts["voorstellen"]], ["herstart", "stopwoord"]
        )

    def test_formats(self):
        for data in [
            "WEBVTT\n\n00:01.000 --> 00:02.000\nTest",
            "0:00:01.000,0:00:02.000\nTest",
            '{"segments":[{"start":1,"end":2,"text":"Test"}]}',
        ]:
            p = self.tmp / "input"
            p.write_text(data, "utf-8")
            self.assertEqual(transcript.read_transcript(p)[0], [(1.0, 2.0, "Test")])

    def test_chapter_limits(self):
        result = self.cli("hoofdstukken", SAMPLES / "offerte.srt", "--duur", "1:00")
        self.assertTrue(result["tijden_geldig"])
        self.assertEqual(result["hoofdstukken"][0]["tijd"], "00:00")
        self.assertEqual(sum(r["duur"] for r in result["hoofdstukken"]), 60)
        cues = [(0, 5, "a"), (10, 15, "b"), (20, 25, "c")]
        self.assertFalse(redactie.chapters(cues, True, 29)["tijden_geldig"])
        self.assertTrue(redactie.chapters(cues, True, 30)["tijden_geldig"])

    def test_retention_and_transcript(self):
        report = self.cli(
            "retentie",
            SAMPLES / "retentie.csv",
            "--duur",
            "1:00",
            "--transcript",
            SAMPLES / "offerte.srt",
        )
        self.assertEqual(report["openingsverlies_pp"], 7)
        first = report["dalingen"][0]
        self.assertEqual(first["daling_pp"], 26)
        self.assertEqual(first["van"], "0:18.00")
        self.assertIn("zaak", first["tekst"])

    def test_zip(self):
        p = self.tmp / "Studio.zip"
        with zipfile.ZipFile(p, "w") as archive:
            archive.writestr("ander.csv", "naam,waarde\nA,1")
            archive.write(SAMPLES / "retentie.csv", "tabel.csv")
        self.assertEqual(retentie.analyse(p)["dalingen"][0]["van"], "30%")

    def test_fraction(self):
        data, _, _ = retentie.series("0,1.10\n0.5,0.8\n1,0.6", "auto", "auto")
        self.assertEqual(data[-1], (100, 60))
        self.assertAlmostEqual(data[0][1], 110)

    def test_ambiguous_axis(self):
        with self.assertRaises(ValueError):
            retentie.series("0,90\n50,40\n100,20", "auto", "auto")

    def test_invalid_inputs(self):
        self.cli("montage", SAMPLES / "retentie.csv", ok=False)
        self.cli("retentie", SAMPLES / "retentie.csv", "--duur", "0", ok=False)
        self.cli(
            "retentie",
            SAMPLES / "retentie.csv",
            "--transcript",
            SAMPLES / "offerte.srt",
            ok=False,
        )

    def test_separate_formats_and_age(self):
        rows = [
            {"channel": "Demo", "title": str(n), "views": n} for n in (10, 10, 20, 30)
        ]
        rows += [
            {
                "channel": "Demo",
                "title": "Vers",
                "views": 120,
                "published": "2026-01-30",
            },
            {"channel": "Demo", "title": "Kort", "views": 999, "type": "short"},
        ]
        report = kanalen.rank(rows, "video", 3, 5, dt.date(2026, 2, 1))
        self.assertEqual(report["vergeleken"], 5)
        self.assertEqual(report["resultaten"][0]["factor"], 8)
        self.assertEqual(report["resultaten"][0]["basis"], 4)

    def test_small_sample(self):
        rows = [
            {"channel": "Demo", "title": str(n), "views": n} for n in (10, 40, 1000)
        ]
        p = self.tmp / "data.json"
        p.write_text(json.dumps(rows), "utf-8")
        result = self.cli("uitschieters", "--bestand", p)
        self.assertEqual(result["resultaten"], [])
        self.assertTrue(result["meldingen"])

    @patch("kanalen.fetch")
    def test_feed_and_duplicate_handle(self, fetch):
        cid = "UC" + "A" * 22
        fetch.return_value = """<feed xmlns="urn:atom" xmlns:m="urn:video">
        <entry><m:videoId>vid</m:videoId><title>Jan &amp; Piet</title>
        <m:statistics views="200"/></entry></feed>"""
        with patch("kanalen.time.sleep"):
            rows, errors = kanalen.collect([cid, cid], "short")
        self.assertEqual(errors, [])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["title"], "Jan & Piet")
        self.assertIn("UUSH", fetch.call_args.args[0])

    @patch("kanalen.fetch", return_value="<html></html>")
    @patch("kanalen.find_channels")
    def test_exact_handle_fallback(self, search, _fetch):
        cid = "UC" + "A" * 22
        search.return_value = [{"handle": "@demo", "channel_id": cid}]
        self.assertEqual(kanalen.resolve("@Demo"), cid)
        with self.assertRaises(ValueError):
            kanalen.resolve("@DemoExtra")
        search.return_value.append({"handle": "@Demo", "channel_id": "UC" + "B" * 22})
        with self.assertRaises(ValueError):
            kanalen.resolve("@Demo")

    @patch("zoeken.fetch")
    def test_search(self, fetch):
        fetch.return_value = 'var ytInitialData = {"channelRenderer":{"channelId":"1","title":{"simpleText":"Demo"}}};</script>'
        self.assertEqual(zoeken.find_channels("test")[0]["name"], "Demo")
