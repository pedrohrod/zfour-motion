from geometry import *
STEEL=0x798696
RUBBER=0x4b5462 if THEME=='dark' else 0x343a44
ACCENT=0xb55936
def bell(p,axis=X):
    rod(p-axis*.123,p+axis*.123,.017,STEEL)
    for s in (-1,1):
        rod(p+axis*s*.075,p+axis*s*.14,.09,RUBBER,k=8)
        rod(p+axis*s*.14,p+axis*s*.144,.032,STEEL)
def kettle(p):
    oval(p-Y*.176,.106,RUBBER,.094,.101)
    rod(p-X*.068,p+X*.068,.016,STEEL)
    for s in (-1,1):
        rod(p+X*.068*s,p+X*.084*s-Y*.145,.016,STEEL)
def bench(x,h):
    box(V(x,h-.035),.48,.07,.92,RUBBER)
    for s in (-1,1):
        box(V(x,h*.46,.36*s),.36,h-.07,.05,STEEL)
        box(V(x,.024,.36*s),.47,.048,.1,RUBBER)
        lib.shadow(x,.36*s,.46,.75)
def bag(p):
    rod(p-Z*.37,p+Z*.37,.105,0x73533e)
    for s in (-1,1):
        oval(p+Z*s*.37,.104,0x684834,.045,.104)
        rod(p+Z*s*.24,p+Z*s*.292,.109,0x252830)
def sled(x):
    box(V(x,.116),.82,.08,.59,STEEL)
    for s in (-1,1):
        box(V(x,.05,.275*s),.93,.1,.083,RUBBER)
        for j in (-1,1):
            a=V(x+j*.343,.14,s*.255)
            rod(a,a+Y*.993,.024,STEEL)
        lib.shadow(x,s*.275,.7,.68)
    rod(V(x,.12),V(x,.67),.027,STEEL)
    for j in range(4):
        rod(V(x,.16+j*.072),V(x,.226+j*.072),.218,RUBBER)
def skier():
    box(V(.36,.02),.7,.04,.64,RUBBER)
    rod(V(.66,0),V(.66,2.12),.054,STEEL)
    for s in (-1,1):
        rod(V(.66,1.88),V(.45,2.16,.29*s),.04,STEEL)
    rod(V(.66,.41,-.095),V(.66,.41,.095),.214,RUBBER)
    rod(V(.66,.41,-.102),V(.66,.41,.102),.17,STEEL)
def rower(x,p):
    box(V(-.05,.215),2.05,.077,.088,STEEL)
    box(V(x,.291),.265,.083,.32,RUBBER)
    for i in (-.94,.83):
        box(V(i,.105),.078,.2,.09,STEEL)
        box(V(i,.028),.11,.056,.55,RUBBER)
    rod(V(.825,.31,-.103),V(.825,.31,.103),.27,RUBBER)
    rod(V(.825,.31,.104),V(.825,.31,.115),.21,STEEL)
    rod(V(.825,.31,.115),V(.825,.31,.12),.174,RUBBER)
    rod(V(.8,.42),V(.665,.91),.02,STEEL)
    box(V(.665,.91),.06,.127,.21,RUBBER)
    rod(p,V(.825,.536),.006,STEEL)
    rod(p-Z*.235,p+Z*.235,.016,STEEL)
    for s in (-1,1):
        rod(V(.27,.159,.128*s),V(.41,.435,.128*s),.025,RUBBER,.077,Y)
def target():
    box(V(.86,1.54),.056,3.08,.51,0x303947)
    rod(V(.815,2.83),V(.83,2.83),.207,ACCENT)
    rod(V(.803,2.83),V(.814,2.83),.127,STEEL)
