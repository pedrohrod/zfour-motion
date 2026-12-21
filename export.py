from catalog import catalog
from pathlib import Path
from base64 import b64encode
import json,sys,zipfile
output=Path(sys.argv[1] if len(sys.argv)>1 else 'dist')
output.mkdir(exist_ok=True,parents=True)
def gallery(data):
    return Path('gallery.html').read_text().replace('/*CATALOG*/[]',json.dumps(data,ensure_ascii=False))
data=list(catalog.values())
assert data==json.loads(Path('exercises.json').read_text())
Path('index.html').write_text(gallery(data))
with zipfile.ZipFile(output/'Zfour-Motion-v2.zip','w',8) as z:
    for p in ('README.md','index.html','gallery.html','catalog.py','athlete.py','geometry.py','equipment.py',
              'movements.py','render.py','studio.cpp','export.py','validate.py','exercises.json','requirements.txt','check.py'):
        z.write(p)
    for row in data:
        for field,mime in [('video','video/mp4'),('poster','image/jpeg')]:
            p=Path(row[field])
            z.write(p)
            row[field]=f'data:{mime};base64,'+b64encode(p.read_bytes()).decode()
(output/'Zfour-Galeria-v2.html').write_text(gallery(data))
