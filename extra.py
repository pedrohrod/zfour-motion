"""Additional movement families. Coordinates in metres, +Y up."""
from geometry import *
from athlete import Athlete,sides
from equipment import *
from movements import tilt,flat,standing,wave,ease,mix,rest,press_floor,alternating,bridge,split,burpee
BAND=0xc84b27
def rope(a,b):rod(a,b,.011,BAND)
def bar(p,r=.182):
    rod(p-Z*.858,p+Z*.858,.018,STEEL)
    for s in sides:
        a=p+Z*.635*s
        rod(a,a+Z*s*.069,r,RUBBER,k=28)
        rod(a,a+Z*s*.078,r*.54,0x596771)
        rod(a,a+Z*s*.123,.035,STEEL)
def seat(x,h,w=.47):
    box(V(x,h-.045),w,.09,.342,RUBBER)
    for j in sides:
        a=V(x+w*.35*j,.01)
        rod(a,a+Y*(h-.08),.035,STEEL)
        box(a,.07,.035,.46,STEEL)
def sit():
    seat(-.116,.462)
    m=Athlete(V(0,.58))
    for s in sides:m.leg(s,flat(.439,s),flat(.435,s,.513),X)
    return m
def chest(m):
    for s in sides:m.arm(s,m.neck+m.f*.185-m.u*.085+m.z*s*.046,bend=-m.u+m.z*s*.45)
def twist(m,r):
    old=m.S
    m.S=lambda s:old(s)+s*.19*(sin(r)*m.f+(cos(r)-1)*m.z)
    m.turn=r
def bend(m,r):
    m.u=unit(m.u*cos(r)+Z*sin(r))
    m.z=np.cross(m.f,m.u)
    m.neck=m.hip+.538*m.u
    m.gaze=m.u
def pullup_hip(q,wide=False):
    # shin and femur angles, with a fixed footprint
    a=.05+.352*q
    b=.09+1.16*q
    w=.28 if wide else .137
    l=sqrt(.431**2-((w-.101)*.5)**2)
    k=V(l*sin(a),.072+l*cos(a))
    m=Athlete(k+V(-l*sin(b),l*cos(b)),tilt(.04+(.78 if wide else 1.01)*q))
    for s in sides:m.leg(s,flat(0,s,w=w),k+Z*s*(w+.101)*.5,X)
    return m
def hinge(q,n):
    if n==184:
        from legs import deadlift
        return deadlift(q)
    wide=n in (1088,1612)
    view(.016,.948,2.36,.91 if wide else .394)
    m=pullup_hip(q,wide)
    if n==1392:
        m=Athlete(V(-.016-.203*q,.936-.068*q),tilt(.05+1.065*q))
        p=m.neck-.085*m.f+.048*m.u
        bar(p,.134)
        for s in sides:
            m.leg(s,flat(0,s),d=X)
            m.arm(s,p+Z*.404*s,bend=-m.u-m.f*.25)
        return m
    p=V(.14+.061*q,m.neck[1]-(.611 if wide else .638))
    for s in sides:
        g=p+Z*s*(.268 if not wide else .106 if n==1088 else .047)
        m.arm(s,g,bend=-X)
        if n==1088:bell(g)
    if n==184:bar(p,.202)
    if n==1612:kettle(p)
    return m
def thrust(q,n):
    view(-.04,.57,2.32,.38,.24)
    seat(-.573,.419,.39)
    u=tilt(-1.57+.63*(1-q))
    m=Athlete(V(-.516,.54)-u*.538,u,Y)
    m.gaze=tilt(-1.16+.23*(1-q))
    p=m.hip+m.f*.149
    if n==294:bar(p,.164)
    else:bell(p,Z)
    for s in sides:
        a=flat(.459,s)
        m.leg(s,a,ik(m.H(s),a,Y),X)
        m.arm(s,p+Z*s*(.258 if n==294 else .072),bend=Z*s+Y*.2)
    return m
def kick(q,n):
    if n==1616:
        view(-.2,.58,2.28,.45,.25)
        m=alternating(0,True)
        k=m.H(1)+V(-.44*sin(q*1.56),-.44*cos(q*1.56))
        a=k+V(-.43*cos(q*1.56),.43*sin(q*1.56))
        m.leg(1,a,k,unit(a-k))
        bell(k+unit(a-k+m.H(1)-k)*.128,Z)
        return m
    view(.06,.976,2.28,.454)
    m=Athlete(V(-.08*q,.932-q*(.109 if n==1141 else .021)),tilt(.035+q*(1.43 if n==1141 else .336 if n==1613 else -.134)))
    m.leg(-1,flat(0,-1),d=X)
    a={1613:-.784,1141:-1.51,1387:1.69}[n]*q
    d=V(sin(a),-cos(a))
    m.leg(1,m.H(1)+.856*d,m.H(1)+.434*d,V(cos(a),sin(a)))
    if n==1613:rope(m.legs[1][1]+Y*.066,m.legs[-1][1]+Y*.066)
    for s in sides:
        if n==1141:m.arm(s,m.S(s)+V(.08,-.636*cos(q*1.51),s*.636*sin(q*1.51)),bend=-X)
        elif n==1387:m.arm(s,m.S(s)+V(.595,-.197,s*.05),bend=-Y)
        else:m.arm(s,m.hip+Z*.172*s,bend=-X)
    return m
def heel(q,n,t):
    view(.17,.742,1.898,.54,.24)
    m=sit()
    if n==1620:
        for s in sides:
            a=flat(.44,s)+V(.071*q,.089*q)
            k=flat(.425,s,.513+.087*q)
            m.leg(s,a,k,tilt(pi/2+.62*q))
            bell(k+Y*.109,Z)
            m.arm(s,k+Y*.122,bend=-X)
        m.u=tilt(.285)
        m.neck=m.hip+m.u*.538
        for s in sides:m.arm(s,m.legs[s][0]+Y*.122,bend=-X)
    else:
        rest(m)
        a=V(.653,.249,.196)
        m.leg(1,a,ik(m.H(1),a,Y),unit(V(.64,.61+.43*cos(2*pi*t),.55*sin(2*pi*t))))
    return m
def skater(t):
    view(0,.986,2.72,1.377,.18)
    r=cos(2*pi*t)
    m=Athlete(V(0,.719+.321*(1-r*r),.543*r),tilt(.48*abs(r)))
    for s in sides:
        lift=max(0,-s*r)
        a=V(-.409*lift,.072+.166*(1-r*r)+.268*lift,s*.626-.695*s*lift)
        a[2]=m.hip[2]+s*(.12-.445*lift)
        m.leg(s,a,d=X)
        m.arm(s,m.S(s)+V(.115-.394*r*s,-.36,.084*s),bend=-X-Y)
    return m
def lunge(q,n):
    wall=n==1239
    view(.061,.893,2.16,.46)
    low=n in (1874,1868)
    m=Athlete(V(.127*q,.516 if not wall else .762),tilt((1.269 if low else .09)+.119*q))
    a=flat(.57,1)
    m.leg(1,a,ik(m.H(1),a,X),X)
    if wall:
        view(.13,.933,2.275,-.318,.21)
        box(V(.774,.866),.038,1.732,.924,STEEL)
        m.leg(-1,flat(-.26,-1),d=X)
        m.u=tilt(.434)
        m.neck=m.hip+m.u*.538
        for s in sides:m.arm(s,V(.728,1.358,s*.191),bend=-Y)
    else:
        k=V(-.034+.06*q,.063,-.124)
        if low:m.leg(-1,flat(-.636,-1,.183),d=-Y)
        else:m.leg(-1,k+V(-.427,.019),k,-X)
        chest(m)
        if n==1867:
            m.arm(-1,m.S(-1)+.64*tilt(-.19*q),bend=-X)
        if n==1865:
            box(V(-.653,.092),.101,.184,.18,STEEL)
            rope(a+Y*.064,V(-.65,.092))
        if low:
            for s in sides:
                if n==1868 and s==1:
                    m.arm(s,m.S(s)+.64*V(.05,-cos(pi*q),sin(pi*q)),bend=-X)
                    m.turn=1.19*q
                else:
                    m.arm(s,V(.618,.043,.281*s),bend=-X)
                    m.support[s]=True
    return m
def floor_sit(q,n):
    view(.316,.581,2.063,.44,.25)
    m=Athlete(V(0,.129),tilt(.26+.26*q if n in (1274,1275) else -.65+.251*q))
    ang=1.22*q if n==1105 else .12
    if n==1193:twist(m,.9*(2*q-1))
    for s in sides:
        if n in (1274,1275):
            a=flat(.864,s)
            d=tilt(.2-.39*q if n==1274 else .092+.937*q)
            m.leg(s,a,m.H(s)+V(.437,-.02),d)
            p=m.S(s)+V(.448,-.335,-s*.03)
            m.arm(s,p,bend=-Y)
            rope(p,a+d*.14)
        else:
            k=m.H(s)+.437*tilt((.51 if n==1193 else 1.29-ang))
            a=k+.423*tilt(2.367 if n==1193 else 1.72+.665*q)
            m.leg(s,a,k,tilt(.58))
            if n==1105:m.arm(s,V(-.497,.044,.254*s),bend=-X)
            else:
                # an arc over the thighs, towards the side the chest turns to
                p=V(.17,.63-.17*(2*q-1)**2,.27*(1-2*q))
                m.arm(s,p+Z*s*.043,bend=-Y+Z*s*.6)
    if n==1193:bell(p,Z)
    return m
def rolling(t,n):
    q=wave(t)
    view(0,.51,2.39,.405,.27)
    side=n==1857
    prone=n in (1856,1858)
    glute=n==1859
    x={1854:.272,1855:-.033,1856:-.456,1858:-.12,1857:-.166,1859:-.21}[n]
    rod(V(x,.09,-.302),V(x,.09,.302),.09,0x2f8285,k=32)
    rod(V(x,.09,.303),V(x,.09,.307),.064,RUBBER)
    if prone or side:
        m=Athlete(V(.012+.254*q,.359 if n==1856 else .292 if prone else .396),tilt(1.25 if side else 1.521),Z if side else -Y)
        for s in sides:
            d=tilt(-1.81 if n==1856 else -1.763)
            m.leg(s,m.H(s)+.858*d,m.H(s)+.435*d,-Y if prone else Z)
            if side and s==1:m.arm(s,m.hip+Y*.219,bend=Z)
            else:
                e=V(.597 if prone else .66,.05,.194*s if prone else 0)
                m.arm(s,e+X*.32,e)
    else:
        m=Athlete(V(-.461+.213*q,.312),tilt(-.411 if glute else -.737),Y+X)
        for s in sides:
            if glute and s>0:m.leg(s,flat(.28,s),d=X)
            else:m.leg(s,m.H(s)+V(.845,-.167),m.H(s)+V(.429,-.081),Y)
            m.arm(s,m.S(s)+V(-.223,.042-m.S(s)[1],.073*s),bend=-X)
    return m

def supine(q,n):
    view(.015,.529,2.28,.425,.299)
    lib.pad(0,1.923)
    a={167:.416,1479:.567,576:.513,1648:.465}.get(n,0)*q
    m=Athlete(V(0,.12),tilt(-pi/2+a),Y)
    if n==1479:twist(m,q*1.15)
    if n==576:
        bend(m,.422*q)
    for s in sides:
        k=m.H(s)+.44*tilt(.39)
        foot=flat(.462,s)
        if n in (377,1870):
            d=tilt(1.551-q*(1.411 if n==377 else 1.626)) if n==377 or s==1 else X
            m.leg(s,m.H(s)+.865*d,m.H(s)+.436*d,unit(Y+d*.4))
        elif n==1452 and s>0:
            k=m.H(s)+.44*tilt(.241-.74*q)
            m.leg(s,k+V(.351,-.215),k,Y)
        elif n==1869:
            if s==1:m.leg(s,V(.103,.524,-.107),V(.224,.369,.41),Y)
            else:
                k=m.H(s)+.438*tilt(.242-.727*q)
                m.leg(s,k+V(.351,-.23),k,Y)
        elif n==1863:
            k=m.H(s)+V(.189,.394*cos(q*1.17),.394*sin(q*1.17))
            m.leg(s,foot,k,X)
        else:m.leg(s,foot,k,X)
    chest(m)
    if n==1648:
        p=m.neck-m.u*.142+m.f*.144
        rod(p,p+m.f*.041,.148,RUBBER)
    if n in (1452,1869,1870,1479,377,1863):
        for s in sides:
            if n in (1452,1869):
                p=m.legs[1 if n==1452 else -1][0]+V(.013,-.047,.071*s)
                m.arm(s,p,bend=Y)
            elif n==1870:
                p=m.S(s)+V(.365,.384,-s*.075)
                m.arm(s,p,bend=Y)
                rope(p,m.legs[1][1]+X*.105)
            elif n==1479:
                m.arm(s,m.neck+m.u*.154+Z*.104*s,bend=Y+X*q*s)
            else:
                m.arm(s,m.S(s)+V(.625,-.072,.103*s),bend=-Y)
                m.palms=True
    return m
def upright(q,n,t):
    view(0,1.075 if n in (1861,1875) else .94,2.72 if n in (1861,1875) else 2.215,1.147 if n!=2687 else .46)
    m=standing()
    if n==1377:
        twist(m,(q-.5)*2.49)
        for s in sides:m.arm(s,m.S(s)+.643*s*(cos(m.turn)*Z+sin(m.turn)*X),bend=-Y)
    if n==1862:
        v=V(.173*sin(t*2*pi),-.066,.169*cos(t*2*pi))
        m=Athlete(V(0,.933)+v,unit(Y-v*1.15))
        for s in sides:
            m.leg(s,flat(0,s,w=.212),d=X)
            m.arm(s,m.hip+Z*.175*s,bend=-X)
    if n in (1650,1861,1875):
        bend(m,.58*q)
        rest(m)
        if n==1650:
            bell(m.arms[1][1])
            m.arm(-1,m.hip-Z*.193,bend=-X)
        else:
            m.arm(-1,m.S(-1)+.64*m.u,bend=-Z)
            if n==1875:m.leg(-1,V(.124,.072,.175),d=X)
    if n==2687:
        k=m.H(1)+V(-.116*q,-.423)
        a=k+.424*tilt(-pi+2.704*q)
        m.leg(1,a,k,unit(mix(X,unit(a-k),ease(q/.3))))
        m.arm(1,mix(m.S(1)-Y*.635,a,ease((q-.59)/.41)),bend=-X)
        m.arm(-1,m.S(-1)+X*.637,bend=-Y)
    return m
def back(q,n):
    view(0,.539,2.46,.343,.265)
    if n==1348:
        # the pelvis stays on the mat and the spine lifts the chest
        m=Athlete(V(0,.127),tilt(1.575-.404*q),-Y)
        m.pelvis=tilt(1.575)
        m.neck=m.hip+.2*m.pelvis+.338*m.u
        for s in sides:
            m.leg(s,m.H(s)-X*.856-Y*.047,m.H(s)-X*.439,-X)
            m.arm(s,m.neck+Z*.102*s+X*.137,bend=Z*s)
    else:
        view(.017,.849,2.344,.4)
        seat(-.138,.668,.33)
        rod(V(-.728,.13,-.249),V(-.728,.13,.249),.061,RUBBER)
        m=Athlete(V(0,.788),tilt(2.172-1.37*q),-Y)
        for s in sides:m.leg(s,flat(-.604,s,.168),m.H(s)+V(-.31,-.31),unit(X-Y))
        chest(m)
    return m
def wheel(q):
    view(.079,.552,2.568,.453,.252)
    k=V(-.498,.062)
    m=Athlete(k+.436*tilt(q*1.216),tilt(1.356+.296*q),-Y)
    p=V(.40+.77*q,.113)
    rod(p-Z*.043,p+Z*.043,.112,RUBBER)
    rod(p-Z*.246,p+Z*.246,.018,STEEL)
    for s in sides:
        m.leg(s,k-X*.428+Z*.127*s+Y*.034,k+Z*.127*s,-X)
        m.arm(s,p+Z*.157*s,bend=-X)
    return m
def row(q,n):
    view(.056,.927,2.184,.57)
    if n==1283:
        m=Athlete(V(-.19,.766),tilt(1.087))
        a=m.hip+.136*m.f
        rod(a,a+m.u*.539,.056,RUBBER,.153,m.f,4)
        rod(a+m.u*.303,V(.16,.012),.036,STEEL)
        seat(-.28,.611,.275)
    else:
        m=Athlete(V(-.241,.817),tilt(1.122))
        if n==1639:m.gaze=tilt(.6)
        if n!=1639:
            a=V(.492,.497,-.183)
            box(a,.502,.092,.296,RUBBER)
            box(a*.0+V(.492,.232,-.183),.314,.464,.153,STEEL)
    for s in sides:
        m.leg(s,flat(-.391 if n==1283 else -.084,s,w=.24),d=X)
        if s<0 and n in (81,2773):
            m.arm(s,V(.509,.573,-.183),bend=-X)
            m.support[s]=True
            continue
        end=V(.292,.023,s*.344) if n==1639 else V(-.074,.064,.321*s)
        p=mix(m.S(s)+V(.037,-.636,.067*s),m.hip+end,q)
        m.arm(s,p,bend=Z*s if n==1639 else -X+Y*.205)
        if n==2773:
            box(p-Y*.229,.293,.346,.171,0x485d53)
            rod(p-X*.077-Y*.08,p,.015,RUBBER)
            rod(p+X*.077-Y*.08,p,.015,RUBBER)
        else:bell(p)
    return m
def facepull(q):
    view(.224,.97,2.245,.67)
    m=standing()
    box(V(.922,.82),.075,1.64,.102,STEEL)
    for s in sides:
        p=m.S(s)+V(.63-.527*q,.076+.074*q,.075*q*s)
        m.arm(s,p,bend=Z*s-X*.48)
        rope(p,V(.9,1.542))
    return m
def press(q,n):
    overhead=n in (566,1893)
    if overhead:
        view(0,1.119 if n==1893 else .958,2.652 if n==1893 else 2.368,.763)
        m=sit() if n==566 else standing()
        p=m.neck+V(.205-.177*q,.045+.572*q)
    else:
        view(.017,.623 if n==73 else .432,2.326,.493,.316)
        h=.434 if n==73 else 0
        if h:seat(-.212,h,1.359)
        m=Athlete(V(0,h+.12),-X,Y)
        for s in sides:
            a=flat(.47,s,w=.221)
            m.leg(s,a,ik(m.H(s),a,Y),X)
        p=m.neck+(V(.215-.185*q,.2+.425*q) if n==73 else V(.136-.124*q,.211+.414*q if h else .286+.337*q))
    for s in sides:
        g=p+Z*s*(.302 if n!=1084 else .388-.167*q)
        m.arm(s,g,bend=Z*s*(.538 if overhead else .986)+(-Y if overhead else X*.652-Y*.213))
        if n==1084:bell(g)
    if n!=1084:bar(p)
    return m
def swing(q):
    from legs import kb_swing
    return kb_swing(q)
def _old_swing(q):
    view(.085,.933,2.235,.638)
    m=pullup_hip((1-q)*.89)
    p=m.neck+.607*tilt(3.99-2.5*q)
    for s in sides:m.arm(s,p+Z*.061*s,bend=-Y)
    d=unit(p-m.neck)
    oval(p+d*.184,.105,RUBBER)
    rod(p-Z*.073,p+Z*.073,.018,STEEL)
    for s in sides:rod(p+Z*.068*s,p+Z*.068*s+d*.13,.015,STEEL)
    return m
def devil(t):
    view(-.103,1.082,2.771,.575)
    t=min(t,1-t)*2
    if t<.414:
        m=burpee(t*.1875/.414)
        view(-.103,1.082,2.771,.575)
        for s in sides:
            p=m.arms[s][1]
            m.arm(s,V(p[0],.094,.31*s),bend=-X+Z*s*.74)
    else:
        q=ease((t-.414)/.586)
        m=Athlete(V(-.178+.173*q,.505+.429*q),tilt(1.116-1.096*q))
        for s in sides:
            m.leg(s,flat(-.043,s,w=.135),d=X)
            p=m.S(s)+tilt(3.14*(1-q))*.624+Z*s*.115
            m.arm(s,p,bend=-X+Z*s*.65)
    for s in sides:bell(m.arms[s][1])
    return m
def create(n,t):
    q=wave(t)
    if n in (184,1088,1612,1392):return hinge(q,n)
    if n in (294,1642):return thrust(q,n)
    if n in (1613,1616,1141,1387):return kick(q,n)
    if n in (1620,1864):return heel(q,n,t)
    if n==1325:return skater(t)
    if n in (1804,1865,1239,1867,1868,1874):return lunge(q,n)
    if n in (1274,1275,1105,1193):return floor_sit(q,n)
    if n in (1854,1856,1855,1857,1858,1859):return rolling(t,n)
    if n==957:return alternating(t,True)
    if n==1091:
        m=press_floor(0)
        s=1 if t<.5 else -1
        r=wave(t*2)
        p=m.arms[s][1]
        m.arm(s,mix(p,m.S(-s)-Y*.105+X*.035,r)+Z*s*.16*sin(pi*r),bend=-X*(1-r)-Y*r+Z*s*.65)
        m.support[s]=r<.01
        return m
    if n in (1650,1377,1861,1862,1875,2687):return upright(q,n,t)
    if n in (167,377,1479,576,1648,1863,1869,1870,1452):return supine(q,n)
    if n==1573:return wheel(q)
    if n in (1348,301):return back(q,n)
    if n in (81,1283,2773,1639):return row(q,n)
    if n in (566,1893,1084,73):return press(q,n)
    if n==1732:return facepull(q)
    if n==960:return swing(q)
    if n==1556:return devil(t)
    if n==1872:
        view(-.059,.504,2.318,.577,.318)
        m=Athlete(V(-.126,.171),tilt(.586+.772*q))
        m.leg(-1,V(-.98,.072,-.122),V(-.551,.076,-.118),-X)
        m.leg(1,V(.133,.069,-.132),V(.226,.081,.27),-Z*.83+X*.51)
        for s in sides:m.arm(s,V(.412+.263*q,.047,.332*s),bend=-X)
        return m
    from legs import SPECS,create as legs_create
    if n in SPECS:return legs_create(n,t)
    raise ValueError(n)
def register(moves,specs):
    for i,line in enumerate(open('requested.tsv')):
        num,en,gear=line.strip().split('\t')
        key='wger_'+num
        n=int(num)
        group=next(g for end,g in [(10,'hip'),(20,'calf'),(34,'core'),(43,'upper'),(45,'full'),(61,'mobility'),(79,'legs')] if i<end)
        alt=n in (957,1091,1325)
        specs[key]=(en,gear,group,'alternating' if alt else 'rep',6 if alt or n==1556 else 3,.25 if alt else .5)
        from legs import SPECS
        if n in SPECS:specs[key]=(en,gear,group)+SPECS[n]
        moves[key]=lambda t,n=n:create(n,t)
