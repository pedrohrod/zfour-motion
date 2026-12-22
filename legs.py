"""Squat, lunge, single-leg and band movements (wger_* ids added with the legs batch)."""
from geometry import *
from athlete import Athlete,sides
from equipment import *
from movements import tilt,flat,wave,ease,mix
from extra import bar,rope,BAND

# id: (mode, seconds, poster phase)
SPECS={1801:('rep',4,.5),257:('rep',4,.5),203:('rep',3,.5),1640:('rep',3,.5),
 1653:('alternating',6,.25),1733:('hold',3,0),2620:('rep',3,.5),206:('alternating',6,.25),
 1651:('alternating',6,.25),1830:('alternating',6,.25),1604:('rep',4,.5),1734:('alternating',6,.25),
 456:('rep',4,.5),1736:('rep',4,.5),1641:('rep',4,.5),2619:('rep',4,.45),
 2618:('alternating',4,.12),2494:('rep',3,.5)}

def sag(a,b,c,w=.14,x0=0.):
    """Symmetric stance. a: shin lean, b: thigh angle from vertical, c: torso lean (all rad)."""
    k=V(x0+.43*sin(a),.072+.43*cos(a))
    h=k+V(-.44*sin(b),.44*cos(b))
    m=Athlete(h,tilt(c))
    for s in sides:m.leg(s,flat(x0,s,w=w),k+Z*w*s,X)
    return m
def back_bar(m,wide=.404):
    p=m.neck-.1*m.f-.045*m.u
    bar(p,.134)
    for s in sides:m.arm(s,p+Z*wide*s,bend=-m.u-m.f*.25)
    return p
def rack_bar(m):
    p=m.neck+m.f*.125-m.u*.012
    bar(p,.134)
    for s in sides:m.arm(s,p+Z*.2*s+m.u*.01,bend=m.f*.9-m.u)
    return p
def goblet_db(m):
    p=m.neck+m.f*.17-m.u*.13
    bell(p,m.u)
    for s in sides:m.arm(s,p+m.u*.1+m.z*s*.045,bend=-m.u+m.f*.25)
def sit_depth(q,lo,hi):return lo+(hi-lo)*q

def squat_family(n,t):
    q=wave(t)
    if n==1801:
        view(-.01,.96,2.3)
        m=sag(.035+.485*q,.068+1.532*q,.03+.69*q,.15)
        back_bar(m)
    elif n==257:
        view(.03,.96,2.3)
        m=sag(.035+.52*q,.068+1.532*q,.03+.38*q,.15)
        rack_bar(m)
    elif n==203:
        view(.03,.96,2.3)
        m=sag(.035+.5*q,.068+1.552*q,.03+.32*q,.17)
        goblet_db(m)
    elif n==1640:
        view(.03,.96,2.3)
        m=sag(.035+.5*q,.068+1.552*q,.03+.4*q,.16)
        for s in sides:
            p=m.S(s)+m.f*.06+m.u*.07
            bell(p,m.f)
            m.arm(s,p-m.u*.01,bend=m.f-m.u*.3)
    elif n==1733:
        view(.0,.9,2.3)
        m=sag(.5,1.57,.2,.15)
        for s in sides:m.arm(s,m.S(s)+X*.64,bend=-Y)
    else: # 2620
        view(.0,.9,2.3)
        m=sag(.2-.0*q+(.0),1.0,.0)  # placeholder replaced below
        m=sag(.035+.165*q,.068+1.47*q,.03+.75*q,.15)
        m.gaze=tilt(.25*q)
        for s in sides:m.arm(s,m.S(s)+X*(.5+.14*q)*1+Y*(-.2*(1-q)),bend=-Y)
    return m

def lateral_squat(t):
    view(0,.78,2.75,1.3,.2)
    zh=.24*sin(2*pi*t)
    W=.6
    dxf=lambda s:abs(s*W-(zh+s*.101))
    y=.072+sqrt(max(0,.87**2-max(dxf(1),dxf(-1))**2))
    m=Athlete(V(0,y,zh))
    for s in sides:
        a=V(0,.072,s*W)
        m.leg(s,a,ik(m.H(s),a,X*.9+Z*s*.5),X)
    goblet_db(m)
    return m

def lunge_stage(t,gear,reverse=False,mod=None):
    """Fixed-stage lunge: feet slide, hip drops (as sandbag_lunge). Returns Athlete."""
    k=t*2
    side=1 if k%2<1 else -1
    k=k%1
    reach=ease(min(k,1-k)/.26)
    q=ease((min(k,1-k)-.17)/.33)
    L=.407*reach
    h=.938-.105*reach-.298*q
    shift=-L if reverse else 0
    view(-.12 if reverse else .06,.98,2.45 if reverse else 2.3)
    m=Athlete(V(shift-.016,h),tilt(.04+.05*q))
    m.gaze=Y
    for s in sides:
        stepper=(s==side)
        if reverse:
            # stepper is the rear foot; the other foot stays planted at the origin
            x=-L if stepper else L
            lift=.095*sin(pi*reach) if stepper else 0
        else:
            x=L if stepper else -L
            lift=.095*sin(pi*reach) if stepper else 0
        foot=flat(shift+x,s)+Y*lift
        rear=(x<0)
        angle=(.22*reach+1.04*q) if rear else 0
        foot+=V(.18*(1-cos(angle))+.067*sin(angle),.18*sin(angle)-.067*(1-cos(angle)))
        m.leg(s,foot,d=V(cos(angle),-sin(angle)))
    gear(m)
    return m
def arms_db(m):
    for s in sides:
        p=m.S(s)+V(.03,-.636,.045*s)
        m.arm(s,p,bend=-X)
        bell(p)
def arms_bar(m):back_bar(m)
def arms_kettle(m):
    p=m.neck+V(.17,-.09)
    kettle(p)
    for s in sides:m.arm(s,p+Z*s*.045,bend=-Y)

def sliding_lunge(t):
    view(0,.78,2.75,1.3,.2)
    q=wave(t)
    y=.936-.386*q
    hx=-.14*q
    m=Athlete(V(hx,y),tilt(.04+.62*q))
    m.gaze=tilt(.2*q)
    a=V(0,.072,-.101)
    m.leg(-1,a,ik(m.H(-1),a,X),X)
    H=m.H(1)
    dz=sqrt(max(0,.865**2-(H[1]-.072)**2-(H[0])**2))
    b=V(0,.072,H[2]+dz)
    m.leg(1,b,H+(b-H)*.5,X)
    back_bar(m)
    return m

def pistol(t):
    view(.2,.7,2.5)
    q=wave(t)
    a=.04+.72*q;b=.07+1.6*q;c=.03+.62*q
    k=V(.43*sin(a),.072+.43*cos(a))
    h=k+V(-.44*sin(b),.44*cos(b))
    m=Athlete(h,tilt(c))
    m.leg(-1,flat(0,-1,w=.101),k-Z*.101,X)
    d=unit(V(1,.1+.08*q))
    m.leg(1,m.H(1)+d*.87,m.H(1)+d*.435,V(-d[1],d[0]))
    for s in sides:m.arm(s,m.S(s)+X*.64,bend=-Y)
    return m

def single_dl(t,kettle_=False):
    view(.12,.8,2.45,.5)
    q=wave(t)
    a=.06+.14*q;b=.06+.12*q
    k=V(.43*sin(a),.072+.43*cos(a))
    h=k+V(-.44*sin(b),.44*cos(b))
    c=.03+1.32*q
    m=Athlete(h,tilt(c))
    m.leg(-1,flat(0,-1,w=.101),k-Z*.101,X)
    u=m.u
    m.leg(1,m.H(1)-u*.87,m.H(1)-u*.435,V(-u[1],u[0])*(-1))
    m.gaze=tilt(.3+.6*q)
    # opposite arm hangs straight down in front of the standing shin
    S=m.S(1)
    p=V(S[0]+.02+.19*(1-q),S[1]-.62+.05*(1-q),.09)
    if kettle_:p=p+Y*.0
    m.arm(1,p,bend=-X)
    m.arm(-1,m.S(-1)+V(.03,-.63,-.03),bend=-X)
    (kettle if kettle_ else bell)(p)
    return m

def soft_landing(t):
    view(.0,.78,2.4)
    q=ease((t-.22)/.1)*(1-ease((t-.82)/.18))
    lift=.13*sin(pi*min(1,max(0,(t-.09)/.13)))
    a=.035+.42*q;b=.068+.75*q;c=.03+.42*q
    k=V(.43*sin(a),.072+.43*cos(a)+lift)
    h=k+V(-.44*sin(b),.44*cos(b))
    m=Athlete(h,tilt(c))
    m.leg(-1,V(0,.072+lift,-.101),k-Z*.101,X)
    ank=m.H(1)+V(-.12-.1*q,-.4-.1*(1-q))
    m.leg(1,ank,ik(m.H(1),ank,X),X*.6-Y*.4)
    for s in sides:m.arm(s,m.S(s)+V(.22+.1*q,.0-.1*q,s*.5),bend=-Y)
    return m

def band_walk(t):
    view(0,.8,2.6,1.3,.2)
    w0=.17;d=.24
    def seg(a,b,lo,hi):return ease((t-lo)/(hi-lo))
    r=w0+d*ease(t/.25)-d*ease((t-.5)/.0001)*0  # right foot out in [0,.25]
    zr=w0+d*ease(t/.25)-d*ease((t-.75)/.25)
    zl=-w0+d*ease((t-.25)/.25)-d*ease((t-.5)/.25)
    lr=.08*sin(pi*min(1,t/.25))+.08*sin(pi*min(1,max(0,(t-.75)/.25)))
    ll=.08*sin(pi*min(1,max(0,(t-.25)/.25)))+.08*sin(pi*min(1,max(0,(t-.5)/.25)))
    cz=(zr+zl)/2
    m=Athlete(V(0,.79,cz))
    for s,z,l in ((1,zr,lr),(-1,zl,ll)):
        a=V(0,.072+l,z)
        m.leg(s,a,ik(m.H(s),a,X+Z*s*.35),X)
    rope(m.legs[1][1]+Y*.14,m.legs[-1][1]+Y*.14)
    for s in sides:m.arm(s,m.S(s)+V(.3,-.35,s*.12),bend=-Y)
    return m

def tke(t):
    view(.3,.85,2.5,.2,.18)
    q=wave(t)
    box(V(.9,.82),.075,1.64,.102,STEEL)
    y=.88+.055*q
    m=Athlete(V(0,y))
    for s in sides:
        a=flat(0,s,w=.101)
        m.leg(s,a,ik(m.H(s),a,X),X)
    kb=m.legs[1][0]-m.f*.06
    rope(V(.86,.52,.05),kb+Z*(.05-kb[2]))
    for s in sides:m.arm(s,m.S(s)+V(.05,-.62,s*.03),bend=-X)
    return m

def create(n,t):
    if n in (1801,257,203,1640,1733,2620):return squat_family(n,t)
    if n==1653:return lateral_squat(t)
    if n==206:return lunge_stage(t,arms_db)
    if n==1651:return lunge_stage(t,arms_db,True)
    if n==1830:return lunge_stage(t,arms_bar,True)
    if n==1734:return lunge_stage(t,arms_kettle)
    if n==1604:return sliding_lunge(t)
    if n==456:return pistol(t)
    if n==1736:return single_dl(t)
    if n==1641:return single_dl(t,True)
    if n==2619:return soft_landing(t)
    if n==2618:return band_walk(t)
    if n==2494:return tke(t)
    raise ValueError(n)

def deadlift(q):
    """Conventional deadlift as a hip hinge. q=0 standing, q=1 bar on the floor."""
    view(.016,.948,2.36,.394)
    m=sag(.035+.085*q,.068+1.24*q,.025+1.17*q,.14)
    m.gaze=tilt(.3*q)
    p=V(.115+.075*sin(pi*q),max(.202,m.neck[1]-.6))
    for s in sides:m.arm(s,p+Z*s*.268,bend=-X)
    bar(p,.202)
    return m

def kb_swing(q):
    """Kettlebell swing. q=0 hinge with the bell between the thighs, q=1 upright, bell at chest height."""
    view(.085,.933,2.235,.638)
    r=1-q
    m=sag(.035+.085*r,.068+1.24*r,.025+1.17*r,.14)
    m.gaze=tilt(.3*r)
    p=m.neck+.607*tilt(3.99-2.26*q)
    for s in sides:m.arm(s,p+Z*.061*s,bend=-Y)
    d=unit(p-m.neck)
    oval(p+d*.184,.105,RUBBER)
    rod(p-Z*.073,p+Z*.073,.018,STEEL)
    for s in sides:rod(p+Z*.068*s,p+Z*.068*s+d*.13,.015,STEEL)
    return m
