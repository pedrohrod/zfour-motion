import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import dist  # noqa: E402

CATALOG = [
    {'id': 'squat', 'name': {'en': 'Squat'}, 'equipment': 'none', 'group': 'bodyweight',
     'mode': 'rep', 'duration': 3, 'video': 'x', 'poster': 'y'},
    {'id': 'plank', 'name': {'en': 'Plank'}, 'equipment': 'none', 'group': 'core',
     'mode': 'hold', 'duration': 2, 'video': 'x', 'poster': 'y'},
]


def fake_repo(tmp, themes=('light', 'dark'), skip=None):
    (tmp / 'exercises.json').write_text(json.dumps(CATALOG))
    for t in themes:
        base = tmp / 'themes' / t
        (base / 'videos').mkdir(parents=True)
        (base / 'posters').mkdir(parents=True)
        for ex in CATALOG:
            if skip == (t, ex['id']):
                continue
            (base / 'videos' / f"{ex['id']}.mp4").write_bytes(f"v-{t}-{ex['id']}".encode())
            (base / 'posters' / f"{ex['id']}.jpg").write_bytes(f"p-{t}-{ex['id']}".encode())


class DistTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / 'repo'
        self.out = self.tmp / 'out'
        self.repo.mkdir()

    def test_naming_and_hash(self):
        fake_repo(self.repo)
        m, _ = dist.build(self.out, ['light', 'dark'], self.repo)
        data = b'v-light-squat'
        want = f"light/squat-{hashlib.sha256(data).hexdigest()[:8]}.mp4"
        self.assertEqual(m['exercises'][0]['light']['video'], want)
        self.assertEqual((self.out / want).read_bytes(), data)
        self.assertEqual(m['exercises'][0]['light']['videoBytes'], len(data))

    def test_manifest_shape_and_hold(self):
        fake_repo(self.repo)
        m, _ = dist.build(self.out, ['light', 'dark'], self.repo)
        self.assertEqual(m['version'], 1)
        self.assertEqual(m['count'], 2)
        self.assertEqual(m['themes'], ['light', 'dark'])
        self.assertEqual([e['id'] for e in m['exercises']], ['squat', 'plank'])
        self.assertFalse(m['exercises'][0]['hold'])
        self.assertTrue(m['exercises'][1]['hold'])
        self.assertEqual(set(m['exercises'][0]['dark']),
                         {'video', 'poster', 'videoBytes', 'posterBytes'})
        self.assertEqual(json.loads((self.out / 'manifest.json').read_text()), m)

    def test_deterministic(self):
        fake_repo(self.repo)
        dist.build(self.out, ['light', 'dark'], self.repo)
        first = (self.out / 'manifest.json').read_bytes()
        files = sorted(p.name for p in self.out.rglob('*') if p.is_file())
        dist.build(self.out, ['light', 'dark'], self.repo)
        self.assertEqual(first, (self.out / 'manifest.json').read_bytes())
        self.assertEqual(files, sorted(p.name for p in self.out.rglob('*') if p.is_file()))
        self.assertTrue(first.endswith(b'\n'))

    def test_missing_file_fails(self):
        fake_repo(self.repo, skip=('dark', 'plank'))
        with self.assertRaises(dist.DistError) as cm:
            dist.build(self.out, ['light', 'dark'], self.repo)
        self.assertIn('dark: plank has no video', str(cm.exception))
        self.assertFalse(self.out.exists())

    def test_headers(self):
        text = dist.headers(['light', 'dark'])
        imm = 'Cache-Control: public, max-age=31536000, immutable'
        for t in ('light', 'dark'):
            block = text.split(f'/{t}/*\n')[1].split('\n\n')[0]
            self.assertIn(imm, block)
            self.assertIn('Access-Control-Allow-Origin: *', block)
        block = text.split('/manifest.json\n')[1].split('\n\n')[0]
        self.assertIn('Cache-Control: public, max-age=300', block)
        self.assertIn('Access-Control-Allow-Origin: *', block)
        self.assertIn('/*\n  X-Content-Type-Options: nosniff', text)

    def test_missing_clips_get_a_404_page(self):
        fake_repo(self.repo)
        dist.build(self.out, ['light', 'dark'], self.repo)
        self.assertIn('File not found', (self.out / '404.html').read_text())

    def test_index_page_has_no_external_requests(self):
        html = dist.index_html(105)
        self.assertIn('manifest.json', html)
        self.assertIn('105', html)
        self.assertNotIn('src="http', html)
        self.assertNotIn('<link', html)


if __name__ == '__main__':
    unittest.main()
