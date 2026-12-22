from math import sin,cos,pi,sqrt
import ctypes as c
import numpy as np
from pathlib import Path
lib=c.CDLL(str(Path(__file__).resolve().with_name('studio.so')))
lib.start.argtypes=[c.c_double]*5
lib.shadow.argtypes=[c.c_double]*4
lib.pad.argtypes=[c.c_double]*2
lib.backdrop.argtypes=[c.c_int]*3
lib.decorations.argtypes=[c.c_int]
lib.measure.argtypes=[c.c_int]
SIZE=lib.out_size()  # output pixels per side, set by studio.cpp
import os
THEME=os.environ.get('ZM_THEME','studio')
BACKDROPS={'studio':(249,248,245),'light':(255,255,255),'dark':(18,19,22)}
if THEME not in BACKDROPS:raise SystemExit('ZM_THEME must be studio, light or dark')
lib.backdrop(*BACKDROPS[THEME])
def V(x=0,y=0,z=0):return np.array((x,y,z),float)
X,Y,Z=V(1),V(0,1),V(0,0,1)
def unit(p):return p/max(1e-9,np.linalg.norm(p))
def axis(p):
    return Y if abs(unit(p)[1])<.85 else X
def loft(a,b,hint,color,rows,k=20):
    if np.linalg.norm(b-a)<.00001:return
    if abs(unit(b-a)@unit(hint))>.999:hint=axis(b-a)
    data=(*a,*b,*hint,*[v for row in rows for v in row])
    lib.loft((c.c_double*len(data))(*data),len(rows),color,k)
def rod(a,b,r,color,w=None,hint=None,k=16):
    w=w or r
    loft(a,b,axis(b-a) if hint is None else hint,color,
         [(0,.0001,.0001,0),(0,r,w,0),(1,r,w,0),(1,.0001,.0001,0)],k)
def oval(p,r,color,w=None,h=None,up=Y,f=X):
    w=w or r
    h=h or r
    loft(p,p+up*h,f,color,[(sin(i*.13),r*cos(i*.13),w*cos(i*.13),0) for i in range(-12,13,2)])
def box(p,x,y,z,color):
    rod(p-Y*y/2,p+Y*y/2,x*.7071,color,z*.7071,X,4)
def ik(a,b,bend,l=.44,r=.43):
    vec=b-a
    d=max(.0001,np.linalg.norm(vec))
    n=vec/d
    u=(d*d+l*l-r*r)/(2*d)
    return a+n*u+unit(bend-n*(bend@n))*sqrt(max(0,l*l-u*u))
FRAME=None  # (u centre, v centre, size) in camera-plane metres; overrides view() when set
FILL=.88    # share of the frame taken by the longest side of the clip's bounding box
def view(cx,cy,size,yaw=.36,tilt=.185):
    global _camera
    _camera=yaw,tilt
    if FRAME:
        uc,vc,size=FRAME
        # World point on the floor plane (z=0) whose projection is the box centre.
        cx=uc/cos(yaw)
        cy=(vc+cx*sin(tilt)*sin(yaw))/cos(tilt)
    lib.start(cx,cy,size,yaw,tilt)
def decorations(on):lib.decorations(int(on))
def measure(draw,phases):
    """Projected bounding box (u0,u1,v0,v1, metres) of every part drawn at the given phases.

    draw(t) builds the pose and calls its draw(). Floor shadows are ignored; the floor mat counts.
    """
    global FRAME
    FRAME=None
    box=(c.c_double*4)()
    lib.measure(1)
    try:
        for t in phases:draw(t)
        lib.bounds(box)
    finally:lib.measure(0)
    return tuple(box)
def fit(box,fill=FILL):
    """Fixed camera (u centre, v centre, size) putting the longest side of box at fill of the frame."""
    u0,u1,v0,v1=box
    return (u0+u1)/2,(v0+v1)/2,max(u1-u0,v1-v0)/fill
def pixels():
    im=np.empty((SIZE,SIZE,3),np.uint8)
    lib.finish(c.c_void_p(im.ctypes.data))
    return im[:,::-1].copy()
