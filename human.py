"""The skinned, textured athlete: takes the poses of movements.py, extra.py and legs.py and renders whole loops."""
import ctypes as c,numpy as np
from math import sin,cos,pi,sqrt
from pathlib import Path
import geometry,equipment,avatar
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'/'athlete'
X,Y,Z=geometry.X,geometry.Y,geometry.Z
unit=geometry.unit
fp=c.POINTER(c.c_float);ip=c.POINTER(c.c_int)
rt=c.CDLL(str(ROOT/'tracer.so'))
rt.lights.argtypes=[c.c_float]*2
rt.solid.argtypes=[c.c_int,fp,fp,c.c_float,c.c_float,c.c_float]
rt.render.argtypes=[c.c_int]*4+[fp,fp,c.c_float,c.c_float,c.c_float]
rt.compose.argtypes=[fp,c.c_float,c.c_float,fp,c.c_float,c.c_void_p]
def F(a):a=np.ascontiguousarray(a,np.float32);return a,a.ctypes.data_as(fp)

# ---------------------------------------------------------------- equipment
def lin(v):v=np.asarray(v,float);return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def rgb(h):return lin(np.array([h>>16,h>>8&255,h&255])/255)
METAL={equipment.STEEL,0x596771}
LOOK={equipment.STEEL:0xc9ced4,0x596771:0x9aa1a9,equipment.RUBBER:0x26292e}
def loft_mesh(v,m,k,i=0):
    # later parts sit a hair proud of earlier ones, so coplanar faces (plate and hub) never fight
    a,b,h=v[:3].copy(),v[3:6].copy(),v[6:9];e=unit(b-a)*.0004*(i%12);a=a-e;b=b+e;rows=v[9:].reshape(m,4);t=unit(b-a);w=unit(np.cross(h,t));f=np.cross(t,w)
    if k!=4:k=max(k,40)if k!=8 else 48
    an=(np.arange(k)+(.5 if k==4 else 0))*2*pi/k
    p=a+(b-a)*rows[:,None,:1]+f*(rows[:,None,3:4]+rows[:,None,1:2]*np.cos(an)[None,:,None])+w*(rows[:,None,2:3]*np.sin(an)[None,:,None])
    i=np.arange(k);n=(i+1)%k;t=[]
    q0,q1,q2,q3=p[:-1][:,i],p[1:][:,i],p[1:][:,n],p[:-1][:,n]
    return np.concatenate([np.stack([q0,q1,q2],2).reshape(-1,3,3),np.stack([q0,q2,q3],2).reshape(-1,3,3)])

# ---------------------------------------------------------------- avatar
def frame(a,front):
    """Columns: axis a, front (made perpendicular), hinge."""
    a=unit(a);f=unit(front-a*(front@a));return np.stack([a,f,cross(a,f)],1)
def cross(a,b):return np.array([a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]])
def quat(R):
    t=np.trace(R)
    if t>0:s=sqrt(t+1)*2;q=[s/4,(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s]
    else:
        i=int(np.argmax(np.diag(R)));j,k=(i+1)%3,(i+2)%3;s=sqrt(max(1e-12,R[i,i]-R[j,j]-R[k,k]+1))*2
        q=[0]*4;q[0]=(R[k,j]-R[j,k])/s;q[i+1]=s/4;q[j+1]=(R[j,i]+R[i,j])/s;q[k+1]=(R[k,i]+R[i,k])/s
    return np.array(q)/np.linalg.norm(q)
def qmul(a,b):
    aw,ax,ay,az=np.moveaxis(a,-1,0);bw,bx,by,bz=np.moveaxis(b,-1,0)
    return np.stack([aw*bw-ax*bx-ay*by-az*bz,aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw],-1)
def qrot(q,v):
    u=q[...,1:];t=2*np.cross(u,v);return v+q[...,:1]*t+np.cross(u,t)
def rot(ax,an):
    ax=unit(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+sin(an)*K+(1-cos(an))*K@K
def swing(a,b):
    a,b=unit(a),unit(b);v=cross(a,b);s=np.linalg.norm(v);d=a@b
    if s<1e-7:return np.eye(3) if d>0 else rot(cross(a,X if abs(a[0])<.9 else Y),pi)
    return rot(v,np.arctan2(s,d))
def part(R,t):
    """Fraction t of a rotation."""
    q=quat(R);q=q if q[0]>0 else -q;an=2*np.arccos(min(1,q[0]))
    return np.eye(3) if an<1e-6 else rot(q[1:],an*t)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)

class Human:
    SCALE=1.05
    def __init__(s,look=None):
        b=avatar.read(str(ASSETS/'athlete.fbx'));k=s.SCALE
        s.J={n:p*k for n,p in b['J'].items()};P=b['P']*k;s.par=b['parent']
        # weld (material borders duplicate vertices)
        key=np.round(P/2e-5).astype(np.int64);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
        s.V=P[first];w=b['w'][first];F0=inv[b['F']];UI=b['UI'];good=(F0[:,0]!=F0[:,1])&(F0[:,1]!=F0[:,2])&(F0[:,0]!=F0[:,2])
        good&=b['M']<2;s.F=F0[good];s.UV=b['UV'].astype(float);s.UI=UI[good];s.M=b['M'][good].astype(np.int32)
        # one level of tessellation, shared edge midpoints
        E=np.sort(np.concatenate([s.F[:,[0,1]],s.F[:,[1,2]],s.F[:,[2,0]]]),1);u,ei=np.unique(E,axis=0,return_inverse=True);s.E=u;ei=ei.ravel().reshape(3,-1).T+len(s.V)
        f=s.F;s.F2=np.concatenate([np.stack([f[:,0],ei[:,0],ei[:,2]],1),np.stack([ei[:,0],f[:,1],ei[:,1]],1),np.stack([ei[:,2],ei[:,1],f[:,2]],1),ei])
        t=s.UV[s.UI];m01,m12,m20=(t[:,0]+t[:,1])/2,(t[:,1]+t[:,2])/2,(t[:,2]+t[:,0])/2
        s.T2=np.concatenate([np.stack([t[:,0],m01,m20],1),np.stack([m01,t[:,1],m12],1),np.stack([m20,m12,t[:,2]],1),np.stack([m01,m12,m20],1)]);s.M2=np.tile(s.M,4)
        uk=np.round(s.T2.reshape(-1,2)*16384).astype(np.int64);_,s.tv=np.unique(np.c_[s.F2.reshape(-1),uk],axis=0,return_inverse=True);s.tv=s.tv.ravel()
        s.wt=w;s.names=b['names'];s.order=np.argsort(-w,1)[:,:4];s.W=np.take_along_axis(w,s.order,1);s.W/=s.W.sum(1,keepdims=True)
        s.id={n:i for i,n in enumerate(s.names)}
        J=s.J;s.hipB=(J['L Thigh']+J['R Thigh'])/2;s.len={}
        for q in 'LR':s.len[q]=[np.linalg.norm(J[q+a]-J[q+b_]) for a,b_ in((' Thigh',' Calf'),(' Calf',' Foot'),(' UpperArm',' Forearm'),(' Forearm',' Hand'))]
        s.textures(look or {})
        for i,(a,d) in enumerate(s.tex):rt.texture(i,a.shape[1],a.shape[0],F(a)[1],F(d)[1])
    # palette: the shirt, shorts and shoes are recoloured from the photographed fabric, folds stay
    def textures(s,look):
        s.tex=[]
        for part_ in ('body','head'):
            im=lambda k:np.asarray(Image.open(ASSETS/f'{part_}_{k}.png'),float)/255
            col,nr,sp=im('color'),im('normal'),im('specular');mx,mn=col.max(2),col.min(2);sat=(mx-mn)/np.maximum(mx,1e-3);r,g,b=np.moveaxis(col,2,0)
            skin=((r>g*1.04)&(g>b*.98)&(sat>.12)&(mx>.33)).astype(float)
            H,Wd=mx.shape;yy,xx=np.mgrid[0:H,0:Wd]/float(H)
            if part_=='body':
                blue=(b>r*1.12);shirt=(xx>.30)&(xx<.72)&(skin<.5);shorts=(yy<.20)&~((xx>.31)&(xx<.70))
                lum=(.3*r+.59*g+.11*b);c1=lin(np.array(look.get('shirt',(.60,.64,.68))));c2=lin(np.array(look.get('panel',(.34,.37,.41))));c3=lin(np.array(look.get('shorts',(.15,.165,.185))))
                out=lin(col);light=smooth((b-.36)/.12)[...,None];fold=np.clip(lum/np.where(light[...,0]>.5,.30,.17),.45,1.5)[...,None]
                sh=(c1*light+c2*(1-light))*fold**1.1;out=np.where(shirt[...,None],sh,out);out=np.where(shorts[...,None],c3*np.clip(lum/.84,.3,1.15)[...,None]**1.6,out);skin=np.where(shirt|shorts,0,skin)
                ids=[s.id[q+b_] for q in 'LR' for b_ in(' Foot',' Toe0')];ft=(s.wt[s.F][:,:,ids].sum(2)>.5).all(1)&(s.M==0);mk=Image.new('L',(Wd,H));dr=ImageDraw.Draw(mk)
                for t3 in s.UV[s.UI[ft]]:dr.polygon([(float(a%1)*Wd,(1-float(c_%1))*H) for a,c_ in t3],fill=255)
                shoe=np.asarray(mk.filter(ImageFilter.MaxFilter(3)))>0;g_=out.min(2,keepdims=True)*.35+out.mean(2,keepdims=True)*.65;out=np.where(shoe[...,None],np.minimum(g_,.66)*np.array([.97,1,1.04]),out);skin=np.where(shoe,0,skin)
            else:out=lin(col)
            if part_=='head':
                hair=(mx<.42)&(yy<.52);out=np.where(hair[...,None],out*np.array(look.get('hair',(.75,.72,.72))),out);skin=np.where(yy>.68,0,skin)
            skin=np.asarray(Image.fromarray((skin*255).astype('u1')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.5)),float)/255
            out=np.where(skin[...,None]>.5,out*np.array(look.get('skin',(.93,.86,.82))),out)
            n=nr*2-1;amp=look.get('relief',1.25);n[...,:2]*=amp;n/=np.linalg.norm(n,axis=2,keepdims=True);n[...,1]*=look.get('gy',1)
            s.tex.append((np.dstack([out,skin]).astype('f4'),np.dstack([n,sp]).astype('f4')))
    # ------------------------------------------------------------ retarget one Athlete pose
    def pose(s,m,grip=None,fix=None):
        fix=fix or {};s.log={};J=s.J;R={};O={}                    # bone -> world rotation (from bind) and joint position
        z=m.S(1)-m.S(-1);z=unit(z);u=unit(m.u);f=unit(cross(u,m.z));Rp=np.stack([f,u,unit(m.z)],1)
        if getattr(m,'pelvis',None) is not None:pu=unit(m.pelvis);Rp=np.stack([unit(cross(pu,m.z)),pu,unit(m.z)],1)
        f2=unit(cross(u,z));u2=cross(z,f2);Rc=np.stack([f2,u2,z],1);D=Rc@Rp.T
        hip=np.array(m.hip,float)+Y*fix.get('body',0)
        def put(n,Rn,o):R[n]=Rn;O[n]=o
        put('Pelvis',Rp,hip+Rp@(J['Pelvis']-s.hipB));put('Bip01',Rp,O['Pelvis'])
        prev='Pelvis'
        for n,t in (('Spine',.2),('Spine1',.55),('Spine2',1)):
            o=O[prev]+R[prev]@(J[n]-J[prev]);put(n,part(D,t)@Rp,o);prev=n
        chest=lambda p:O['Spine2']+Rc@(p-J['Spine2'])
        gaze=unit(m.gaze);nod=fix.get('head',0)/.17;gaze=unit(gaze+f*(nod if f[1]>=0 else -nod));face=cross(gaze,z)*cos(m.turn if abs(m.z@z)>.999 else 0)+z*sin(m.turn if abs(m.z@z)>.999 else 0);face=unit(face-gaze*(face@gaze));Rh=np.stack([face,gaze,cross(face,gaze)],1)
        put('Neck',part(Rh@Rc.T,.45)@Rc,chest(J['Neck']));put('Head',Rh,O['Neck']+R['Neck']@(J['Head']-J['Neck']))
        for side in (1,-1):
            q='R' if side>0 else 'L'
            # ---- leg
            k0,a0,d=m.legs[side];d=unit(d);fu=unit(cross(m.z,d));Rf=np.stack([d,fu,cross(d,fu)],1)
            H=O['Pelvis']+Rp@(J[q+' Thigh']-J['Pelvis']);A=np.array(a0,float)+fu*(J[q+' Foot'][1]-.003*1.05-.072)+d*(J[q+' Foot'][0]-J['L Foot'][0])+Y*fix.get(q+'foot',0)
            l1,l2=s.len[q][:2];K=s.joint(H,A,k0,l1,l2,f,fix,q+'knee');h=K-H;sh=A-K
            tf=s.front(h,sh,f,u,-1)
            put(q+' Thigh',frame(h,tf)@frame(J[q+' Calf']-J[q+' Thigh'],X).T,H)
            hinge=cross(unit(h),tf);put(q+' Calf',frame(sh,cross(hinge,sh))@frame(J[q+' Foot']-J[q+' Calf'],X).T,K)
            put(q+' Foot',Rf,A);toe=A+Rf@(J[q+' Toe0']-J[q+' Foot']);td=d*0+V3(d[0],0,d[2])+V3(fu[0],0,fu[2]);bend=0
            if d[1]<-.05 and np.linalg.norm(td)>.05:bend=smooth((.16-toe[1])/.06)*np.arccos(np.clip(unit(td)@d,-1,1))
            put(q+' Toe0',rot(cross(d,fu),min(bend,1.25))@Rf,toe)
            # ---- arm
            e0,p=m.arms[side];p=np.array(p,float);S=chest(J[q+' UpperArm']);ar=unit(p-S);up=max(0,ar@u2);fo=max(0,ar@f2)
            S=S+u2*(.055*up**1.5)-z*side*.028*up+f2*.030*fo**2-u2*.01*fo;C=chest(J[q+' Clavicle'])
            put(q+' Clavicle',part(swing(Rc@(J[q+' UpperArm']-J[q+' Clavicle']),S-C),1)@Rc,C)
            grip_=getattr(m,'grips',{}).get(side) or grip;mode=grip_ or ('open' if getattr(m,'palms',False) else 'relax');l1,l2=s.len[q][2:]
            # an empty hand near the floor turns flat gradually; a closed one keeps its grip
            fl=0. if grip_ else float(smooth((.19-p[1])/.11))
            if mode=='open':
                hd=unit(V3(p[0]-S[0],0,p[2]-S[2]));W=V3(p[0],p[1],p[2])-hd*.045;pn=-Y
            else:
                hd=unit(p-np.array(e0,float));pn=cross(hd,m.z) if mode=='bar' else (cross(m.z,hd) if mode=='under' else -z*side)
                W=p-hd*.088-unit(pn-hd*(pn@hd))*.028 if mode!='relax' else S+unit(p-S)*(l1+l2)*min(.9985,np.linalg.norm(p-m.S(side))/.646*1.015)
            if fl>0:
                hf=unit(X+Z*side*.10);W=W*(1-fl)+(V3(p[0],max(p[1],.036),p[2])-X*.045)*fl
            if mode!='open' and fl==0 and np.linalg.norm(W-S)>(l1+l2)*1.03:s.log[q+'far']=np.linalg.norm(W-S)/(l1+l2)
            E=s.joint(S,W,e0,l1,l2,-f2,fix,q+'elbow');ua=E-S;fa=W-E
            if mode!='open':hd=unit(fa)
            if fl>0:hd=unit(unit(hd)*(1-fl)+hf*fl);pn=unit(unit(pn)*(1-fl)-Y*fl)
            pn=unit(pn-hd*(pn@hd));uf=s.front(ua,fa,f2,u2,1);B=lambda n:J[q+' '+n]
            b1,b2=B('Forearm')-B('UpperArm'),B('Hand')-B('Forearm');put(q+' UpperArm',frame(ua,uf)@frame(b1,b2).T,S)
            hg=cross(unit(ua),uf);hg0=cross(unit(b1),unit(b2-unit(b1)*(b2@unit(b1))))
            Rfa=frame(fa,cross(hg,fa))@frame(b2,cross(hg0,b2)).T;put(q+' Forearm',Rfa,E)
            hd0=unit(B('Finger2')-B('Hand'));k0_=B('Finger4')-B('Finger1');pn0=cross(hd0,k0_);pn0=pn0 if pn0@V3(0,-.6,-side*.7)>0 else -pn0
            Rw=frame(hd,pn)@frame(hd0,pn0).T;put(q+' Hand',Rw,W)
            curl={'flat':(-12,2,2),'open':(4,8,6),'relax':(14,20,12),'bar':(66,84,52),'under':(66,84,52),'bell':(66,84,52)};curl=[a_*(1-fl)+b_*fl for a_,b_ in zip(curl[mode],curl['flat'])];cx0=cross(hd0,unit(pn0-hd0*(pn0@hd0)))
            for n in '1234':
                Rk=np.eye(3);pr='Hand'
                for j,suf in enumerate(('','1','2')):
                    b='Finger'+n+suf;Rk=rot(cx0,np.radians(curl[j]+(3*int(n)*(1-fl) if mode=='relax' else 0)))@Rk;put(q+' '+b,Rw@Rk,O[q+' '+pr]+R[q+' '+pr]@(B(b)-B(pr)));pr=b
            g=mode in('bar','under','bell');g=g and fl<.5;ts=1 if cross(hd0,pn0)@k0_>0 else -1;Rk=rot(hd0,np.radians((55 if g else -24*fl)*ts));pr='Hand'
            for j,suf in enumerate(('0','01','02')):
                b='Finger'+suf
                if j and g:Rk=rot(cx0,np.radians(38))@Rk
                put(q+' '+b,Rw@Rk,O[q+' '+pr]+R[q+' '+pr]@(B(b)-B(pr)));pr=b
            # twist carried along the limbs so the skin does not wring at the wrist and shoulder
            def tw(Ra,ax):
                x=quat(Ra);an=2*np.arctan2(x[1:]@unit(ax),x[0]);return (an+pi)%(2*pi)-pi
            def keep(k_,an):s.log[k_]=an;return fix.get(k_,an)
            s.tw[q+' Forearm']=(b2,B('Forearm'),keep(q+'wrist',tw(Rfa.T@Rw@frame(hd0,pn0)@frame(unit(b2),pn0).T,b2)),0)
            sw=swing(Rc@b1,ua)@Rc;s.tw[q+' UpperArm']=(b1,B('UpperArm'),0,keep(q+'shoulder',tw(R[q+' UpperArm'].T@sw,b1)))
        s.R,s.O=R,O
    def front(s,a,b,f,u,sign):
        """Direction the joint opens to, kept steady when the limb is almost straight."""
        a=unit(a);c_=unit(b);c_=(c_-a*(c_@a))*sign;rf=swing(-u,a)@f;return unit(c_+.10*rf)
    def joint(s,A,B,hint,l1,l2,fall,fix,name):
        v=B-A;d=np.linalg.norm(v);n=v/d;d1=min(d,(l1+l2)*.9985);x=(d1*d1+l1*l1-l2*l2)/(2*d1);h=sqrt(max(0,l1*l1-x*x));b=np.array(hint,float)-A;b=b-n*(b@n)
        if np.linalg.norm(b)<.012:b=b+fall*.02;b=b-n*(b@n)
        s.log[name]=(n,b);b=fix.get(name,b);b=b-n*(b@n)
        return A+n*x*(d/d1)+unit(b)*h
    def skin(s,m,grip=None,fix=None):
        s.tw={};s.pose(m,grip,fix);n=len(s.names);q=np.zeros((n,4));t=np.zeros((n,3));q[:,0]=1
        done=set(s.R)
        for b in s.names:
            a=b
            while a not in done:a=s.par.get(a,'Pelvis')
            q[s.id[b]]=quat(s.R[a]);t[s.id[b]]=s.O[a]-s.R[a]@s.J[a]
        Q=q[s.order].copy();P=np.repeat(s.V[:,None],4,1)
        for b,(ax,o,end,start) in s.tw.items():
            i,j=np.nonzero(s.order==s.id[b]);k=np.clip((s.V[i]-o)@ax/(ax@ax),0,1);an=end*smooth(k*1.05)+start*.75*(1-smooth(k*1.4));ax=unit(ax)
            tq=np.c_[np.cos(an/2),np.sin(an/2)[:,None]*ax];P[i,j]=o+qrot(tq,s.V[i]-o);Q[i,j]=qmul(Q[i,j],tq)
        # dual quaternion blend keeps volume at knees, hips and elbows. translation is solved for the twisted rest point
        Pw=qrot(q[s.order],P)+t[s.order];T_=Pw-qrot(Q,s.V[:,None])
        sg=np.sign((Q*Q[:,:1]).sum(-1,keepdims=True));sg[sg==0]=1;Q=Q*sg;Td=np.concatenate([np.zeros(T_.shape[:2]+(1,)),T_],-1);dq=.5*qmul(Td,Q)
        w=s.W[...,None];A=(Q*w).sum(1);B=(dq*w).sum(1);l=np.linalg.norm(A,axis=1,keepdims=True);A/=l;B/=l;cj=A*np.array([1,-1,-1,-1]);tr=2*qmul(B,cj)[:,1:]
        return qrot(A,s.V)+tr
    def mesh(s,V):
        def nrm(V,F_):
            f=np.cross(V[F_[:,1]]-V[F_[:,0]],V[F_[:,2]]-V[F_[:,0]]);n=np.zeros_like(V)
            for k in range(3):
                for j in range(3):n[:,j]+=np.bincount(F_[:,k],f[:,j],len(V))
            return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
        n=nrm(V,s.F);a,b=s.E.T;mid=(V[a]+V[b])/2
        pa=mid-((mid-V[a])*n[a]).sum(1,keepdims=True)*n[a];pb=mid-((mid-V[b])*n[b]).sum(1,keepdims=True)*n[b];mid=mid*.4+(pa+pb)*.3
        V2=np.concatenate([V,mid]);n2=nrm(V2,s.F2);p=V2[s.F2];uv=s.T2;e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0];d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
        det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];sg=np.sign(det)[:,None];tg=(e1*d2[:,1:]-e2*d1[:,1:])*sg;bt=(e2*d1[:,:1]-e1*d2[:,:1])*sg;m_=s.tv.max()+1;tt=np.zeros((m_,3))
        for k in range(3):
            for j in range(3):tt[:,j]+=np.bincount(s.tv[k::3],tg[:,j],m_)
        return p,n2[s.F2],tt[s.tv].reshape(-1,3,3),uv,s.M2
def V3(*a):return np.array(a,float)

# ---------------------------------------------------------------- one loop, solved as a whole
def soften(a,sig=1.6,grow=0):
    a=np.asarray(a,float);n=len(a);k=np.arange(-6,7)
    if n<13:return a
    if grow:a=np.max([np.roll(a,j,0) for j in range(-grow,grow+1)],0)
    g=np.exp(-k*k/(2*sig*sig));g/=g.sum();return sum(np.roll(a,j,0)*w for j,w in zip(k,g))
def steady(axes,poles,sig=2.):
    """Bend direction of a joint over the loop, as an angle around the limb. A limb that is nearly straight has no
    clear direction, so it follows its neighbours and turns instead of snapping to the other side."""
    n=len(axes);L=np.linalg.norm(poles,axis=1);ref=[unit(poles[int(L.argmax())])];st=int(L.argmax());idx=[(st+i)%n for i in range(n+1)]
    for a,b in zip(idx,idx[1:]):r_=swing(axes[a],axes[b])@ref[-1];ref.append(unit(r_-axes[b]*(r_@axes[b])))
    close=np.arctan2(cross(ref[0],ref[-1])@axes[st],ref[0]@ref[-1]);an=[];w=[]
    for i,(j,r0) in enumerate(zip(idx[:-1],ref)):
        r0=rot(axes[j],-close*i/n)@r0;ref[i]=r0;p=poles[j];an.append(np.arctan2(cross(axes[j],r0)@p,r0@p));w.append(min(1,L[j]/.05)**2+1e-3)
    an=np.unwrap(an);turn=np.round((an[-1]-an[0])/(2*pi))*2*pi;an=an-turn*np.arange(n)/n;w=np.array(w);k=np.arange(-9,10);g=np.exp(-k*k/(2*sig*sig))
    if n>19:
        num=sum(np.roll(an*w,j)*q for j,q in zip(k,g));den=sum(np.roll(w,j)*q for j,q in zip(k,g));an=num/den
    out=[None]*n
    for i,j in enumerate(idx[:-1]):out[j]=rot(axes[j],an[i])@ref[i]
    return out
class Loop:
    GROUPS={'body':('Pelvis','Spine','Spine1','Spine2','L Thigh','R Thigh','L Clavicle','R Clavicle','L UpperArm','R UpperArm','L Forearm','R Forearm'),'head':('Head','Neck'),
            'Lfoot':('L Foot','L Toe0','L Calf'),'Rfoot':('R Foot','R Toe0','R Calf')}
    def __init__(s,h,move,n,grip=None):
        s.h,s.n=h,n;s.frames=[build(move,i/n) for i in range(n)];s.fix=[{} for _ in range(n)];s.grip=grip
        # a hand that holds something in a good part of the loop keeps that grip throughout
        for side in (1,-1):
            g=[m.grips[side] for m,_,_ in s.frames if side in m.grips]
            if len(g)>=n*.25:
                for m,_,_ in s.frames:m.grips[side]=max(sorted(set(g)),key=g.count)
        dom=[h.names[i].replace('Bip01 ','') for i in h.order[:,0]];sel={g:np.isin(dom,b) for g,b in s.GROUPS.items()};logs=[]
        # a movement that returns the way it came is solved over half of its frames
        s.mirror=n==1 or all(same(s.frames[j],s.frames[n-j]) for j in range(1,n//2+1));todo=range(n//2+1) if s.mirror and n>1 else range(n);back=[min(i,n-i) if s.mirror else i for i in range(n)]
        for i in todo:h.tw={};h.pose(s.frames[i][0],grip,{});logs.append(h.log)
        logs=[logs[i] for i in back]
        for q in 'LR':
            for k in ('knee','elbow'):
                P=steady([l[q+k][0] for l in logs],[l[q+k][1] for l in logs])
                for f,p in zip(s.fix,P):f[q+k]=p
        up={g:np.zeros(n) for g in sel};s.far=max([v for l in logs for k,v in l.items() if k.endswith('far')],default=0)
        for turn in range(3):
            low={g:np.zeros(n) for g in sel}
            for i in todo:
                v=h.skin(s.frames[i][0],grip,s.fix[i])[:,1];logs[i]=h.log
                for g,k in sel.items():low[g][i]=max(0,-.002-v[k].min())
            logs=[logs[i] for i in back];low={g:x[back] for g,x in low.items()}
            if turn==0 and max(l.max() for l in low.values())<.003:break
            for g in sel:
                # the head only needs what is left after the body has moved
                if g=='head' and turn==0:continue
                up[g]+=low[g]
                for f,x in zip(s.fix,soften(up[g],1.6,2) if up[g].max()>.003 else up[g]*0):f[g]=x
        for q in 'LR':
            for k in ('wrist','shoulder'):
                a=np.unwrap([l[q+k] for l in logs]);w=np.round((a[-1]-a[0])/(2*pi))*2*pi;a=a-w*np.arange(n)/n;a-=np.round(np.median(a)/(2*pi))*2*pi
                for f,x in zip(s.fix,soften(a,1.2)):f[q+k]=x
        s.lift={g:float(max(f.get(g,0) for f in s.fix)) for g in sel}
        V=[h.skin(s.frames[i][0],grip,s.fix[i]) for i in todo];s.V=[V[i] for i in back]
def same(a,b,e=2e-4):
    (m,p,x),(n,q,y)=a,b;near=lambda u,v:np.abs(np.asarray(u,float)-np.asarray(v,float)).max()<e
    return x==y and m.grips==n.grips and len(p)==len(q) and abs(m.turn-n.turn)<e and all(near(getattr(m,k),getattr(n,k)) for k in('hip','u','z','neck','gaze')) and all(near(u,v) for d,c_ in((m.legs,n.legs),(m.arms,n.arms)) for s in(1,-1) for u,v in zip(d[s],c_[s])) and all(near(m.S(s),n.S(s)) for s in(1,-1)) and all(near(u[0],v[0]) for u,v in zip(p,q))
def build(move,t):
    m=move(t%1);parts=list(geometry.lib.parts);mat=geometry.lib.mat;m.grips={}
    # a hand closes on whatever thin handle runs through the palm target
    for side in (1,-1):
        p=np.array(m.arms[side][1],float);best=.07
        for d,n,col,k in parts:
            a,b=d[:3],d[3:6];r=d[9:].reshape(n,4)[:,1].max();v=b-a;L=v@v
            if r>.03 or L<.004:continue
            e=np.linalg.norm(a+v*np.clip((p-a)@v/L,0,1)-p)
            if e<best:best=e;g=abs(unit(v));m.grips[side]='bar' if g@abs(m.z)>.7 else 'bell' if g@abs(unit(m.f))+g@abs(m.u)>.7 else 'bar'
    return m,parts,mat

# ---------------------------------------------------------------- scene and camera
THEMES={'dark':dict(bg=(18,19,22),pool=17,shade=.95,mat=(43,47,53)),'light':dict(bg=(255,255,255),pool=0,shade=.55,mat=(196,201,206)),'studio':dict(bg=(249,248,245),pool=0,shade=.6,mat=(90,99,101))}
EYE=3.4  # camera distance, in frame heights
class Shot:
    """A loop with one fixed camera fitted to the body and the equipment at every frame."""
    def __init__(s,human,move,n,grip=None,fill=.88):
        s.h=human;s.loop=Loop(human,move,n,grip);s.n=n;r,u,f=s.basis();pts=[]
        for v,(m,parts,mat) in zip(s.loop.V,s.loop.frames):
            pts+=[v]+[loft_mesh(d,k0,k).reshape(-1,3) for d,k0,col,k in parts]
            if mat[1]:pts.append(np.array([[mat[0]+i*mat[1]/2,0,j*.38] for i in(-1,1) for j in(-1,1)]))
        # fit in perspective: near hands and feet look larger than their size in metres
        p=np.concatenate(pts);q=np.c_[p@r,p@u,p@f];lo,hi=q[:,:2].min(0),q[:,:2].max(0);s.c=(lo+hi)/2;s.size=max(hi-lo)/fill
        for _ in range(6):
            a=(q[:,:2]-s.c)/(1+q[:,2:]/(s.size*EYE))/s.size;lo,hi=a.min(0),a.max(0);s.c=s.c+(lo+hi)/2*s.size;s.size*=max(hi-lo)/fill
        a=(q[:,:2]-s.c)/(1+q[:,2:]/(s.size*EYE))/s.size;s.box=np.r_[a.min(0),a.max(0)]
        s.mirror=s.loop.mirror
    def basis(s):
        yaw,tilt=geometry._camera;f=-V3(sin(yaw)*cos(tilt),sin(tilt),cos(yaw)*cos(tilt));r=unit(np.cross(f,Y));return r,np.cross(r,f),f
    def render(s,i,px=720,spp=12,threads=4,themes=('dark',),expo=1.0,key=1.,rim=1.):
        m,parts,mat=s.loop.frames[i%s.n];p,n,tg,uv,mt=s.h.mesh(s.loop.V[i%s.n]);rt.clear();rt.lights(key,rim)
        a=[F(q) for q in(p,n,tg,uv)];mi=np.ascontiguousarray(mt,np.int32);rt.body(len(p),*[q[1] for q in a],mi.ctypes.data_as(ip))
        for i_,(d,k0,col,k) in enumerate(parts):
            g,gp=F(loft_mesh(d,k0,k,i_));cc,cp=F(rgb(LOOK.get(col,col)));rt.solid(len(g),gp,cp,1. if col in METAL else 0.,.34 if col in METAL else .6,.80)
        r,u,f=s.basis();target=r*s.c[0]+u*s.c[1];eye=target-f*s.size*EYE;e,ep=F(eye);tt,tp=F(target);rt.render(px,px,spp,threads,ep,tp,s.size,mat[0],mat[1]);out={}
        for th in themes:
            q=THEMES[th];im=np.empty((px,px,3),np.uint8);b,bp=F(q['bg']);mm,mp=F(q['mat']);rt.compose(bp,q['pool'],q['shade'],mp,expo,im.ctypes.data);out[th]=im[:,::-1].copy()
        return out
