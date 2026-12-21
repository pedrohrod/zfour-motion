"""Before/after contact sheet: the frame of greatest amplitude of each chosen clip.

    python contact_sheet.py [--base origin/main] [--out docs/framing-before-after.png] id ...

'After' reads videos/ in the working tree; 'before' reads the same files at --base.
The frame of greatest amplitude is the one that differs most from the first frame of the
'after' clip; the same index is taken from the 'before' clip.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

CELL = 360
DEFAULT = ['squat', 'calf_raise', 'push_up', 'plank', 'glute_bridge', 'dead_bug',
           'wger_184', 'wger_1801', 'shoulder_press', 'bent_over_row', 'rowing', 'sled_push']


def decode(path):
    probe = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(path)]).decode().strip()
    w, h = map(int, probe.split(','))
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('ids', nargs='*', default=DEFAULT)
    p.add_argument('--base', default='origin/main')
    p.add_argument('--out', default='docs/framing-before-after.png')
    a = p.parse_args()
    cols = 3
    rows = -(-len(a.ids) // cols)
    pad, head = 12, 26
    sheet = Image.new('RGB', (cols * (2 * CELL + pad) + pad, rows * (CELL + head + pad) + pad), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as tmp:
        for n, key in enumerate(a.ids):
            old = Path(tmp) / f'{key}.mp4'
            old.write_bytes(subprocess.check_output(['git', 'show', f'{a.base}:videos/{key}.mp4']))
            new, before = decode(f'videos/{key}.mp4'), decode(old)
            i = int(np.abs(new.astype(int) - new[0].astype(int)).mean(axis=(1, 2, 3)).argmax())
            x = pad + (n % cols) * (2 * CELL + pad)
            y = pad + (n // cols) * (CELL + head + pad)
            draw.text((x, y + 6), f'{key}  frame {i}/{len(new)}   before {before.shape[2]}px | after {new.shape[2]}px', fill=(20, 20, 20))
            for k, frame in enumerate((before[min(i, len(before) - 1)], new[i])):
                tile = Image.fromarray(frame).resize((CELL, CELL), Image.LANCZOS)
                sheet.paste(tile, (x + k * CELL, y + head))
                draw.rectangle([x + k * CELL, y + head, x + k * CELL + CELL - 1, y + head + CELL - 1], outline=(200, 200, 200))
    sheet.save(a.out, optimize=True)
    print(a.out, sheet.size)


if __name__ == '__main__':
    main()
