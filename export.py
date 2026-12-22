"""Build a portable distribution or just the offline index."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--all', action='store_true', help='Include experimental renders')
parser.add_argument('--index-only', action='store_true')
options = parser.parse_args()
from catalog import catalog
base = list(catalog.values())
from expanded import catalog as full, db, refs, reuse

def dump(path, rows):
    Path(path).write_text(json.dumps(rows, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')

def gallery(rows):
    template = Path('gallery.html').read_text()
    return template.replace('/*CATALOG*/[]',json.dumps(rows,ensure_ascii=False).replace('</','<\\/'))

def hash_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

mapping = []
for i, source in enumerate(db):
    key=refs[source['slug']]
    mapping.append(dict(slug=source['slug'],moveKitId=source['id'],exerciseId=key,
                        status='base-match' if i in reuse else 'experimental'))
    full[key].setdefault('aliases',[]).append(source['name'])

dump('data/crosswalk.json',mapping)
dump('exercises.json',base)
Path('index.html').write_text(gallery(base))
rows=list(full.values()) if options.all else base
dist=Path('dist')
dist.mkdir(exist_ok=True)
unique={}
for row in rows:
    key=row['id']
    checksum=hash_file(row['video'])
    if checksum in unique:
        row['sharedWith']=unique[checksum]
    else:
        unique[checksum]=key
    row['sha256']=checksum
    assert Path(row['poster']).is_file(),key
print(len(rows),'entries,',len(unique),'distinct encoded videos')
if options.all:
    dump('all-exercises.json',rows)
    Path('all.html').write_text(gallery(rows))
if not options.index_only:
    name='zfour-motion-complete' if options.all else 'zfour-motion'
    files=['index.html','exercises.json','preview.mp4','README.md','requirements.txt',
           'Makefile','requested.tsv','gallery.html','tracer.cpp','ATTRIBUTION.md',
           'data/movekit.json','data/crosswalk.json','.gitignore','LICENSE','REVIEW.md']
    files.extend(sorted(str(x) for x in Path('.').glob('*.py')))
    files.extend(sorted(str(x) for x in Path('assets/athlete').iterdir()))
    if options.all:
        files+=['all-exercises.json','all.html']
    files.extend(row[field] for row in rows for field in ['video','poster'])
    with zipfile.ZipFile(dist/(name+'.zip'),'w',zipfile.ZIP_DEFLATED) as bundle:
        for file in files:bundle.write(file, name+'/'+file)
