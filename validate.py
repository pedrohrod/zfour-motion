from render import *
for key,spec in catalog.items():
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',spec['video']]))['streams']
    assert len(meta)==1
    v=meta[0]
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(540,540,'h264','yuv420p')
    assert int(v['nb_frames'])==FPS*spec['duration'] and v['avg_frame_rate']=='30/1'
    assert np.array_equal(frame(key,0),frame(key,1)),key
    Image.open(spec['poster']).verify()
    raw=subprocess.check_output(['ffmpeg','-loglevel','error','-xerror','-i',spec['video'],'-vf','scale=135:135','-pix_fmt','gray','-f','rawvideo','-'])
    a=np.frombuffer(raw,dtype='uint8').reshape(-1,135,135).astype(float)
    assert len(a)==int(v['nb_frames'])
    edges=249-min(a[:,:2].min(),a[:,-2:].min(),a[:,:,:2].min(),a[:,:,-2:].min())
    change=np.abs(a-np.roll(a,1,axis=0)).mean(axis=(1,2))
    print(key,len(a),'max edge',edges,'seam',round(float(change[0]),2),'max step',round(float(change.max()),2))
    assert edges<75,key
    assert change[0]<=change[1:].max()*1.25+.1,key
    if spec['mode']!='hold':assert change.max()>.1
print('validated',len(catalog))
