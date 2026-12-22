"""Read the athlete (binary FBX) into plain arrays: metres, X forward, Y up, Z across the body."""
import struct,zlib,numpy as np
def load(path):
    with open(path,'rb') as file:d=file.read()
    assert d[:18]==b'Kaydara FBX Binary',d[:30]
    ver=struct.unpack_from('<I',d,23)[0];big=ver>=7500
    H='<QQQ' if big else '<III';hs=struct.calcsize(H)
    def prop(p):
        t=chr(d[p]);p+=1
        s={'Y':'<h','C':'<?','I':'<i','F':'<f','D':'<d','L':'<q'}
        if t in s:return struct.unpack_from(s[t],d,p)[0],p+struct.calcsize(s[t])
        if t in 'SR':
            n=struct.unpack_from('<I',d,p)[0];v=d[p+4:p+4+n];return (v.decode('utf8','replace') if t=='S' else v),p+4+n
        n,e,c=struct.unpack_from('<III',d,p);p+=12;b=d[p:p+(c if e else n*{'f':4,'d':8,'l':8,'i':4,'b':1}[t])]
        q=p+len(b)
        if e:b=zlib.decompress(b)
        return np.frombuffer(b,{'f':'<f4','d':'<f8','l':'<i8','i':'<i4','b':'u1'}[t]),q
    def node(p):
        end,n,_=struct.unpack_from(H,d,p);p+=hs;l=d[p];p+=1
        if end==0:return None,p
        name=d[p:p+l].decode();p+=l;props=[]
        for _ in range(n):v,p=prop(p);props.append(v)
        kids=[]
        while p<end:
            k,p=node(p)
            if k is None:break
            kids.append(k)
        return (name,props,kids),end
    p=27;out=[]
    while p<len(d):
        k,p=node(p)
        if k is None:break
        out.append(k)
    return ver,out
def get(n,name):
    for k in n[2]:
        if k[0]==name:return k
def all_(n,name):return [k for k in n[2] if k[0]==name]
def mat(a):return np.array(a,float).reshape(4,4).T
def read(path):
    v,t=load(path);top={n[0]:n for n in t};ob=top['Objects']
    geo=all_(ob,'Geometry')[0]
    nm={m[1][0]:m[1][1].split('\0')[0].replace('Bip01 ','') for m in all_(ob,'Model')}
    con=[c[1] for c in top['Connections'][2]]
    par={c[1]:c[2] for c in con if c[0]=='OO' and c[1] in nm and (c[2] in nm)}
    parent={nm[a]:nm[b] for a,b in par.items()}
    P=get(geo,'Vertices')[1][0].reshape(-1,3).astype(float)
    F=get(geo,'PolygonVertexIndex')[1][0].copy();assert (F[2::3]<0).all();F[2::3]=~F[2::3];F=F.reshape(-1,3)
    l=get(geo,'LayerElementUV');UV=get(l,'UV')[1][0].reshape(-1,2);UI=get(l,'UVIndex')[1][0].reshape(-1,3)
    M=get(get(geo,'LayerElementMaterial'),'Materials')[1][0]
    N=get(get(geo,'LayerElementNormal'),'Normals')[1][0].reshape(-1,3,3)
    cl={d[1][0]:d for d in all_(ob,'Deformer') if d[1][2]=='Cluster'}
    bone={c[2]:nm[c[1]] for c in con if c[0]=='OO' and c[2] in cl and c[1] in nm}
    names=[];bind=[];W={};world=None
    for cid,d in cl.items():
        b=bone[cid];L=mat(get(d,'TransformLink')[1][0]);T=mat(get(d,'Transform')[1][0]);names.append(b);bind.append(L)
        if world is None:world=L@T
        if get(d,'Indexes') is not None:W[b]=(get(d,'Indexes')[1][0],get(d,'Weights')[1][0])
    w=np.zeros((len(P),len(names)))
    for i,b in enumerate(names):
        if b in W:np.add.at(w[:,i],W[b][0],W[b][1])
    w/=np.maximum(w.sum(1,keepdims=True),1e-9)
    bind=np.array(bind)
    P=(np.c_[P,np.ones(len(P))]@world.T)[:,:3];Nw=N@world[:3,:3].T
    # avatar faces +Z with +X to its left -> repo axes: X=front(z), Y=up, Z= -x
    A=np.array([[0,0,1],[0,1,0],[-1,0,0]],float)
    mats=[m[1][1].split('\0')[0] for m in all_(ob,'Material')]
    return dict(P=P@A.T/100,F=F,UV=UV,UI=UI,M=M,N=Nw@A.T,names=names,w=w,J={n:(A@bind[i][:3,3])/100 for i,n in enumerate(names)},parent=parent,mats=mats)
