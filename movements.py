from athlete import *
from equipment import *
def ease(x):return .5-.5*cos(pi*min(1,max(0,x)))
def wave(t):return .5-.5*cos(2*pi*t)
def mix(a,b,t):return a*(1-t)+b*t
def tilt(a):return V(sin(a),cos(a))
def flat(x,s,y=.072,w=.12):return V(x,y,s*w)
def standing(q=0,w=.12):
    a=.035+.455*q
    b=.068+1.49*q
    k=V(.43*sin(a),.072+.43*cos(a))
    h=k+V(-.44*sin(b),.44*cos(b))
    m=Athlete(h,tilt(.025+.63*q))
    m.gaze=tilt(.17*q)
    for s in sides:m.leg(s,flat(0,s,w=w),k+Z*w*s,X)
    return m
def rest(m):
    for s in sides:
        m.arm(s,m.S(s)+V(.055,-.638,.062*s),bend=-X)
def squat(t):
    view(-.01,.96,2.19)
    q=wave(t)
    m=standing(q,.15)
    for s in sides:m.arm(s,m.S(s)+V(.644*sin(.17+1.39*q),-.644*cos(.17+1.39*q),0),bend=-X-Y)
    return m
def split(t,step=False,bagged=False):
    view(.06,.98,2.23)
    k=t*2 if bagged else t
    side=1 if (not bagged or k%2<1) else -1
    k=k%1
    v=wave(k)
    q=ease((min(k,1-k)-.17)/.33) if step or bagged else v
    reach=ease(min(k,1-k)/.245) if step else 1
    mid=.402*reach if step else 0
    if bagged:mid=0
    length=.407*reach
    h=mix(.936,.832,reach)-.298*q
    if bagged:
        reach=ease(min(k,1-k)/.26)
        length=.407*reach
        h=.938-.105*reach-.298*q
    m=Athlete(V(mid-.016,h),tilt(.07+.09*q))
    m.gaze=Y
    for s in sides:
        lead=s==side
        lift=.095*sin(pi*reach) if (lead and step) or (bagged and lead==(k<.5)) else 0
        foot=flat(mid+(length if lead else -length),s)+Y*lift
        angle=(.22*reach+1.04*q) if not lead else 0
        foot+=V(.18*(1-cos(angle))+.067*sin(angle),.18*sin(angle)-.067*(1-cos(angle)))
        m.leg(s,foot,d=V(cos(angle),-sin(angle)))
        if bagged:
            m.arm(s,m.neck+V(.04,.145,.28*s),bend=X-Y*.6)
        else:m.arm(s,m.neck+V(.298,-.081,.048*s),bend=-Y+Z*s*.2)
    if bagged:bag(m.neck+V(-.073,.108))
    return m
def step_up(t):
    view(.21,1.11,2.56)
    bench(.492,.315)
    a=2*min(t,1-t)
    q=ease((a-.29)/.62)
    b=ease(a/.34)
    c=ease((a-.44)/.56)
    m=Athlete(V(.456*q-.01,.935+.315*q-.135*sin(pi*q)),tilt(.05+.32*sin(pi*q)))
    m.leg(1,flat(.464*b,1,.072+.315*b+.174*sin(pi*b)),d=X)
    m.leg(-1,flat(.356*c,-1,.072+.315*c+.193*sin(pi*c)),d=X)
    rest(m)
    return m
def calf(t):
    view(0,1,2.25)
    a=.66*wave(t)
    offset=V(.18*(1-cos(a))+.066*sin(a),.18*sin(a)-.066*(1-cos(a)))
    m=Athlete(V(0,.937)+offset)
    for s in sides:m.leg(s,flat(0,s)+offset,d=V(cos(a),-sin(a)))
    rest(m)
    return m

def bridge(t,single=False):
    view(-.044,.331 if not single else .476,2.12,.452,.297)
    lib.pad(-.046,1.816)
    a=.036+.389*wave(t)
    u=V(-cos(a),-sin(a))
    m=Athlete(V(-.487,.108)-.538*u,u,Y)
    m.gaze=-X
    m.palms=True
    for s in sides:
        if single and s==1:
            m.leg(s,m.H(s)-u*.868,m.H(s)-u*.437,X*.18+Y*.984)
        else:m.leg(s,flat(.426,s,.081),ik(m.H(s),flat(.426,s,.081),Y),X)
        m.arm(s,m.S(s)+V(.632,-.077,.086*s),bend=-Y)
    return m

def press_floor(t,h=0,static=False):
    view(-.075,.444+h*.53,2.29,.588,.313)
    if h:bench(.345,h)
    foot=V(-.78,.175)
    y=h+(.318 if static else .672-.511*wave(t))
    u=unit(V(sqrt(1.399**2-(y-foot[1])**2),y-foot[1]))
    m=Athlete(foot+.861*u,u,-Y)
    for s in sides:
        m.leg(s,foot+Z*.1*s,m.H(s)-u*.437,-Y)
        if static:
            e=m.S(s)-Y*.275
            m.arm(s,e+X*.325,e)
        else:
            m.support[s]=True
            x=sqrt(1.399**2-(h+.672-foot[1])**2)-.78
            m.arm(s,flat(x,s,h+.041,.267),bend=-X+Z*s*.65)
    return m

def side_plank(t):
    view(-.05,.57,2.22,.19)
    u=tilt(1.274)
    m=Athlete(V(-.742,.161)+u*.862,u,Z)
    for s in sides:
        m.leg(s,m.H(s)-.866*u-s*.042*m.z,m.H(s)-.437*u,Z)
        if s<0:
            e=m.S(s)-Y*.339
            m.arm(s,e+Z*.328,e)
        else:m.arm(s,m.H(s)+m.z*.069,bend=Z-X*.15)
    return m
def hollow(t):
    view(0,.38,2.65,.33,.32)
    lib.pad(0,2.22)
    m=Athlete(V(.113,.111),tilt(-1.21),Y)
    for s in sides:
        d=tilt(1.286)
        m.leg(s,m.H(s)+d*.867,m.H(s)+d*.44,unit(d+Y*.35))
        m.arm(s,m.S(s)+V(-.614,.196,0),bend=-Y)
    return m
def alternating(t,bird):
    view(-.09 if bird else 0,.54,2.82 if bird else 2.48,.39,.18)
    if not bird:lib.pad(0,2.04)
    m=Athlete(V(-.36,.497),tilt(1.282),-Y) if bird else Athlete(V(.13,.115),-X,Y)
    for s in sides:
        q=wave(2*t) if (t<.5)==(s>0) else 0
        r=wave(2*t) if (t<.5)==(s<0) else 0
        if bird:
            thigh=V(-sin(q*pi/2),-cos(q*pi/2))
            k=m.H(s)+thigh*.439
            m.leg(s,k+V(-.428,.02),k,unit(-X-Y*.17))
            # Supporting palm under the shoulder, wrist under elbow.
            reach=.635*V(sin(1.63*r+.07),-cos(1.63*r+.07)) + Y*.025*(1-r)
            m.arm(s,m.S(s)+reach,bend=-X-Y)
            if r<.015:m.support[s]=True
        else:
            k=m.H(s)+.44*tilt(q*1.336)
            m.leg(s,k+X*.43,k,unit(Y+X*q))
            m.arm(s,m.S(s)+.644*tilt(-1.32*r),bend=X-Y)
    return m
def weights(t,kind):
    view(0,1.13 if kind==2 else .958,2.66 if kind==2 else 2.19,.89 if kind==2 else .43)
    q=wave(t)
    b=[1,q,0][kind]
    m=Athlete(V(-.012-.225*b,.936-.094*b),tilt(.035+b*.999))
    if kind<2:m.gaze=tilt(.5*(.035+b*.999))
    for s in sides:
        m.leg(s,flat(0,s),d=X)
        if kind==2:
            p=m.S(s)+V(.07,.107+.529*q,s*(.185-.137*q))
            m.arm(s,p,bend=Z*s-Y*.44)
        else:
            p=m.S(s)+V(.051,-.642,s*.04)
            if kind==0:p=mix(p,m.hip+V(.066,.167,.315*s),q)
            m.arm(s,p,bend=-X+Y*.1)
        bell(p)
    return m
moves=dict(squat=squat,lunge=lambda t:split(t,True),split_squat=split,step_up=step_up,
 glute_bridge=bridge,single_leg_bridge=lambda t:bridge(t,True),calf_raise=calf,
 push_up=press_floor,incline_push_up=lambda t:press_floor(t,.41),plank=lambda t:press_floor(t,static=True),
 side_plank=side_plank,hollow_hold=hollow,bird_dog=lambda t:alternating(t,True),dead_bug=lambda t:alternating(t,False),
 bent_over_row=lambda t:weights(t,0),romanian_deadlift=lambda t:weights(t,1),shoulder_press=lambda t:weights(t,2))

def ski(t):
    view(.095,1.12,2.6,.44)
    skier()
    q=wave(t)
    m=Athlete(V(-.24-.206*q,.936-.115*q),tilt(.066+1.036*q))
    for s in sides:
        m.leg(s,flat(-.24,s),d=X)
        p=m.S(s)+(.616-.132*sin(pi*q)**2)*tilt(.5+3.044*q)+Z*s*.056
        m.arm(s,p,bend=tilt(2.07+3.044*q))
        rod(p,V(.45,2.16,.29*s),.006,0xa9afb5)
        rod(p-Z*.061,p+Z*.061,.015,0x777c89)
    return m

def gait(t,kind):
    running=kind=='run'
    pushing=kind=='push'
    if pushing:view(.526,.79,2.84,.31)
    else:view(0,.982,2.23,.38)
    h=(.753 if pushing else (.869 if running else .894))+(.059 if running else .034)*wave(2*t)
    m=Athlete(V(0,h),tilt(.892 if pushing else (.139 if running else .036)))
    if pushing:sled(1.397)
    for s in sides:
        k=(t+(.5 if s<0 else 0))%1
        if running:
            # Pose keys in sagittal space, periodic Catmull-Rom interpolation.
            poses=[(.269,.076,.035),(.037,.073,0),(-.303,.096,.22),(-.51,.284,.94),
                   (-.452,.523,1.29),(-.113,.568,1.08),(.21,.421,.53),(.365,.216,.15)]
            x,y,ang=curve(poses,k)
            m.leg(s,flat(x,s,y,.079),d=V(cos(ang),-sin(ang)))
            swing=-.79*cos(k*2*pi-.25)
            e=m.S(s)+.313*tilt(pi-swing)
            m.arm(s,e+.33*tilt(1.32-swing),e)
        else:
            stride=.259 if not pushing else .325
            x=stride*(1-4*k) if k<.5 else -stride*cos(2*pi*(k-.5))
            lift=max(0,-sin(k*2*pi))
            ang=.58*lift
            m.leg(s,flat(x-(.225 if pushing else 0),s,.072+.159*lift),d=V(cos(ang),-sin(ang)))
            if pushing:
                p=V(1.054,1.074,.255*s)
                m.arm(s,p,bend=-Y)
            else:
                p=m.S(s)+V(-.048*cos(2*pi*k),-.637,.104*s)
                m.arm(s,p,bend=-X)
                kettle(p)
    return m
def curve(keys,t):
    v=t*len(keys)
    i=int(v)
    u=v-i
    a,b,c,d=[np.array(keys[j%len(keys)]) for j in range(i-1,i+3)]
    return b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*b-3*c+d-a)))

def pull(t):
    view(.735,.927,2.93,.31)
    m=Athlete(V(0,.779),tilt(-.333))
    sled(1.61)
    anchor=V(1.18,.162)
    end=V(.087,1.16)
    rod(anchor,end,.016,0xc4a177)
    for j in range(10):
        phase=(j+2*t)%10/10
        rod(mix(anchor,end,phase),mix(anchor,end,min(1,phase+.009)),.0165,0x6b4a39)
    for s in sides:
        m.leg(s,flat(.225+.122*s,s,.072,.174),d=X)
        k=(t+(s+1)*.25)%1
        q=wave(k)
        p=mix(end,anchor,.214*(1-q))
        p+=Z*s*(.021+.173*max(0,-sin(2*pi*k)))+Y*.109*max(0,-sin(2*pi*k))
        m.arm(s,p,bend=-X-Y*.1+Z*s*.65)
    rod(end,V(-.103,.024,.291),.015,0xc4a177)
    rod(V(-.103,.024,.291),V(-.417,.019,.305),.015,0xc4a177)
    return m

def rowing(t):
    view(.005,.652,2.58,.4)
    # Drive legs first; recover arms first.
    a=ease(t/.294)-ease((t-.69)/.31)
    b=ease((t-.17)/.205)-ease((t-.591)/.2)
    c=ease((t-.301)/.145)-ease((t-.49)/.153)
    x=-.079-.491*a
    m=Athlete(V(x,.453),tilt(.385-.69*b))
    p=m.neck+V(.597-.382*c,-.228-.044*c)
    rower(x,p)
    for s in sides:
        m.leg(s,flat(.263,s,.234),ik(m.H(s),flat(.263,s,.234),Y),tilt(.425))
        m.arm(s,p+Z*s*.175,bend=-X-Y*.33+Z*s*.31)
    return m
def ball(t):
    view(.18,1.56,3.48,-.41)
    target()
    q=ease(t/.246)-ease((t-.246)/.195)
    m=standing(q,.147)
    r=ease((t-.35)/.144)-ease((t-.83)/.14)
    m.gaze=tilt(-.28*r)
    p=m.neck+V(.313+.037*r,.041+.591*r)
    if .494<=t<.83:
        u=(t-.494)/.336
        p+=V(.297*(1-abs(2*u-1)),.71*4*u*(1-u))
    oval(p,.15,0xb95a36)
    rod(p-Y*.012,p+Y*.012,.151,0x383d4a)
    for s in sides:
        m.arm(s,m.neck+V(.271+.038*r,-.004+.568*r,.115*s),bend=-Y-X*.36+Z*s*.3)
    return m

def burpee(t):
    view(0,.981,2.91,.317)
    # Torso, feet and palms on a fixed stage. Return via the next sprawl.
    poses=[
     (-.192,.135,1.542,-1.05,.175,.305,.037,1.57),
     (-.229,.348,1.306,-1.06,.175,.305,.037,1.57),
     (-.199,.599,1.084,-.67,.292,.305,.037,1.14),
     (-.178,.505,1.116,-.043,.073,.305,.037,.04),
     (-.237,.551,.716,.003,.073,-.264,.493,0),
     (.039,.856,.434,.019,.114,.814,1.275,.29),
     (.412,1.159,.142,.267,.321,1.039,2.046,.55),
     (.694,1.093,.187,.751,.328,1.229,2.028,.19),
     (.737,.675,.493,.881,.073,1.26,.963,0),
     (.679,.521,.725,.887,.073,1.239,.531,0),
     (.512,.61,.836,.69,.103,1.071,.422,.03),
     (.201,.543,1.02,.299,.121,.829,.164,.09),
     (-.18,.497,1.107,-.01,.073,.305,.037,.06),
     (-.19,.608,1.059,-.491,.272,.305,.037,1.03),
     (-.206,.511,1.093,-1.043,.175,.305,.037,1.57),
     (-.203,.323,1.334,-1.054,.175,.305,.037,1.57)]
    x,y,a,b,h,px,py,ang=curve(poses,t)
    m=Athlete(V(x,y),tilt(a))
    for s in sides:
        ankle=flat(b,s,max(.072,h),.139)
        if .5625<t<.75:
            phase=(t-.5625)/.1875
            stride=2*phase if s==1 else 2*phase-1
            # Two backward recovery steps after landing.
            ax=.887-.897*ease(stride)
            ankle=flat(ax,s,.073+.18*sin(pi*max(0,min(1,stride))),.139)
            ang=.16*sin(pi*phase)
        if np.linalg.norm(ankle-m.H(s))>.87:ankle=m.H(s)+.87*unit(ankle-m.H(s))
        m.leg(s,ankle,d=V(cos(ang),-sin(ang)))
        v=V(px-.128*max(0,1-(y-.135)/.34),max(.037,py),s*.253)-m.S(s)
        if py<.055:m.support[s]=True
        m.arm(s,m.S(s)+unit(v)*min(.644,np.linalg.norm(v)),bend=-X+Y*.225+Z*s*.71)
    return m

moves.update(ski_erg=ski,sled_push=lambda t:gait(t,'push'),sled_pull=pull,burpee_broad_jump=burpee,
 rowing=rowing,farmers_carry=lambda t:gait(t,'walk'),sandbag_lunge=lambda t:split(t,bagged=True),
 wall_ball=ball,run_km=lambda t:gait(t,'run'))
