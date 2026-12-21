from catalog import moves,catalog
from geometry import pixels
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import subprocess,sys,json,numpy as np
FPS=30
def frame(key,t):
    m=moves[key](t)
    m.draw()
    return pixels()
def render(key):
    spec=catalog[key]
    count=int(FPS*spec['duration'])
    start=frame(key,0)
    assert np.max(abs(start.astype(int)-frame(key,1)))<=1,key
    Image.fromarray(frame(key,spec['posterPhase'])).save(spec['poster'],quality=94)
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-s','540x540','-pix_fmt','rgb24','-r',str(FPS),'-i','-',
        '-an','-c:v','libx264','-threads','2','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',spec['video']]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for j in range(count):
            img=start if spec['mode']=='hold' or not j else frame(key,j/count)
            proc.stdin.write(img.tobytes())
    assert proc.returncode==0,key
    return key
if __name__=='__main__':
    for d in ['videos','posters']:Path(d).mkdir(exist_ok=True)
    Path('exercises.json').write_text(json.dumps(list(catalog.values()),indent=2,ensure_ascii=False))
    with ProcessPoolExecutor(5) as pool:
        for key in pool.map(render,sys.argv[1:] or catalog):print('OK',key,flush=True)
