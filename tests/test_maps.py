"""Run: python3 -m unittest discover -s tests"""
import base64
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.card = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "article":
            self.card = a["id"]
        elif tag == "a":
            self.links.append((self.card, a))

    def handle_endtag(self, tag):
        if tag == "article":
            self.card = None


class MapTests(unittest.TestCase):
    def setUp(self):
        self.places = json.loads((ROOT / "places.json").read_text())
        h = Anchors()
        h.feed((ROOT / "index.html").read_text())
        self.links = h.links

    def test_one_place_button_per_card(self):
        buttons = [(c, a) for c, a in self.links if a.get("class") == "go"]
        self.assertEqual(len(buttons), len(self.places))
        for (card, anchor), place in zip(buttons, self.places):
            with self.subTest(card=card):
                self.assertEqual(card, "p-" + place["id"])
                url = urlsplit(anchor["href"])
                self.assertEqual((url.netloc, url.path), ("www.google.com", "/maps/search/"))
                expected = {"api": ["1"], "query": [place["dest"]]}
                if place["pid"]:
                    expected["query_place_id"] = [place["pid"]]
                self.assertEqual(parse_qs(url.query), expected)

    def test_no_directions_links(self):
        for _, a in self.links:
            u = urlsplit(a.get("href", ""))
            if "google." in u.netloc or u.netloc == "maps.app.goo.gl":
                self.assertNotIn("/dir", u.path)
                self.assertFalse(set(parse_qs(u.query)) & {"origin", "destination", "daddr", "saddr", "travelmode", "dir_action"})

    def test_mondop_is_shared_maps_pin(self):
        pid = next(p["pid"] for p in self.places if p["id"] == "wat-yan-mondop")
        b = base64.urlsafe_b64decode(pid + "=")
        # Two little-endian fixed64 values in the shared Google Maps feature ID.
        self.assertEqual(b[:3], b"\x0a\x12\x09")
        self.assertEqual(int.from_bytes(b[3:11], "little"), 0x310292C7A608C9DB)
        self.assertEqual(int.from_bytes(b[12:20], "little"), 0x6DD3BB7026DCF51C)


if __name__ == "__main__":
    unittest.main()
