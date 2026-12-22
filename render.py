"""Render catalog clips: every theme from the same traced frames.

    python render.py [--themes studio,light,dark] [--threads 4] [id ...]
"""
import argparse,json,subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
from catalog import catalog,moves
from geometry import SIZE
FPS=30
CRF=20
SPP=12             # rays per pixel before the edge-aware filter
MAX_BYTES=450_000  # each mp4 must stay below this; the CRF is raised per clip until it fits
THEMES=('studio','light','dark')
def root(theme):return Path('.') if theme=='studio' else Path('themes')/theme
def encode(frames,path,crf):
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-s',f'{SIZE}x{SIZE}','-pix_fmt','rgb24','-r',str(FPS),'-i','-',
        '-an','-c:v','libx264','-preset','slow','-threads','2','-crf',str(crf),'-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for img in frames:proc.stdin.write(img)
    assert proc.returncode==0,path
_human=None
def shot(key):
    global _human
    from human import Human,Shot
    _human=_human or Human()
    spec=catalog[key]
    return Shot(_human,moves[key],1 if spec['mode']=='hold' else int(FPS*spec['duration']))
def render(key,themes=THEMES,threads=4):
    spec=catalog[key]
    count=int(FPS*spec['duration'])
    s=shot(key)
    # A movement that returns the way it came needs only half of its frames.
    source=[0 if s.n==1 else min(j,count-j) if s.mirror else j for j in range(count)]
    done={i:s.render(i,SIZE,SPP,threads,themes) for i in sorted(set(source))}
    # The loop starts on the poster, so a player can swap the picture for the video without a jump.
    start=round(spec['posterPhase']*count)%count
    source=source[start:]+source[:start]
    poster=source[0]
    for theme in themes:
        out=root(theme)
        Image.fromarray(done[poster][theme]).save(out/spec['poster'],quality=92)
        for crf in range(CRF,41):
            encode([done[i][theme].tobytes() for i in source],out/spec['video'],crf)
            if (out/spec['video']).stat().st_size<MAX_BYTES:break
        else:raise AssertionError(f'{key} does not fit in {MAX_BYTES} bytes')
        if crf!=CRF:print('CRF',theme,key,crf,flush=True)
    return key
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('ids',nargs='*');p.add_argument('--themes',default=','.join(THEMES));p.add_argument('--threads',type=int,default=4);p.add_argument('--workers',type=int,default=2)
    a=p.parse_args();themes=a.themes.split(',')
    if set(themes)-set(THEMES):raise SystemExit('themes must be among '+', '.join(THEMES))
    text=json.dumps(list(catalog.values()),indent=2,ensure_ascii=False)
    if Path('exercises.json').is_file():text=Path('exercises.json').read_text(encoding='utf-8')  # keeps the aliases written by export.py
    for t in themes:
        for d in('videos','posters'):(root(t)/d).mkdir(parents=True,exist_ok=True)
        (root(t)/'exercises.json').write_text(text,encoding='utf-8')
    with ProcessPoolExecutor(a.workers) as pool:
        for key in pool.map(render,a.ids or catalog,*[[x]*len(a.ids or catalog) for x in(themes,a.threads)]):print('OK',key,flush=True)
