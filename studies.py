"""Local animated studies for the frozen MoveKit metadata. No remote assets."""
from extra import *
from movements import step_up,calf,gait,side_plank,rowing,hollow
from plan import families,reuse
import json,math
db=json.load(open('data/movekit.json'))
by_index={i:key for key,lst in families.items() for i in lst}
assert len(by_index)==sum(map(len,families.values()))
assert set(by_index).isdisjoint(reuse) and set(by_index)|set(reuse)==set(range(len(db)))
def gearname(i):
    slug=db[i]['slug']
    if 'smith-' in slug:return 'smith'
    if 'barbell' in slug or 'ez-bar' in slug or 'trap-bar' in slug or i in (95,120,320,333,334,335,355,466,477,484,572,573,574,577,694):return 'bar'
    if 'dumbbell' in slug:return 'db'
    if 'kettlebell' in slug:return 'kb'
    if 'band' in slug:return 'band'
    if 'suspension' in slug or i==661:return 'straps'
    if 'cable' in slug:return 'cable'
    if any(k in slug for k in ['machine','hammer-strength','lever-']):return 'machine'
    if 'backpack' in slug:return 'pack'
    if 'plate' in slug:return 'plate'
    return 'none'
def accessory(m,i,g,pts,high=None,axis=X):
    if not pts:return
    mid=sum(pts.values())/len(pts)
    if g in ('bar','smith'):
        bar(mid,.152)
        if g=='smith':
            for s in sides:rod(V(mid[0],0,.55*s),V(mid[0],max(2.04,mid[1]),.55*s),.022,STEEL)
    elif g in ('machine','cable','straps','band'):
        a=high if high is not None else V(.778,1.553)
        for s,p in pts.items():
            end=a+Z*s*(.28 if g=='machine' else .146)
            if g=='band':rope(p,end)
            else:
                rod(p,end,.012 if g!='machine' else .022,STEEL)
                rod(p-X*.061,p+X*.061,.016,RUBBER)
        if g!='band' and a[1]>.095:
            rod(a-Y*a[1],a,.034,STEEL)
            rod(a-Z*.312,a+Z*.312,.026,RUBBER)
    elif g=='pack':
        box(mid-.192*Y,.26,.31,.217,0x4d675e)
        rod(mid,mid-Y*.09,.017,RUBBER)
    elif g=='plate':rod(mid-X*.03,mid+X*.03,.16,RUBBER)
    else:
        for p in pts.values():
            if g=='db':bell(p,axis)
            if g=='kb':
                if p[1]-m.neck[1]>.08:
                    oval(p-Y*.104-X*.07,.086,RUBBER)
                    rod(p-X*.064,p+X*.064,.015,STEEL)
                else:kettle(p)
def rack(m,i,g):
    if i in (646,645,604,615,630,644,606,601,602,603,605):
        pts={s:m.S(s)+V(.61,-.198,s*.022) for s in sides}
        for s,p in pts.items():m.arm(s,p,bend=-Y)
        accessory(m,i,'straps',pts,V(.906,1.94))
    elif g in ('bar','smith') or i in (695,320,538):
        p=m.neck+m.u*.051+m.f*(.161 if i in (320,563,695,63) else -.092)
        for s in sides:m.arm(s,p+Z*.366*s,bend=-Y+.29*X)
        accessory(m,i,g if g!='none' else 'bar',{1:p})
    elif i==255:
        for s in sides:
            p=m.S(s)+Y*.638
            m.arm(s,p,bend=Z*s);bell(p)
    elif 'goblet' in db[i]['slug'] or i in (229,230,291,339,471,360):
        chest(m)
        p=m.neck+m.f*.227-Y*.075
        if g=='kb':kettle(p)
        elif g=='plate':accessory(m,i,g,{1:p})
        else:bell(p,Y)
    elif g in ('db','kb'):
        rest(m);accessory(m,i,g,{s:m.arms[s][1] for s in sides})
    elif g=='band':
        chest(m)
        for s in sides:rope(m.S(s),m.legs[s][1])
    else:chest(m)
def legs(i,t,q,g,f):
    view(0,.976,2.41,.54)
    if f=='squat':
        if i==465:q=ease(min(t,1-t)*3.4)
        if i in (680,323):q=.93
        m=standing(q,.212 if i in (291,482,323) else .144)
        if i in (53,105):seat(-.493,.411,.453)
        if i==680:box(V(-.509,.911),.046,1.82,.744,STEEL)
        if i==255:view(0,1.1,2.825,.595)
        if i in (467,494,428,96):
            for s in sides:rod(V(-.186,0,s*.357),V(-.525,1.925,s*.357),.041,STEEL)
        rack(m,i,g)
        if i==116:
            view(0,1.204,2.693,.453)
            for s in sides:m.arm(s,m.S(s)+.641*tilt(pi*q),bend=-X)
    elif f=='single':
        m=standing(.935*q)
        m.leg(1,m.H(1)+.865*tilt(pi-q*1.57),m.H(1)+.44*tilt(pi-q*1.57),tilt(1.57-q))
        rack(m,i,g)
    elif f=='lunge':
        rear='reverse' in db[i]['slug']
        fixed='split' in db[i]['slug']
        walk='walking' in db[i]['slug'] or 'alternating' in db[i]['slug']
        m=split(.5 if i==578 else t,not fixed,walk)
        view(.135,.97,2.499,.458)
        if rear:
            # Translate from a stepping front foot to a stationary front foot.
            offset=m.legs[1][1][0]
            a=V(-offset*.82,0)
            m.hip+=a;m.neck+=a
            for s in sides:
                k,b,d=m.legs[s];m.leg(s,b+a,d=d)
            view(-.245,.965,2.6,.49)
        if 'bulgarian' in db[i]['slug']:
            seat(-.54,.315,.414);m.leg(-1,V(-.49,.395,-.13),d=-X)
        if i in (107,317):seat(m.legs[1][1][0],.071,.33)
        rack(m,i,g)
        if i==678:twist(m,sin(2*pi*t))
    elif f=='side':
        v=sin(2*pi*t)
        view(0,.974,2.454,1.259)
        m=Athlete(V(-.1*abs(v),.773-.329*abs(v),.482*v),tilt(.087+.43*abs(v)))
        for s in sides:m.leg(s,flat(.005,s,w=.567),d=X)
        rack(m,i,g)
    elif f=='step':
        m=step_up(t if i not in (547,593) else (t+.5)%1)
        if i in (63,86,593):
            k=m.H(-1)+.436*tilt(pi-1.52*q**3)
            m.leg(-1,k-.426*Y,k,X)
        rack(m,i,g)
    elif f in ('hinge','unilateral'):
        if f=='unilateral':
            m=kick(q,1141)
        else:m=pullup_hip(q*(.836 if i in (79,87,289,345,375) else 1),i in (598,570))
        if i in (24,237,601,605):rack(m,i,g)
        else:
            pts={}
            for s in sides:
                a=m.S(s)+V(.043,-.636,.058*s)
                if g in ('bar','smith'):a=V(.148+.043*q,m.neck[1]-.632,.253*s)
                if i in (83,114,283,381):m.gaze=tilt(.2+1.63*q)
                m.arm(s,a,bend=-X)
                if g!='none' and not (i in (218,544) and s==-1):pts[s]=a
            accessory(m,i,g,pts,V(-.566,.045))
    elif f=='bridge':
        if i in (15,227,241,280,371,431,542):
            m=thrust(q,294 if i==431 else 1642) if i not in (542,15) else bridge(t,True)
            if i in (227,280):m.leg(1,m.H(1)-m.u*.856,m.H(1)-m.u*.43,Y)
        else:
            m=bridge(t)
            if i==23:rope(m.legs[1][0],m.legs[-1][0])
            if i==65:bar(m.hip+Y*.155,.135)
            if i==226:
                seat(.505,.193,.36);bell(m.hip+Y*.151,Z)
                for s in sides:m.leg(s,flat(.41,s,.269),d=X)
            if i==315:
                for s in sides:m.leg(s,flat(.368,s,w=.039),V(.24,.324,.365*s),X)
            if i==622:
                for s in sides:rope(m.legs[s][1],V(.66,1.283,s*.12))
    elif f=='calf':
        if i in (176,444,509):
            m=sit();view(.172,.746,1.932,.476)
            for s in sides:
                m.leg(s,flat(.442+.061*q,s,.072+.083*q),flat(.425,s,.51+.088*q),tilt(pi/2+.572*q))
                m.arm(s,m.legs[s][0]+Y*.098,bend=-X)
                if i==444:rod(m.legs[s][0]+Y*.074,V(.745,.098,.179*s),.042,STEEL)
            return m
        m=calf(t)
        if i in (546,279):m.leg(-1,V(-.272,.316,-.144),d=X)
        if i==108:m.u=tilt(1.157);m.neck=m.hip+.538*m.u;m.gaze=m.u
        if i==580:
            if t<=.5 or t==1:m=standing(wave(2*t))
            else:
                m=standing()
                h=wave(2*t)
                m.hip+=Y*.095*h;m.neck+=Y*.095*h
                for s in sides:m.leg(s,flat(.062*h,s,.072+.095*h),d=tilt(pi/2+.573*h))
        if i==580:view(0,1.02,2.39,.44)
        if i==560:view(0,1.021,2.476,.507)
        rack(m,i,g)
    elif f=='leg':
        m=standing()
        a=m.H(1)
        d=V(0,-cos(q),sin(q))
        if i in (402,403):d=tilt(pi+1.17*sin(2*pi*t))
        if i in (144,322):d=tilt(pi+q*.893)
        if i in (46,294,658):
            for s in sides:m.leg(s,flat(0,s,.072+.031*q),d=tilt(pi/2-.596*q))
            if i==294:bell(V(.13,.187+.078*q),Z)
        elif i in (536,677):
            k=a+.44*tilt(pi-1.883*(q if i==677 else 1))
            m.leg(1,k-Y*.419,k,X)
        else:
            m.leg(1,a+.858*d,a+.435*d,X)
            view(.015,.956,2.487,1.127 if i not in (144,322,402,403) else .381)
        chest(m)
        if g in ('cable','band','machine'):rope(m.legs[1][1]+Y*.043,V(.319,.072,-.344))
    elif f=='jump':
        if i in (118,539,659):return skater(t)
        m=standing(wave(2*t)*.68 if t<.5 and i not in (356,476,358) else 0)
        lift=wave(2*t) if t>=.5 else 0
        if i in (356,476,358):lift=q*.56
        a=V(.572*q if i in (119,122) else 0,.322*lift)
        m.hip+=a;m.neck+=a
        for s in sides:
            k,b,d=m.legs[s]
            m.leg(s,b+a+V(0,.262*lift if i==670 or (i in (0,543) and s==-1) else 0,.389*s*lift if i==358 else 0),d=X)
            ang=(2.763*q if i==358 else .22+lift*2.583)
            m.arm(s,m.S(s)+V(0 if i==358 else .628*sin(ang),-.625*cos(ang),s*.628*sin(ang) if i==358 else 0),bend=-X)
        view(.19,1.24,3.028,1.19 if i==358 else .383)
        if i==119:seat(.791,.238)
        if i==356:
            p=V(.862*sin(2*pi*t),1.035-.984*cos(2*pi*t))
            for s in sides:rope(m.arms[s][1],p)
    elif f=='run':
        m=gait(t,'run')
        if i==669:box(V(0,.002),1.659,.039,.552,RUBBER)
    elif f=='carry':
        m=Athlete(V(0,.896+.032*wave(t*2)))
        for s in sides:
            r=(t+.25*s)%1
            m.leg(s,flat(.238*cos(2*pi*r),s,.073+.153*max(0,sin(2*pi*r))),d=X)
        rest(m)
        accessory(m,i,g,{s:m.arms[s][1]+Z*s*.028 for s in sides if s==1 or i not in (290,382)})
    else:
        view(0,1.155,2.831,.55)
        m=pullup_hip(max(0,1-2*q))
        p=m.neck+V(.116+.286*sin(q*pi),-.627+1.241*q)
        if i in (88,293,385):m=standing(1-q);p=m.neck+V(.148,.011+.606*q)
        if i==449:oval(p,.116,ACCENT)
        pts={}
        for s in sides:
            a=p+Z*s*(.26 if i!=449 else .09)
            m.arm(s,a,bend=-X+Z*s*.66)
            if i not in (274,527) or s==1:pts[s]=a
        accessory(m,i,g,pts)
    return m

def upper(i,t,q,g,f):
    slug=db[i]['slug']
    single='single-arm' in slug or i in (93,216,277,377,399,400,411,448,531,633)
    seated='seated' in slug or g=='machine' or i in (36,216,240,244,245,246,256,306,307,397,452,456,532,685,687)
    prone=i in (163,180,250,252,413,440,479,506,575,597)
    overhead=f in ('press','lat') or i in (267,149,148,155,533,534,623,650)
    h=1.157 if overhead and not seated else .985
    size=2.777 if overhead else 2.535
    yaw=.762 if f in ('raise','press','fly') else .417
    view(0,h,size,yaw,.196)
    m=sit() if seated else standing()
    if i in (28,154):
        m=Athlete(V(0,.496))
        for s in sides:m.leg(s,flat(-.424,s,.083),flat(0,s,.06),-X)
    if i==694:
        m=Athlete(V(0,.127))
        for s in sides:m.leg(s,flat(.861,s),flat(.436,s,.112),Y)
    if i in (244,245,246,268,275):
        m.u=tilt(.92 if i in (268,275) else -.42);m.neck=m.hip+m.u*.538;m.gaze=m.u
        if i!=268:rod(m.hip-X*.116,m.neck-X*.12,.04,RUBBER,.16,X)
    if f=='row' and not seated and g not in ('cable','straps','band') or i in (42,172,259,295,8,396):
        m=pullup_hip(.914 if i!=693 else .542)
    if f=='row' and g=='straps':
        u=tilt(-1.047+.557*q)
        m=Athlete(V(.422,.076)+.858*u,u)
        for s in sides:m.leg(s,flat(.422,s),m.H(s)-.434*u,X)
    if prone:
        m=Athlete(V(-.143,.859),X,-Y)
        seat(.052,.721,1.12)
        for s in sides:m.leg(s,flat(-.716,s,.473),V(-.568,.813,.121*s),-Y)
    lying=f=='bench' or i in (75,81,224,257,282,308,355,654)
    if lying:
        a=.492 if 'incline' in slug else -.223 if 'decline' in slug else 0
        if i==254:a=1.118
        floor='floor' in slug
        y=.127 if floor else .562
        m=Athlete(V(0,y),tilt(-pi/2+a),Y)
        if not floor:
            seat(.087,.437,.42)
            p=m.hip-m.f*.164
            rod(p,p+m.u*.889,.058,RUBBER,.188,m.f,4)
            rod(p+m.u*.58,V(-.583,.018),.045,STEEL)
        for s in sides:
            b=flat(.537,s,w=.223)
            m.leg(s,b,ik(m.H(s),b,Y),X)
        view(-.141,.742 if not floor else .509,2.768 if i in (75,257) else 2.438,.52,.282)
        if g=="smith":view(-.132,1.044,2.694,.504,.194)
    pts={}
    direction=X
    anchor=V(.856,.112)
    if f in ('curl','triceps') and ('preacher' in slug or i==216):
        rod(V(.453,.632),V(.25,.897),.049,RUBBER,.245,Y)
    for s in sides:
        a=m.S(s)
        if s<0 and single:
            m.arm(s,a+V(.05,-.628,-.093),bend=-X)
            continue
        v=1-q if (i in (7,369,584) and s==-1) else q
        pivot=None
        pole=-X+Z*s*.413
        if f=='bench':
            width=.19 if 'close' in slug else .44 if 'wide' in slug else .302
            if 'fly' in slug:
                p=a+Y*(.622*sin(v*1.476))+Z*s*(.619*cos(v*1.476)-.14)
                pole=X-Y
            else:
                p=a+V(.112*(1-v),.234+.389*v,s*(width-.192))
                if g in ('db','kb'):p+=Z*s*(.102-.178*v)
                pole=Z*s+X*.715-Y*.29
            anchor=V(-.868,.123)
        if f=='row':
            if prone:
                p=a+V(-.292*v,-.632+.484*v,.093*s)
                pole=Y-X*.25
            elif m.u[0]>.53:
                p=mix(a+V(.054,-.633,.058*s),m.hip+V(.076,.185,.279*s),v)
                pole=-X+Y*.45
                if i in (77,165):pole+=Z*s*.93
            else:
                p=a+V(.601-.472*v,-.165-.114*v,.053*s)
                pole=-X-Y*.536+Z*s*.358
            anchor=V(.969,1.879 if 'high' in slug or g=='straps' else .754)
            if i in (70,396,448,531):rod(p,V(-.977,.034),.027,STEEL);oval(p,.086,RUBBER)
        if f=='curl':
            r=.19+.715*('preacher' in slug or i in (216,575))
            pivot=a+.307*tilt(pi-r)
            if i==60:pivot-=X*.135*v
            p=pivot+.33*tilt(pi-r-.097-v*(2.198 if r<.25 else 1.756))
            if i==188:p-=Z*s*.187*v
            if i in (7,153,188,239,240,246,286):direction=tilt(pi-r-v*2.221)
            elif i==696:direction=unit(Z*cos(pi*t)+X*sin(pi*t))
            else:direction=Z
            anchor=V(.309,.036)
        if f=='press':
            p=a+V(.144-.131*v,.053+.571*v,.121*s)
            if i in (95,120):p-=X*.258*(1-v)
            if i==12:p+=V(.082*(1-v),0,-s*.201*(1-v))
            if i in (395,530):
                p=a+V(.209+.241*v,.043+.396*v,.023*s)
                rod(p,V(1.114,.022),.027,STEEL)
                oval(p+.13*X,.095,RUBBER)
            if i==461:p=a+.64*Y
            pole=Z*s-Y*.59
            anchor=V(-.264,.061)
        if f=='raise':
            if 'shrug' in slug:
                p=a+V(.104,-.622+.095*v,s*.086)
                if g in ('bar','smith'):p+=X*.067
                if i==49:p-=X*.261
                pole=-X
            elif i in (89,158,173,278,297,309):
                p=a+V(.174+.049*v,-.609+.511*v,-s*.046)
                pole=Z*s+Y
            else:
                angle=.093+v*(2.86 if i in (264,623,650) else 1.484)
                d=Z*s
                if 'front' in slug or i in (472,623,8):d=X
                if i==398:d=Z*s*cos(v*pi/2)+X*sin(v*pi/2)
                if i==650:d=unit(Z*s+X)
                p=a+.637*(d*sin(angle)-Y*cos(angle))
                pole=-X-Y*.53
                if i==473:p=a-Y*.637
            anchor=V(.066,.064)
        if f=='triceps':
            if lying:
                pivot=a+.302*unit(Y-X*.24)
                p=pivot+.329*tilt(-1.819+1.78*v)
            elif overhead:
                pivot=a+Y*.302
                p=pivot+.331*tilt(-1.94+1.886*v)
            elif i in (42,172,295):
                pivot=a-.314*m.u
                p=pivot+.33*tilt(-pi+1.193*v)
            else:
                pivot=a+V(.061,-.303)
                p=pivot+.332*tilt(1.212+1.825*v)
                if i==187:p-=Z*s*.185*(1-v)
            anchor=V(.596,1.957 if not overhead else .236)
        if f=='fly':
            if 'face-pull' in slug or i==616:
                p=a+V(.613-.536*v,.088+.036*v,.069*s)
                pole=Z*s-X*.26
            elif 'press' in slug:
                p=a+V(.163+.462*v,.005,.148*s*(1-v))
                pole=Z*s-Y*.399
            else:
                r=v if i in (137,496) else 1-v
                p=a+.607*V(cos(r*1.429),(.37 if i==146 else -.37 if i==141 else 0)*v,s*sin(r*1.429))-Z*s*.13*(1-r)
                pole=-X-Y
            anchor=V(.854 if 'face' in slug or g=='straps' else -.641,1.494 if i!=146 else .143)
        if f=='lat':
            if lying:
                p=a+.634*tilt(-1.66+1.65*v)
                pole=-Y
                view(-.459,.736,3.112,.33)
            elif i in (41,156,433,595,596):
                p=a+.631*tilt(.723+2.192*v)
            else:
                p=a+V(.118+.05*v,.599-.629*v,s*(.273 if i==685 else .118))
                pole=-Y+Z*s
            anchor=V(.207,2.077 if not seated else 1.93)
            if i in (397,452,456,532,685):g='cable'
        m.arm(s,p,pivot,bend=pole)
        pts[s]=p
    if g=='straps':anchor=V(.847,1.985)
    if g in ('band','cable','machine','straps') and not lying:view(.098,1.104,2.795,yaw)
    accessory(m,i,g,pts,anchor,direction)
    return m

def other(i,t,q,g,f):
    slug=db[i]['slug']
    a=2*pi*t
    view(0,.97,2.446,.529,.215)
    if f=='pushup':
        m=press_floor(t,.385 if i in (183,351,492,688) else 0)
        if i in (450,374,579,607,621,627,631,632):m=press_floor(0)
        for s in sides:
            k,b,d=m.legs[s]
            e,p=m.arms[s]
            if i in (10,183,207,688,689,690):
                p[2]=s*(.446 if i in (688,689,690) else .471 if i==10 and s<0 else .111)
                m.arm(s,p,bend=-X+Z*s*.715)
            if i==111:m.leg(s,V(-.682,.175,.133*s),V(-.339,.06,.136*s),-X)
            if i in (201,581,617,607,627,631,632):
                m.leg(s,b+Y*.23,k+Y*.139,-Y)
                if i>=607:rope(b+Y*.23,V(-.8,1.298,.12*s))
                elif i==581:oval(V(-.783,.151),.153,0x41838c)
                else:seat(-.788,.222)
            if i in (450,579,607,627,631):
                r=wave(2*t) if (s==1)==(t<.5) else 0
                if i not in (450,631):r=q
                m.leg(s,b+X*.569*r+Y*.092*r,ik(m.H(s),b+X*.569*r+Y*.092*r,-Y),-Y)
            if i in (215,374,474):
                p[1]=.106
                if i==374 and (s>0)==(t<.5):p=mix(p,m.hip+Z*s*.275,wave(2*t))
                m.arm(s,p,bend=-X);m.support[s]=False
                if i==215:bell(p)
                else:kettle(p+Y*.181)
        if i in (468,632):m.hip+=Y*(.25+.155*q if i==468 else .458*q);m.u=unit(m.neck-m.hip)
        return m
    if f=='core':
        if i==196:
            m=alternating(t,False)
            for s in sides:bell(m.arms[s][1],Z)
            return m
        if i==113:
            m=Athlete(V(0,.132),tilt(-.61))
            twist(m,1.23*sin(a))
            view(.17,.551,2.024,.611)
            for s in sides:
                m.leg(s,flat(.717,s,.197),d=Y)
                m.arm(s,V(.307,.37,.361*sin(a)+.063*s),bend=-Y)
            return m
        view(0,.556,2.451,.42,.318)
        r=q*(1.247 if i in (202,281,478,550,674) else .447)
        m=Athlete(V(0,.133),tilt(-1.57+r),Y)
        if i==100:twist(m,.86*sin(a))
        for s in sides:
            if i in (98,416,674):
                d=tilt(1.553-1.186*q)
                m.leg(s,m.H(s)+.86*d,m.H(s)+.44*d,Y)
            elif i in (100,489):
                v=.5+.5*sin(a)*s if i==100 else q
                k=m.H(s)+.437*tilt(1.234-1.979*v)
                m.leg(s,k+tilt(1.576+.591*v)*.423,k,Y)
            else:m.leg(s,flat(.516,s),ik(m.H(s),flat(.516,s),Y),X)
            m.arm(s,m.neck+m.u*.122+Z*s*.122,bend=Z*s+Y*.412)
            if i in (674,600,478):
                p=m.S(s)+.635*tilt((-1.38+2.119*q) if i==674 else -1.445*q if i==600 else .056)
                m.arm(s,p,bend=-X)
                if i==478:bell(p)
        if i in (223,281):bell(m.neck+m.f*.203,Z)
        if i==98:rod(V(-.798,.104,-.314),V(-.798,.104,.314),.024,STEEL)
        return m
    if f=='plank':
        if i in (102,332,497,609):
            m=press_floor(0 if i==332 else t,static=i!=332)
            if i in (102,609):m.hip+=X*.17*q;m.neck+=X*.17*q
            if i==609:
                for s in sides:rope(m.legs[s][1],V(-.88,1.221,.155*s))
            return m
        m=side_plank(t)
        if i in (272,523):
            view(-.076,.741,2.395,.247)
            p=m.S(1)+.636*tilt(-pi*.5*(1-q) if i==523 else .023)
            m.arm(1,p,bend=Z);bell(p)
        if i==185:seat(-.794,.272,.327)
        if i==638:rope(m.legs[-1][1],V(-.94,1.286))
        return m
    if f=='quad':
        if i==628:
            m=wheel(q)
            for s in sides:rope(m.arms[s][1],V(1.218,1.064))
            return m
        m=alternating(0,True)
        if i in (310,487,134):
            d=V(-sin(1.576*q),-cos(1.576*q)) if i!=310 else V(0,-cos(q*1.278),sin(q*1.278))
            k=m.H(1)+.439*d
            b=k+(-X*.423 if i==310 else d*.425 if i==134 else .427*tilt(-pi/2+1.57*q))
            m.leg(1,b,k,unit(b-k))
            if i==134:rope(b,V(.834,.06))
        if i in (316,178):
            m.hip+=V(-.176*q,.064*q)
            m.neck+=V(-.116*q,.069*q)
            m.gaze=tilt(1.067+.945*q)
        if i==488:m.arm(1,m.S(1)+.633*V(0,-cos(pi*q),sin(pi*q)),bend=-X);m.support[1]=False
        return m
    if f=='posterior':

        if i in (211,420,535):m=back(q,301)
        else:m=back(q,1348)
        if i in (292,481,599):view(.141,.493,2.956,.336,.26)
        for s in sides:
            if i in (292,481,599):
                p=m.S(s)+.637*unit(X+Y*.236*q+Z*(s*.764 if i==481 else 0))
                m.arm(s,p,bend=-Y)
                k,b,d=m.legs[s];m.leg(s,b+.286*Y*q,k+Y*.142*q,d)
                if i==292:bell(p)
            if i==495:
                d=tilt(-pi+.5+1.23*q)
                if s==-1:m.hip+=Y*.644;m.neck+=Y*.644
                m.leg(s,m.H(s)+.86*d,m.H(s)+.436*d,-X)
        if i==211:bell(m.neck+m.f*.154,Z)
        if i==495:seat(.388,.644,.712)
        return m
    if f=='roller':
        if i==514:
            m=sit()
            for s in sides:
                k=m.legs[s][0]
                m.leg(s,k+.428*tilt(1.61+1.615*q),k,X)
                rod(m.legs[s][1],k,.022,STEEL)
            rest(m);return m
        if i in (556,582,619,664):
            m=bridge(.5)
            for s in sides:
                b=flat(.758-.402*q,s,.264 if i==582 else .093)
                m.leg(s,b,ik(m.H(s),b,Y),Y)
                if i==619:rope(b,V(.809,1.088,.124*s))
            if i==582:oval(V(.793-.402*q,.132),.145,0x358481)
            return m
        view(0,.598,2.387,.437)
        m=Athlete(V(0,.517),X,-Y)
        seat(.264,.396,1.225)
        for s in sides:
            k=m.H(s)-X*.431
            v=q if s==1 or i!=168 else 0
            b=k+.417*tilt(-pi/2+1.892*v)
            m.leg(s,b,k,unit(b-k))
            m.arm(s,m.S(s)+V(.293,-.466,.03*s),bend=-Y)
            if i in (30,168):rope(b,V(-1,.05,s*.127))
            if i==414:rod(k,b,.023,STEEL)
        if i==251:bell(b-Z*.105,Z)
        return m
    if f=='bars':
        view(0,1.219,2.909,.778)
        dips=i in (97,177,208,393,424,463,464,681)
        raise_leg=i in (177,208,336,337,660,681)
        if i in (354,625,624,626):
            view(0,.736,2.404,.485)
            u=tilt(-1.37+.52*q)
            m=Athlete(V(.816,.076)+.863*u,u,Y)
            for s in sides:
                m.leg(s,flat(.816,s),m.H(s)-u*.434,X)
                p=V(-.433,.859,s*.254)
                m.arm(s,p,bend=-Y)
                rod(p,p+Y*.477,.018,STEEL)
            return m
        rise=0 if raise_leg or i in (197,463,393,662) else (.129 if i==505 else .458)*q
        m=Athlete(V(0,1.12+rise))
        for s in sides:
            p=V(.054,1.191 if dips else 2.262,s*(.411 if i==686 else .265))
            if dips:
                rod(p-X*.331,p+X*.331,.025,RUBBER)
                rod(p-X*.212,p-X*.212-Y*1.191,.029,STEEL)
                m.hip[1]=1.19-(.329*q if not raise_leg and i!=463 else 0)
                m.neck=m.hip+Y*.538
            else:
                rod(V(.054,2.262,-.621),V(.054,2.262,.621),.024,STEEL)
            m.arm(s,p,bend=-X+Z*s*.57)
            r=q if raise_leg else 1 if i in (393,394) else 0
            d=tilt(pi-(2.729 if i==660 else 1.577)*r)
            k=m.H(s)+.431*d
            b=k+.429*(-Y if i in (177,208,336) else d)
            m.leg(s,b,k,d if r>.05 else X)
            if i==20:rope(b,p)
        if i==662:
            for s in sides:rod(m.arms[s][1],m.arms[s][1]+Y*.207,.021,0x306766)
            rod(V(.054,2.469,-.603),V(.054,2.469,.603),.021,STEEL)
        if i in (681,682):oval(m.hip-Y*.212,.11,RUBBER)
        return m
    if f=='legsMachine':
        view(.186,.789,2.244,.747)
        m=sit();rest(m)
        for s in sides:
            k=m.legs[s][0]
            if i in (429,430):
                r=q if i==429 else 1-q
                d=V(cos(r*.959),0,s*sin(r*.959))
                k=m.H(s)+d*.432
                b=k-Y*.432
            elif i in (390,435,439):
                b=k+.429*tilt(pi-1.568*q)
            else:
                v=q if i not in (347,401) else .881
                d=tilt(.824 if i in (418,436) else 1.57)
                b=m.H(s)+d*(.479+.377*v)
                k=ik(m.H(s),b,Y)
                rod(b+X*(.104+.08*q*(i in (347,401)))-Y*.081,b+X*.115+Y*.233,.033,RUBBER,.135,X)
            m.leg(s,b,k,tilt(1.38*q) if i in (347,401) else X)
            rod(k,V(.146,.186,.329*s),.019,STEEL)
        return m

    if f=='swim':
        view(0,.801,2.958,.311,.19)
        m=Athlete(V(-.135,.833),X,Y if i==19 else -Y)
        for s in sides:
            r=a+(pi if s<0 and i not in (121,126) else 0)
            b=m.H(s)+V(-.846,.151*sin(r),0)
            m.leg(s,b,m.H(s)+V(-.434,.086*sin(r),0),-X)
            p=m.S(s)+.633*V(cos(r),sin(r),0)
            if i==121:p=m.S(s)+.617*V(cos(q*1.83),0,s*sin(q*1.83))
            if i==651:p=m.S(s)+X*.64
            m.arm(s,p,bend=Z*s)
        return m
    if f=='bike':
        view(.133,.97,2.329,.427)
        stair=i in (583,675)
        spin=i not in (9,305,583,675)
        m=Athlete(V(0,.918),tilt(.63 if spin else .16))
        rod(V(.115,.011),m.hip-Y*.097,.036,STEEL)
        box(V(.142,.031),1.145,.061,.269,STEEL)
        rod(V(.557,.026),V(.602,1.26),.033,STEEL)
        if spin:box(V(0,.812),.231,.052,.227,RUBBER)
        rod(V(.432,.31,-.066),V(.432,.31,.066),.247,RUBBER)
        for s in sides:
            b=V(.135+.181*s*cos(a)*(not stair),.348+.176*s*sin(a),s*.154)
            m.leg(s,b,d=X)
            rod(V(.14,.28,s*.154),b-Y*.065,.015,STEEL)
            box(b-Y*.08,.24,.031,.121,RUBBER)
            p=V(.627,1.218,.21*s)
            if not spin or i==13:
                p+=V(.139*s*cos(a),.306*sin(a)*s if stair else 0)
                rod(b,p,.016,STEEL)
            m.arm(s,p,bend=-Y)
        return m
    if f=='rower':return rowing(t if i==500 else (t*2)%1)
    if f=='arm':
        if i in (238,370):
            m=standing()
            p=m.neck+V(.241*cos(a),.169,.262*sin(a))
            for s in sides:m.arm(s,p+Z*.079*s,bend=Z*s-Y)
            if i==238:bell(p,Z)
            else:kettle(p+Y*.138)
            return m
        m=sit() if i in (518,519,516,91,175,300,301,408,409,184) else standing()
        view(.077,1.102 if i in (11,37,123) else .923,2.614 if i in (11,37,123) else 2.249,.767)
        for s in sides:
            if i in (11,37,123):
                angle=a if i==11 else 4.228*q
                p=m.S(s)+.535*tilt(pi-angle)+Z*s*.354
                m.arm(s,p,bend=-Y)
            elif i in (22,27,139):
                e=m.S(s)-Y*.308
                p=e+.325*V(cos(q*1.75),0,s*sin(q*1.75))
                m.arm(s,p,e)
                rope(p,V(.036,p[1],-.691*s))
            elif i==516:
                p=m.S(s)+V(.133*cos(a),-.558+.05*sin(a),s*.048)
                m.arm(s,p,bend=-X)
            else:
                e=m.S(s)+V(.058,-.302,s*.048)
                p=e+V(.312,.079*sin(a),0)
                m.arm(s,p,e)
                d=tilt(.56+q*1.84)
                if i in (518,519):rod(p,p+d*.117,.017,0xc38765)
                elif i not in (91,692,175):bell(p,d)
                if i==175:rope(p,V(.703,.034))
        if i in (37,123,91,692):
            rod(p-Z*p[2]*2,p,.019,STEEL)
            if i==692:rope(p-Z*p[2],V(p[0],.14+.416*q))
        return m
    if f=='rotation':
        if i in (162,498):return upright(q,1650,t)
        m=sit() if i==521 else standing()
        r=1.211*sin(a)
        twist(m,r)
        p=m.neck+V(.519*cos(r),.332*sin(a) if i not in (150,462) else -.123,.519*sin(r))
        if i in (150,462):p=V(.163+.411*q,1.349)
        if i in (299,388):
            view(0,1.09,2.862,.809,.2)
            bend(m,.935*q)
            p=m.S(-1)+Y*.636
            if i==299:bell(p)
            else:kettle(p+Y*.118)
            m.arm(-1,p,bend=-X)
            m.arm(1,m.S(1)-Y*.632,bend=-X)
        else:
            for s in sides:m.arm(s,p+Z*.061*s,bend=-Y+Z*s*.477)
            if i!=521:rope(p,V(.282,.16 if i==169 else 1.462,-.812))
        return m
    if f=='mobility':
        if i in (325,391,576,618,691):
            m=lunge(q,1868 if i==691 else 1874 if i==576 else 1804 if i==391 else 1867)
            if i==618:rope(m.arms[-1][1],V(.745,1.956))
            return m
        if i in (2,3,4,5,480,454):
            view(-.029,.445,2.216,.391,.319)
            m=Athlete(V(0,.121),tilt(1.57-(.574+.105*(i%4))*q),-Y)
            for s in sides:
                m.leg(s,V(-.854,.081,.132*s),V(-.426,.083,.123*s),-X)
                p=V(.386+.064*(i%3),.043,s*.276)
                m.arm(s,p,bend=-X)
                m.support[s]=True
            return m
        if i in (1,6,469,620):
            view(.086,.591,2.242,1.079,.379)
            m=Athlete(V(0,.147),tilt(.258+.53*q if i!=469 else 0))
            if i==469:bend(m,.734*q)
            for s in sides:
                k=V(.211,.117,s*.402)
                if i==1:k=V(.327,.122+.24*abs(sin(a)),.117*s+.256*cos(a))
                m.leg(s,V(.622,.072,.393*s),k,Y)
                m.arm(s,m.S(s)+V(.459,-.419,.132*s),bend=-Y)
                if i==620:rope(m.arms[s][1],V(.933,1.149))
            return m
        if i in (45,459,460):
            view(.011,.438,2.331,.265,.352)
            m=Athlete(V(0,.184),-X,Z)
            for s in sides:
                k=V(.343,.134+.083*s+(.317*q if i==45 and s<0 else 0),.239)
                m.leg(s,V(.656,.133-.072*s,-.037),k,Z)
                m.arm(s,m.S(s)+.64*V(0,sin(q*pi) if s<0 else 0,cos(q*pi) if s<0 else 1),bend=X)
            if i==45:rope(m.legs[1][0],m.legs[-1][0])
            return m
        if i in (453,656,657):
            m=supine(.21*q,167)
            if i==657:rod(V(-.254,.069,-.34),V(-.254,.069,.34),.069,0x358481)
            if i==656:m.leg(1,flat(.827,1),d=Y)
            return m
        if i==591:
            m=pullup_hip(.735*q)
            box(V(.898,.948),.043,1.898,.736,STEEL)
            for s in sides:m.arm(s,V(.867,1.438,.211*s),bend=-Y)
            return m
        m=sit()
        m.gaze=tilt(-.121+.49*q)
        rest(m)
        if i==513:m.gaze=unit(Y+Z*.684*q)
        if i in (515,517):
            m.u=tilt(.213-.467*q);m.neck=m.hip+.538*m.u;chest(m)
        if i==512:
            k=m.legs[1][0]
            m.leg(1,k+V(0,-.425*cos(q),.425*sin(q)),k,X)
        return m
    if f=='dynamic':
        if i in (125,447,610):
            m=burpee(t)
            if i==447:
                view(.076,1.067,3.184,.337)
                for s in sides:bell(m.arms[s][1])
            if i==610:rope(m.legs[1][1],V(-1.102,1.163))
            return m
        if i in (296,386,671):
            # Three transitions: floor to seat, half kneel, stand.
            r=ease(q*3);v=ease(q*3-1);w=ease(q*3-2)
            m=Athlete(V(-.11,.128+.372*v+.431*w),tilt(-1.57+1.45*r+.12*w),Y if r<.8 else X)
            view(0,1.088,2.819,.635)
            for s in sides:
                b=flat((.722-.468*r-.329*v if s<0 else .425)-.388*w,s)
                m.leg(s,b,ik(m.H(s),b,unit(X*(r+.02)+Y*(1-r))),X)
                p=m.S(s)+Y*.636 if s==1 else m.S(s)+.634*tilt(1.75+r*1.341)
                m.arm(s,p,bend=-X)
                if s==1 and i==296:bell(p)
                if s==1 and i==386:kettle(p+Y*.131)
            return m
        if i in (303,458):
            view(.071,.655,2.23,.413)
            u=tilt(1.255*q)
            m=Athlete(V(-.226,.064)+.434*u,u)
            for s in sides:m.leg(s,flat(-.644,s,.089),flat(-.226,s,.064),-X)
            chest(m)
            if i==303:rope(m.neck,V(-.721,1.331))
            return m
        if i==94:
            m=alternating(t,True)
            for s in sides:
                m.leg(s,V(-.641-.083*s*sin(a),.18,.137*s),V(-.266,.172,.152*s),-Y)
                m.arm(s,V(.387+.116*s*sin(a),.051,.223*s),bend=-X)
            return m
        if i==319:return upper(257,t,q,'db','lat')
        if i==47:
            m=legs(341,t,q,'none','carry')
            rope(m.legs[1][1]+Y*.119,m.legs[-1][1]+Y*.119)
            return m
        if i in (392,423):
            m=sit() if i==423 else lunge(q,1867)
            m.u=tilt(.871*q);m.neck=m.hip+.538*m.u;m.gaze=m.u
            chest(m);rope(m.neck,V(.434,1.872))
            return m
        m=standing(.276)
        for s in sides:
            p=m.S(s)+V(.361+.229*s*sin(a),.094+.066*cos(a),.023*s)
            if i==92:
                p=m.S(s)+V(.487,-.189+.205*s*sin(a),.036*s)
                last=p
                for j in range(1,22):
                    v=j/21
                    end=mix(p,V(1.187,.069,s*.17),v)+Y*.086*sin(pi*v)*sin(4*pi*v+a)
                    rod(last,end,.016,RUBBER);last=end
            m.arm(s,p,bend=-Y)
        return m
    raise KeyError((i,f))
