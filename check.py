"""Contact sheet for reviewing poses: one row per exercise, one column per phase.

    python check.py out.png 0,.25,.5,.75 [--theme dark] id ...
"""
import sys
from PIL import Image,ImageDraw
from render import shot
args=sys.argv[1:];theme='dark'
if '--theme' in args:i=args.index('--theme');theme=args[i+1];del args[i:i+2]
out,phases,ids=args[0],[float(x) for x in args[1].split(',')],args[2:]
w=300
sheet=Image.new('RGB',(w*len(phases),w*len(ids)))
draw=ImageDraw.Draw(sheet)
for j,key in enumerate(ids):
    s=shot(key)
    for i,t in enumerate(phases):sheet.paste(Image.fromarray(s.render(round(t*s.n),w,10,4,(theme,))[theme]),(i*w,j*w))
    draw.text((8,j*w+6),key,fill=(150,150,150))
sheet.save(out)
