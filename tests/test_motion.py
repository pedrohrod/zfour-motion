"""The solved athlete moves without snapping, stays above the floor and closes every loop.

    python -m unittest tests.test_motion              all 105 clips
    ZM_IDS=squat,wger_184 python -m unittest tests.test_motion
"""
import os
import sys
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
if not (ROOT / 'tracer.so').is_file():
    raise unittest.SkipTest('build tracer.so first (make tracer.so)')

import numpy as np  # noqa: E402
from catalog import catalog  # noqa: E402

SNAP = 3.2       # largest change of speed between two frames, m/s
FLOOR = -.03     # deepest point allowed under the floor, m (soft tissue and soles flatten in reality)
REACH = 1.2      # hand target against arm length; the devil press touches 1.15 for a moment between plank and squat


def measure(key):
    from render import shot
    s = shot(key)
    v = np.array(s.loop.V)
    if len(v) > 2:
        speed = np.concatenate([v, v[:2]])
        snap = float(np.linalg.norm(np.diff(speed, 2, axis=0), axis=2).max() * 30)
    else:
        snap = 0.
    edge = float(np.abs(s.box).max())
    return key, snap, float(v[..., 1].min()), float(s.loop.far), bool(np.isfinite(v).all()), edge


class MotionTest(unittest.TestCase):
    def test_every_clip(self):
        ids = os.environ.get('ZM_IDS')
        ids = ids.split(',') if ids else list(catalog)
        with ProcessPoolExecutor(int(os.environ.get('ZM_WORKERS', '4'))) as pool:
            for key, snap, low, far, finite, edge in pool.map(measure, ids):
                with self.subTest(id=key):
                    self.assertTrue(finite)
                    self.assertLess(snap, SNAP, 'a joint snaps')
                    self.assertGreater(low, FLOOR, 'the body goes through the floor')
                    self.assertLess(far, REACH, 'the hand cannot reach the handle')
                    self.assertLess(edge, .455, 'too close to the edge')


if __name__ == '__main__':
    unittest.main()
