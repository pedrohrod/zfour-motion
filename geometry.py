from math import sin,cos,pi,sqrt
import numpy as np
SIZE=720  # output pixels per side
class Recorder:
    """Movements and equipment call this; human.py turns the recorded parts into meshes for the ray tracer."""
    def __init__(self):self.parts=[];self.mat=(0,0)
    def pad(self,x,length):self.mat=(x,length)
    def shadow(self,*_):pass  # shadows are traced
    def loft(self,data,rows,color,k):self.parts.append((np.array(data[:9+4*rows],float),rows,color,k))
lib=Recorder()
def V(x=0,y=0,z=0):return np.array((x,y,z),float)
X,Y,Z=V(1),V(0,1),V(0,0,1)
def unit(p):return p/max(1e-9,np.linalg.norm(p))
def axis(p):
    return Y if abs(unit(p)[1])<.85 else X
def loft(a,b,hint,color,rows,k=20):
    if np.linalg.norm(b-a)<.00001:return
    if abs(unit(b-a)@unit(hint))>.999:hint=axis(b-a)
    data=(*a,*b,*hint,*[v for row in rows for v in row])
    lib.loft(data,len(rows),color,k)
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
def view(cx,cy,size,yaw=.36,tilt=.185):
    """Start a new drawing and set the camera angle. The centre and size are fitted to the clip later (human.Shot)."""
    global _camera
    _camera=yaw,tilt
    lib.parts,lib.mat=[],(0,0)
