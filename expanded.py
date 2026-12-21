from studies import *
from catalog import catalog,moves
from pathlib import Path
def study(i,t):
    f=by_index[i]
    g=gearname(i)
    q=wave(t)
    if f in list(families)[:14]:return legs(i,t,q,g,f)
    if f in list(families)[14:22]:return upper(i,t,q,g,f)
    return other(i,t,q,g,f)
refs={}
for i,d in enumerate(db):
    key=reuse.get(i,'mk_'+d['id'])
    refs[d['slug']]=key
    if i in reuse:continue
    moves[key]=lambda t,i=i:study(i,t)
    catalog[key]=dict(id=key,name={'en':d['name']},group=by_index[i],equipment=', '.join(d['equipment']),mode='hold' if i in {185,197,272,323,332,461,463,473,497,536,578,621,638,662,680} else 'study',duration=2 if by_index[i] in ['run','jump','carry','bike'] else 3,posterPhase=.32,video='videos/'+key+'.mp4',poster='posters/'+key+'.jpg',sourceSlug=d['slug'],review='unreviewed')
if __name__=='__main__':
    from render import render,frame,ProcessPoolExecutor
    import sys
    requested=set(sys.argv[1:])
    unknown=requested-set(by_index_key for by_index_key in catalog if by_index_key.startswith('mk_'))
    if unknown:raise SystemExit(f'Unknown study IDs: {sorted(unknown)}')
    keys=[refs[db[i]['slug']] for i in by_index if not requested or refs[db[i]['slug']] in requested]
    with ProcessPoolExecutor(6) as pool:
        todo=[(k,pool.submit(render,k)) for k in keys]
        for k,job in todo:
            try:print('OK',job.result(),flush=True)
            except Exception as e:raise RuntimeError(k) from e
