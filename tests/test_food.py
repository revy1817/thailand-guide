import json
import unittest
from pathlib import Path
from html.parser import HTMLParser

root = Path(__file__).resolve().parents[1]


class Tags(HTMLParser):
    def __init__(self, filename):
        super().__init__()
        self.tags = []
        self.feed((root / filename).read_text())

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag,dict(attrs)))


class FoodTests(unittest.TestCase):
    def test_catalog_and_assets(self):
        book = json.loads((root/'foods.json').read_text())
        places = {p['id'] for p in json.loads((root/'places.json').read_text())}
        photos = json.loads((root/'food-photos.json').read_text())
        tags = Tags('food.html').tags
        cards = [attrs for tag,attrs in tags if tag == 'article']
        rows = book['items']
        self.assertEqual([c['id'] for c in cards], ['dish-'+r['id'] for r in rows])
        self.assertEqual(len(set(c['id'] for c in cards)),len(rows))
        for r in rows:
            self.assertTrue(r['refs'] and all(k in book['refs'] for k in r['refs']))
            self.assertTrue(not r.get('place') or r['place'] in places)
            if 'fruit' in r['groups']:
                self.assertTrue(r['months']=='all' or (r['months'] and set(r['months'])<=set(range(1,13))))
                self.assertTrue(r['season'])
        self.assertEqual(set(photos),{p.stem for p in (root/'img/food').glob('*.webp')})
        for k, p in photos.items():
            self.assertTrue(p['source'] and p['author'] and p['licenseUrl'] and p['alt'])
            self.assertIn(('img/food/'+k+'.webp',p['alt']),[(a['src'],a['alt']) for t,a in tags if t=='img'])

    def test_video_evidence(self):
        tags = Tags('food.html').tags
        marked = {a['id'] for t,a in tags if t == 'article' and a.get('data-video') == 'ru'}
        rows = json.loads((root/'foods.json').read_text())['items']
        self.assertEqual(marked, {'dish-'+r['id'] for r in rows if r.get('clips')})
        self.assertTrue(marked)
        hrefs = {a['href'] for t,a in tags if t == 'a'}
        for r in rows:
            for label,url in r.get('clips', []):
                self.assertRegex(label, r'\d+:\d{2}')
                self.assertIn(url, hrefs)
                self.assertRegex(url, r'[?&]t=\d+')
        self.assertTrue(any(a.get('id') == 'video-ru' for t,a in tags if t == 'input'))

    def test_separate_page(self):
        home = Tags('index.html').tags
        self.assertEqual(sum(t=='a' and a.get('href')=='food.html' for t,a in home),1)
        self.assertFalse(any(a.get('id','').startswith('dish-') for _,a in home))
