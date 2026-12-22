from catalog import moves,catalog
import geometry
from geometry import pixels,THEME,SIZE
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import subprocess,sys,json,numpy as np
FPS=30
CRF=21
MAX_BYTES=450_000  # each mp4 must stay below this; the CRF is raised per clip until it fits
ROOT=Path('.') if THEME=='studio' else Path('themes')/THEME
def out(path):return str(ROOT/path)
def frame(key,t):
    m=moves[key](t)
    m.draw()
    return pixels()
def clip_phases(spec):
    count=int(FPS*spec['duration'])
    return [0] if spec['mode']=='hold' else [j/count for j in range(count)]
def frame_clip(key):
    """Fix one camera for the whole loop, fitted to the body and equipment at every frame."""
    spec=catalog[key]
    geometry.FRAME=None
    box=geometry.measure(lambda t:moves[key](t).draw(),clip_phases(spec)+[spec['posterPhase']])
    geometry.FRAME=geometry.fit(box)
def encode(frames,path,crf):
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-s',f'{SIZE}x{SIZE}','-pix_fmt','rgb24','-r',str(FPS),'-i','-',
        '-an','-c:v','libx264','-threads','2','-crf',str(crf),'-pix_fmt','yuv420p','-movflags','+faststart',path]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for img in frames:proc.stdin.write(img)
    assert proc.returncode==0,path
def render(key):
    spec=catalog[key]
    frame_clip(key)
    count=int(FPS*spec['duration'])
    start=frame(key,0)
    assert np.max(abs(start.astype(int)-frame(key,1)))<=1,key
    Image.fromarray(frame(key,spec['posterPhase'])).save(out(spec['poster']),quality=94)
    first=start.tobytes()
    frames=[first if spec['mode']=='hold' or not j else frame(key,j/count).tobytes() for j in range(count)]
    crf=CRF
    while True:
        encode(frames,out(spec['video']),crf)
        if Path(out(spec['video'])).stat().st_size<MAX_BYTES:break
        crf+=1
        assert crf<=40,key
    if crf!=CRF:print('CRF',key,crf,flush=True)
    return key
if __name__=='__main__':
    for d in ['videos','posters']:(ROOT/d).mkdir(parents=True,exist_ok=True)
    if THEME=='studio':
        Path('exercises.json').write_text(json.dumps(list(catalog.values()),indent=2,ensure_ascii=False))
    else:
        # Same catalog as the root one (including aliases written by export.py).
        src=Path('exercises.json')
        (ROOT/'exercises.json').write_text(src.read_text() if src.is_file() else json.dumps(list(catalog.values()),indent=2,ensure_ascii=False))
    with ProcessPoolExecutor(5) as pool:
        for key in pool.map(render,sys.argv[1:] or catalog):print('OK',key,flush=True)
