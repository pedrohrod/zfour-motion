"""Package the committed clips as a static, CDN-ready folder.

    python3 dist.py [--out dist] [--themes light,dark]

Writes <out>/<theme>/<id>-<sha8>.mp4|jpg (content-hashed, cache forever),
<out>/manifest.json, <out>/_headers (Cloudflare Pages), <out>/index.html and <out>/404.html.
Nothing is rendered or modified; only committed files are read.
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
THEMES = ('studio', 'light', 'dark')
REPO = 'https://github.com/pedrohrod/zfour-motion'
IMMUTABLE = 'public, max-age=31536000, immutable'
NOT_FOUND = '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n<title>Not found</title>\n<p>File not found. See <a href="/manifest.json">manifest.json</a>.</p>\n</html>\n'


class DistError(Exception):
    pass


def sha8(data):
    return hashlib.sha256(data).hexdigest()[:8]


def theme_root(theme, root):
    return root if theme == 'studio' else root / 'themes' / theme


def hashed_name(stem, data, ext):
    return f'{stem}-{sha8(data)}{ext}'


def load_catalog(root):
    return json.loads((root / 'exercises.json').read_text(encoding='utf-8'))


def build(out, themes, root=ROOT):
    """Build the folder and return (manifest, stats)."""
    catalog = load_catalog(root)
    out = Path(out)
    # Resolve every source first so a missing file fails before anything is written.
    plan = {}
    missing = []
    for theme in themes:
        base = theme_root(theme, root)
        for ex in catalog:
            for kind, ext in (('video', '.mp4'), ('poster', '.jpg')):
                src = base / 'videos' / f"{ex['id']}.mp4" if kind == 'video' \
                    else base / 'posters' / f"{ex['id']}.jpg"
                if not src.is_file():
                    missing.append(f"{theme}: {ex['id']} has no {kind} ({src.relative_to(root)})")
                else:
                    plan[(theme, ex['id'], kind)] = (src, ext)
    if missing:
        raise DistError('missing files:\n  ' + '\n  '.join(missing))

    for theme in themes:
        shutil.rmtree(out / theme, ignore_errors=True)
        (out / theme).mkdir(parents=True)

    exercises = []
    stats = {t: {'files': 0, 'bytes': 0} for t in themes}
    largest = ('', 0)
    for ex in catalog:
        row = {
            'id': ex['id'], 'name': ex['name'], 'equipment': ex['equipment'],
            'group': ex['group'], 'mode': ex['mode'], 'duration': ex['duration'],
            'hold': ex['mode'] == 'hold',
        }
        for theme in themes:
            entry = {}
            sizes = {}
            for kind in ('video', 'poster'):
                src, ext = plan[(theme, ex['id'], kind)]
                data = src.read_bytes()
                name = hashed_name(ex['id'], data, ext)
                (out / theme / name).write_bytes(data)
                entry[kind] = f'{theme}/{name}'
                sizes[kind + 'Bytes'] = len(data)
                stats[theme]['files'] += 1
                stats[theme]['bytes'] += len(data)
                if len(data) > largest[1]:
                    largest = (f'{theme}/{name}', len(data))
            entry.update(sizes)
            row[theme] = entry
        exercises.append(row)

    manifest = {'version': 1, 'count': len(exercises), 'themes': list(themes),
                'exercises': exercises}
    (out / 'manifest.json').write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    (out / '_headers').write_text(headers(themes), encoding='utf-8')
    (out / 'index.html').write_text(index_html(len(exercises)), encoding='utf-8')
    # Without this page Cloudflare Pages answers a missing clip with index.html and status 200.
    (out / '404.html').write_text(NOT_FOUND, encoding='utf-8')
    stats['largest'] = largest
    return manifest, stats


def headers(themes):
    blocks = []
    for theme in themes:
        blocks.append(f'/{theme}/*\n  Cache-Control: {IMMUTABLE}\n  Access-Control-Allow-Origin: *\n')
    blocks.append('/manifest.json\n  Cache-Control: public, max-age=300\n  Access-Control-Allow-Origin: *\n')
    blocks.append('/*\n  X-Content-Type-Options: nosniff\n')
    return '\n'.join(blocks)


def index_html(count):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Zfour Motion clips</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:36rem;margin:3rem auto;padding:0 1rem}}</style>
</head>
<body>
<h1>Zfour Motion</h1>
<p>{count} short looping exercise clips, served as immutable static files.</p>
<p><a href="manifest.json">manifest.json</a></p>
<p>License: MIT for code and rendered media.</p>
<p><a href="{REPO}">{REPO}</a></p>
</body>
</html>
'''


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--out', default='dist')
    p.add_argument('--themes', default='light,dark')
    a = p.parse_args(argv)
    themes = [t.strip() for t in a.themes.split(',') if t.strip()]
    bad = [t for t in themes if t not in THEMES]
    if bad or not themes or len(set(themes)) != len(themes):
        sys.exit(f'error: --themes must be unique values from {", ".join(THEMES)}')
    try:
        manifest, stats = build(a.out, themes)
    except DistError as e:
        sys.exit(f'error: {e}')
    total_files = 0
    print(f"{manifest['count']} exercises -> {a.out}/")
    for t in themes:
        s = stats[t]
        total_files += s['files']
        print(f"  {t}: {s['files']} files, {s['bytes']:,} bytes ({s['bytes']/2**20:.1f} MiB)")
    print(f"  total files (with manifest, _headers, index.html, 404.html): {total_files + 4}")
    print(f"  largest: {stats['largest'][0]} ({stats['largest'][1]:,} bytes)")


if __name__ == '__main__':
    main()
