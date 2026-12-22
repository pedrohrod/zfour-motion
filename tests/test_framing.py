"""Rendered frames keep the content inside a safe margin and use the exact theme background at the edges."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
if not (ROOT / 'tracer.so').is_file():
    raise unittest.SkipTest('build tracer.so first (make tracer.so)')

import numpy as np  # noqa: E402
from human import THEMES  # noqa: E402
from render import shot  # noqa: E402

CASES = ['squat', 'push_up', 'wger_184', 'shoulder_press', 'rowing']
PX = 240


class FramingTest(unittest.TestCase):
    def test_render_matches_the_fitted_camera(self):
        for key in CASES:
            with self.subTest(id=key):
                s = shot(key)
                x0 = y0 = PX
                x1 = y1 = 0
                for i in range(0, s.n, max(1, s.n // 8)):
                    im = s.render(i, PX, 6, 4, ('light',))['light'].astype(int)
                    ys, xs = np.nonzero(np.abs(im - 255).max(2) > 90)  # body and equipment, not the soft shadow
                    x0, x1, y0, y1 = min(x0, xs.min()), max(x1, xs.max()), min(y0, ys.min()), max(y1, ys.max())
                self.assertGreaterEqual(max(x1 - x0, y1 - y0) / PX, .78, 'athlete too small')
                self.assertGreaterEqual(min(x0, y0, PX - 1 - x1, PX - 1 - y1) / PX, .03, 'content too close to an edge')

    def test_edges_match_the_theme(self):
        frames = shot('squat').render(0, PX, 6, 4, tuple(THEMES))
        for theme, im in frames.items():
            edge = np.concatenate([im[0], im[:, 0], im[:, -1]]).astype(int)
            self.assertLessEqual(np.abs(edge - THEMES[theme]['bg']).max(), 1, theme)


if __name__ == '__main__':
    unittest.main()
