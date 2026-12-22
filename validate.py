"""Check output format, decoded frames, loop seam, borders and stills."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess, json, hashlib
import numpy as np
from PIL import Image

def inspect(spec,root=Path(".")):
    video = str(root/spec['video'])
    assert Path(video).stem == spec['id']
    info = subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',video])
    streams = json.loads(info)['streams']
    assert len(streams) == 1
    v = streams[0]
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt']) == (720,720,'h264','yuv420p')
    assert Path(video).stat().st_size<450_000, 'file over 450 KB'
    assert int(v['nb_frames']) == 30*spec['duration'] and v['avg_frame_rate']=='30/1'
    with Image.open(root/spec['poster']) as image:
        assert image.size==(720,720)
        image.verify()
    raw = subprocess.check_output(['ffmpeg','-threads','1','-loglevel','error','-xerror','-i',video,
        '-threads','1','-vf','scale=180:180','-pix_fmt','gray','-f','rawvideo','-'])
    frames=np.frombuffer(raw,dtype='uint8').reshape(-1,180,180).astype(float)
    assert len(frames)==int(v['nb_frames'])
    with Image.open(root/spec['poster']) as image:
        still=np.asarray(image.convert('L').resize((180,180),Image.BOX),float)
    apart=np.abs(frames-still).mean(axis=(1,2))
    assert apart[0]<=apart.min()+.35, ('poster is not the first frame',int(apart.argmin()))
    border=min(frames[:,:2].min(),frames[:,-2:].min(),frames[:,:,:2].min(),frames[:,:,-2:].min())
    edge_max=max(frames[:,:2].max(),frames[:,-2:].max(),frames[:,:,:2].max(),frames[:,:,-2:].max())
    changes=np.abs(frames-np.roll(frames,1,axis=0)).mean(axis=(1,2))
    # Compare against the clip's own background so dark themes are judged the same way.
    ref=np.median(np.concatenate([frames[:,:2].ravel(),frames[:,-2:].ravel(),frames[:,:,:2].ravel(),frames[:,:,-2:].ravel()]))
    deviation=max(abs(border-ref),abs(edge_max-ref))
    assert deviation<=74, ('border',border,edge_max,ref)
    assert changes[0]<=changes[1:].max()*1.25+.1, ('loop',changes[0],changes.max())
    if spec['mode']!='hold':
        assert np.ptp(frames,axis=0).max()>22, 'no motion'
    return hashlib.sha256(Path(video).read_bytes()).hexdigest()

def check(spec,root=Path(".")):
    try:return inspect(spec,root)
    except Exception as exc:
        print('FAILED',spec['id'],repr(exc),flush=True)
        return None

if __name__=='__main__':
    from catalog import catalog
    if '--all' in sys.argv:
        from expanded import catalog
    args=sys.argv[1:]
    root=Path('.')
    if '--dir' in args:
        i=args.index('--dir');root=Path(args[i+1]);del args[i:i+2]
    chosen=[x for x in args if x!='--all']
    rows=list(catalog.values()) if not chosen else [catalog[x] for x in chosen]
    with ThreadPoolExecutor(4) as pool:
        sums=list(pool.map(lambda r:check(r,root),rows))
    print(len(rows)-sums.count(None),'of',len(rows),'passed;',len(set(sums)-{None}),'distinct MP4 files')
    if None in sums:raise SystemExit(1)
