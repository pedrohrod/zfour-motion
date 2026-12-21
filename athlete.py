from geometry import *
SKIN=0xd09473
HAIR=0x3b2f2d if THEME=='dark' else 0x241c1c
TOP=0x5f6e7b if THEME=='dark' else 0x202f39
SHORT=0x45505a
SHOE=0x59636b
SOLE=0xe4e6e3
sides=(-1,1)

def head(p,u,f,z):
    # Head local axes allow a neutral gaze in floor and standing poses.
    def at(x,y,w=0):return p+u*y+f*x+z*w
    p=p+f*.019-u*.008
    loft(at(-.016,-.04),at(.002,.164),f,SKIN,[
       (0,.079,.084,0),(.31,.068,.068,0),(.61,.056,.055,0),(1,.065,.06,0)])
    loft(at(0,.086),at(0,.307),f,SKIN,[
      (0,.019,.029,.069),(.03,.03,.034,.061),(.09,.05,.043,.044),
      (.2,.074,.061,.017),(.31,.084,.065,.008),(.4,.093,.074,.003),
      (.49,.092,.075,.001),(.54,.094,.075,.002),(.61,.098,.076,.001),
      (.73,.096,.076,0),(.84,.087,.07,0),(.95,.053,.047,0),(1,.005,.005,0)],32)
    # Short cropped hair follows the cranium and tapers along the temples.
    loft(at(0,.133),at(0,.318),f,HAIR,[(0,.02,.036,-.076),(.11,.035,.058,-.067),
        (.28,.05,.074,-.056),(.38,.065,.078,-.043),(.48,.084,.08,-.024),
        (.57,.098,.082,-.009),(.61,.105,.082,-.003),(.72,.101,.079,-.001),
        (.81,.089,.071,-.002),(.9,.068,.058,-.002),(.96,.043,.041,-.002),
        (1,.0005,.0006,-.001)],32)
    for s in sides:
        oval(at(-.001,.181,.078*s),.016,SKIN,.01,.026,u,f)
        oval(at(-.002,.181,.087*s),.009,0xb37558,.003,.015,u,f)
        oval(at(.085,.19,.033*s),.005,0x3a2b26,.011,.003,u,f)
        rod(at(.096,.201,.016*s),at(.081,.204,.048*s),.004,0x382722)
        rod(at(.081,.204,.048*s),at(.073,.2,.054*s),.003,0x382722)
        oval(at(.023,.218,.072*s),.01,HAIR,.004,.017,u,f)
    loft(at(.09,.151),at(.088,.201),f,SKIN,[(0,.007,.011,0),(.09,.015,.014,.004),
        (.21,.02,.011,.005),(.32,.017,.01,.005),(.78,.011,.008,0),(1,.007,.009,0)])
    oval(at(.091,.13),.005,0xad6953,.021,.003,u,f)
    oval(at(.091,.125),.005,0xc18064,.019,.003,u,f)

def shoe(a,d,z,k):
    d=unit(d)
    u=np.cross(z,d)
    def at(x,y):return a+d*x+u*y
    leg=unit(k-a)
    rod(a-leg*.014,a+leg*.094,.039,0xebe9e4)
    rod(a+leg*.081,a+leg*.095,.041,0xf7f7f6)
    rod(a+leg*.062,a+leg*.068,.04,0xbec5c7)
    oval(a+u*.008,.058,0x38444b,.048,.033,u,d)
    loft(at(-.069,-.023),at(.186,-.023),u,SHOE,[(0,.016,.022,0),(.06,.043,.04,.003),
        (.24,.056,.048,.012),(.51,.042,.049,0),(.78,.031,.053,-.011),(.95,.022,.042,-.013),(1,.006,.015,-.016)])
    loft(at(-.072,-.056),at(.19,-.056),u,SOLE,[(0,.006,.033,0),(.06,.016,.046,0),
        (.35,.013,.048,-.003),(.77,.012,.055,-.004),(.93,.011,.049,-.001),(1,.008,.015,.01)])
    for i in range(5):
        c=at(.032+i*.014,.037-i*.007)
        rod(c-z*.029,c+z*.029,.003,0xdfe2dc)
    lib.shadow(a[0]+.05,a[2],.28,max(.08,.88-a[1]*3))

class Athlete:
    def __init__(self,hip,up=Y,front=X):
        self.hip=hip
        self.u=unit(up)
        self.z=unit(np.cross(front,self.u))
        self.f=np.cross(self.u,self.z)
        self.neck=hip+self.u*.538
        self.gaze=self.u
        self.support={}
        self.turn=0
        self.legs={}
        self.arms={}
    def H(self,s):return self.hip+self.z*s*.101
    def S(self,s):return self.neck+self.z*s*.192
    def leg(self,s,ankle,knee=None,d=None):
        if knee is None:knee=ik(self.H(s),ankle,self.f)
        self.legs[s]=knee,ankle,self.f if d is None else d
    def arm(self,s,palm,elbow=None,bend=None):
        if elbow is None:elbow=ik(self.S(s),palm,-self.f if bend is None else bend,.312,.334)
        self.arms[s]=elbow,palm
    def draw(self):
        h,u,f,z=self.hip,self.u,self.f,self.z
        lib.shadow(h[0],h[2],.61,.25)
        oval(h-f*.017,.128,SHORT,.177,.128,u,f)
        loft(h,h+u*.54,f,TOP,[(-.02,.097,.133,0),(.14,.123,.161,0),(.21,.12,.159,0),(.244,.113,.155,.003),(.29,.113,.151,.002),
          (.43,.107,.155,.002),(.58,.116,.169,.002),(.74,.13,.179,.006),(.81,.132,.18,.008),(.9,.122,.173,.01),
          (.98,.105,.156,0),(1.042,.082,.136,-.004),(1.085,.052,.105,-.01)],32)
        rod(h+u*.05,h+u*.095,.128,SHORT,.165,f)
        oval(self.neck+u*.031+f*.022,.078,SKIN,.08,.035,u,f)
        for s in sides:
            oval(self.neck+z*.105*s,.092,TOP,.046,.059,u,f)
            oval(self.neck+z*.16*s,.088,SKIN,.056,.067,u,f)
        face=np.cross(self.gaze,z)*cos(self.turn)+z*sin(self.turn)
        head(self.neck,self.gaze,face,np.cross(face,self.gaze))
        for s in sides:
            a=self.H(s)
            k,b,d=self.legs[s]
            loft(a,k,f,SKIN,[(.29,.085,.073,0),(.52,.084,.075,.003),(.68,.084,.072,.008),(.78,.074,.067,.006),(.88,.064,.059,.004),
               (.93,.059,.056,0),(1,.056,.054,0),(1.075,.031,.032,0)])
            oval(k,.058,SKIN,.055,.061,unit(a-b),f)
            loft(a,k,f,SHORT,[(-.22,.064,.057,0),(-.13,.101,.089,-.009),(0,.119,.103,-.009),(.22,.116,.097,0),
              (.4,.106,.091,.005),(.51,.105,.091,.006),(.535,.103,.09,.006),(.54,.065,.06,0)])
            loft(k,b,f,SKIN,[(-.04,.052,.049,0),(.07,.055,.053,-.002),(.17,.055,.052,-.006),(.29,.062,.056,-.012),(.38,.062,.055,-.014),
              (.46,.056,.05,-.012),(.69,.039,.038,-.006),(.93,.032,.033,0),(1,.034,.035,0)])
            shoe(b,d,z,k)
            a=self.S(s)
            e,p=self.arms[s]

            loft(a,e,f,SKIN,[(-.229,.01,.009,-.004),(-.21,.032,.03,0),(-.155,.057,.052,0),
              (-.068,.074,.068,0),(.05,.082,.073,0),(.15,.081,.072,0),
              (.24,.076,.065,.002),(.33,.07,.061,.001),
              (.51,.068,.059,.004),(.61,.063,.056,.006),(.72,.057,.05,.002),(.87,.044,.042,0),(1,.04,.038,0)])
            oval(e,.041,SKIN,.041,.047,unit(a-p),f)
            loft(e,p,f,SKIN,[(0,.04,.039,0),(.12,.048,.044,0),(.22,.05,.045,0),(.34,.047,.04,0),(.54,.037,.034,0),(.73,.029,.028,0),(.88,.027,.024,0)])
            contact=self.support.get(s,0)
            if contact:
                base=p-Y*.012
                rod(e*.26+p*.74,base,.026,SKIN)
                oval(base+X*.022,.056,SKIN,.041,.023)
                for j in range(4):
                    start=base+X*.047+Z*(j-1.5)*.018-Y*.011
                    rod(start,start+X*(.074-.007*abs(j-1.3))+Z*.004*(j-1),.009,SKIN)
            elif getattr(self,'palms',False):
                rod(e*.24+p*.76,p,.026,SKIN)
                oval(p+X*.009,.059,SKIN,.042,.023)
                for j in range(4):
                    start=p+X*.034+Z*(j-1.5)*.017-Y*.01
                    rod(start,start+X*(.078-.009*abs(j-1.3))+Z*.005*(j-1),.009,SKIN)
            else:
                oval(p,.034,SKIN,.041,.061,unit(p-e),f)
                oval(p+unit(e-p)*.014-z*s*.029,.018,SKIN,.018,.034,unit(p-e),f)

