"""Every clip is framed so the athlete fills 80-92% of the frame without touching its edges.

Frames are rendered with floor shadows switched off, so "content" means the body, the
equipment and the floor mat: pixels that differ from the flat backdrop.
"""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
if not (ROOT / 'studio.so').is_file():
    raise unittest.SkipTest('build studio.so first (make studio.so)')

import numpy as np  # noqa: E402
import geometry  # noqa: E402
import render  # noqa: E402
from catalog import catalog, moves  # noqa: E402

# standing, lying, barbell, dumbbell and a few from other groups
CASES = {
    'standing': ['squat', 'calf_raise', 'lunge', 'wall_ball'],
    'lying': ['glute_bridge', 'dead_bug', 'push_up', 'plank'],
    'barbell': ['wger_184', 'wger_1801', 'wger_257'],
    'dumbbell': ['shoulder_press', 'bent_over_row', 'romanian_deadlift', 'wger_203'],
}
STEP = 3  # compare every third frame; the framing itself uses all of them


def content_box(key):
    spec = catalog[key]
    render.frame_clip(key)
    phases = render.clip_phases(spec)[::STEP] + [spec['posterPhase']]
    x0 = y0 = 10**9
    x1 = y1 = -1
    for t in phases:
        moves[key](t).draw()
        im = geometry.pixels().astype(int)
        bg = im[0, 0]
        ys, xs = np.nonzero(np.abs(im - bg).max(axis=2) > 6)
        x0, x1 = min(x0, xs.min()), max(x1, xs.max())
        y0, y1 = min(y0, ys.min()), max(y1, ys.max())
    return x0, y0, x1, y1


class FramingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        geometry.decorations(False)

    @classmethod
    def tearDownClass(cls):
        geometry.decorations(True)
        geometry.FRAME = None

    def test_output_size(self):
        self.assertEqual(geometry.SIZE, 720)
        self.assertEqual(geometry.pixels().shape, (720, 720, 3))

    def test_fill_and_margins(self):
        n = geometry.SIZE
        for kind, keys in CASES.items():
            for key in keys:
                if key not in catalog:
                    continue
                with self.subTest(kind=kind, id=key):
                    x0, y0, x1, y1 = content_box(key)
                    longest = max(x1 - x0 + 1, y1 - y0 + 1) / n
                    self.assertGreaterEqual(longest, .80, 'athlete too small')
                    self.assertLessEqual(longest, .92, 'athlete too large')
                    margin = min(x0, y0, n - 1 - x1, n - 1 - y1) / n
                    self.assertGreaterEqual(margin, .04, 'content too close to an edge')

    def test_camera_is_fixed_per_clip(self):
        # One framing per clip: the same (centre, size) is used at every phase.
        render.frame_clip('squat')
        first = geometry.FRAME
        moves['squat'](.5).draw()
        self.assertEqual(geometry.FRAME, first)


if __name__ == '__main__':
    unittest.main()
