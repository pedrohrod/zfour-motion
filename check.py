from catalog import moves
from geometry import pixels
from PIL import Image
import sys
ids=list(moves)[int(sys.argv[1]):int(sys.argv[2])]
ts=list(map(float,sys.argv[3:]))
w=232
out=Image.new('RGB',(w*len(ts),w*len(ids)))
for j,name in enumerate(ids):
 for i,t in enumerate(ts):
    m=moves[name](t)
    m.draw()
    out.paste(Image.fromarray(pixels()).resize((w,w)),(i*w,j*w))
out.save('/tmp/poses.jpg',quality=93)
