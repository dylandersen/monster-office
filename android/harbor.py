"""Lantern House, a waterfront post office, aquarium and lighthouse.
Rebuild with blender -b --factory-startup --python-exit-code 1 -P harbor.py -- --renders
"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import Kit,PI,TAU,HALF
from math import sin,cos

k=Kit("harbor")
box=k.box
rounded=k.round
ball=k.ball
rod=k.rod
ring=k.ring
part=k.part
line=k.line
text=k.label
pine=0x174947
jade=0x31776a
sea=0x68c8ae
foam=0xabe3c6
gold=0xe3a147
honey=0xffcc5b
butter=0xffe496
ivory=0xffedcf
white=0xfff7e8
sun=0xffed96
peach=0xffb883
clay=0xd35742
scarlet=0xb54238
brick=0x853e35
pink=0xee8c92
plum=0x726190
rose=0xe789a7
blue=0x4284a6
lagoon=0x3cb5bd
teal=0x186479
dusk=0x304762
navy=0x263953
ink=0x24333c
midnight=0x172d39
oak=0xcd9461
wood=0x915737
cocoa=0x613f38
lime=0x98c765
finish=dict(finish=True)

def coin(c,x,y,z,w,d=.09,**kw):
    rod(c,x,y,z,w,d,w,rx=HALF,**kw)
def rim(c,x,y,z,w,h=None,d=None,kind='ring',**kw):
    part(kind,c,x,y,z,w,d or w,h or w,rx=HALF,**kw)
def letter(x,y,z,u=1,c=white,seal=clay):
    rounded(c,x,y,z,.85*u,.57*u,.08*u)
    for i in (-1,1):line(wood,(x+i*.38*u,y+.22*u,z+.046*u),(x,y-.057*u,z+.046*u),.028*u)
    coin(seal,x,y-.05*u,z+.065*u,.164*u,.053*u)
def parcel(x,y,z,w=1,col=clay):
    rounded(oak,x,y+w*.35,z,w,.7*w,.85*w)
    box(col,x,y+w*.35,z,w*1.016,w*.09,.86*w)
    box(col,x,y+w*.35,z,w*.094,w*.706,.869*w)
    box(white,x-.284*w,y+.52*w,z+.426*w,.227*w,.162*w,.024*w)
    for a in (-1,1):
        ball(col,x+.096*w*a,y+.74*w,z,.27*w,.128*w,.11*w,rz=a*.47)
def clock(x,y,z,r):
    coin(pine,x,y,z,2.15*r,.34)
    coin(gold,x,y,z+.2,2*r,.21)
    coin(ivory,x,y,z+.314,1.81*r,.061)
    for i in range(12):
        a=i*TAU/12
        box(pine,x+.761*r*sin(a),y+.761*r*cos(a),z+.358,.05*r,.19*r if not i%3 else .12*r,.039,rz=-a)
    line(ink,(x,y,z+.386),(x-.33*r,y+.23*r,z+.386),.08*r)
    line(ink,(x,y,z+.386),(x+.23*r,y+.54*r,z+.386),.06*r)
    coin(clay,x,y,z+.419,.18*r,.08)
def legs(x,y,z,w,d,c=pine):
    for i in (-1,1):
        for j in (-1,1):
            rod(c,x+w*i,y*.5,z+d*j,.19,y)
            rod(gold,x+w*i,.08,z+d*j,.23,.12)
def wheel(x,y,z,r):
    coin(ink,x,y,z,r*2,r*.68)
    coin(gold,x,y,z+r*.35,r*1.32,r*.21)
    coin(cocoa,x,y,z+r*.48,r*.63,r*.18)
def coral(x,y,z,h,col,sgn=1):
    def branch(a,b,r):
        u,v=[(x+p[0]*sgn*h,y+p[1]*h,z+p[2]*h) for p in (a,b)]
        line(col,u,v,h*r);ball(col,*v,h*r*1.04)
    branch((0,0,0),(.025,.64,.06),.165)
    branch((.025,.64,.06),(-.095,.91,.02),.13)
    branch((.022,.38,.03),(.24,.55,0),.13)
    branch((.24,.55,0),(.26,.78,-.03),.12)
    branch((0,.22,.015),(-.29,.39,.02),.12)
    branch((-.29,.39,.02),(-.31,.62,.05),.119)
    branch((.02,.61,.05),(.04,.78,.225),.109)
def kelp(x,y,z,h,col=sea):
    for j in (-1,0,1):
        ball(col,x+j*.178*h,y+.4*h-.043*h*abs(j),z+.066*h*sin(j),.28*h,h*(1-.19*abs(j)),.095*h,rz=-j*.43)
def nautical(x,y,z,w,c=clay):
    rim(ivory,x,y,z,w,w,w*.73,'wheel')
    for j in range(4):
        a=.7854+HALF*j
        box(c,x+sin(a)*w*.38,y+cos(a)*w*.38,z,.19*w,.262*w,.19*w,rz=-a)

# Sorter. A brass pigeon feeds the outgoing tray. The stamping piston and
# parcels move separately in the game, leaving the rail and safety guard here.
k.start('sorter',['Pigeon post',12.6,6.5,8.1,'clay'])
legs(0,.5,.25,5.45,2)
box(pine,0,1.12,.26,11.87,1.71,5.1)
box(gold,0,.62,.27,11.96,.13,5.16)
for i in range(-11,12):
    rounded(jade,i*.48,1.25,2.82,.27,.86,.112)
box(ivory,0,2.05,.26,12.18,.25,5.3)
for z in (1.08,2.42):
    box(wood,0,2.32,z,11.65,.32,.17)
    box(gold,0,2.47,z,11.67,.08,.16)
for i in range(-15,16):
    rod(dusk if i%2 else navy,i*.365,2.27,1.75,.35,1.29,rx=HALF)
for i in (-1,1):
    rounded(clay,i*4.8,2.94,-1.1,1.79,1.56,1.98,**finish)
    for n in (-1,0,1):box(brick,i*4.8,2.79+n*.25,-.084,1.14,.105,.064)
    for h,w,c in [(3.78,1.11,pine),(4,.92,gold),(4.14,.88,pine)]:
        rod(c,i*4.8,h,-1.14,w,.23)
    rod(gold,i*4.8,4.97,-1.14,.54,1.68)
    ball(gold,i*4.8,5.8,-1.14,.67)
    rod(gold,i*3.43,5.8,-1.14,.61,2.76,rz=HALF)
    for dx in (2.39,3.81,4.47):
        rod(wood,i*dx,5.8,-1.14,.786,.16,rz=HALF)
rounded(clay,0,4.02,-.49,6.31,4.1,3.56,**finish)
for x in (-2.63,2.63):
    box(gold,x,3.37,1.34,.18,2.1,.12)
    for y in (2.52,3.24,4.12):coin(ivory,x,y,1.43,.112,.09)
rounded(pine,0,3.31,.94,4.3,1.14,1.06)
rounded(midnight,0,3.18,1.39,3.86,.74,.33)
box(gold,0,3.6,1.82,4.08,.25,1.12)
box(jade,0,3.84,1.98,3.51,.27,.59)
for x in (-1.05,0,1.05):
    coin(honey,x,3.86,2.31,.18)
# Expressive pigeon crest.
ball(ivory,0,5.66,-.04,5.44,3.99,3.65)
for i in (-1,1):
    ball(pine,i*1.08,5.97,1.535,.5,.61,.26)
    ball(white,i*1.08-.07,6.09,1.668,.141)
    ball(pink,i*1.58,5.49,1.41,.57,.26,.216)
    for j in range(3):
        ball(sea if j%2 else jade,i*(2.4+.34*j),5.36+.18*j,.87,.48,1.52+.28*j,.7,rz=-i*(1.02-.21*j))
rounded(honey,0,5.32,1.79,1.41,.62,1.18)
box(brick,0,5.28,2.36,1.02,.11,.066)
letter(0,4.94,2.39,1.16)
rod(pine,0,7.29,-.12,3.63,.75,2.95)
rod(gold,0,7.12,-.12,3.71,.15,3.06)
ball(jade,0,7.67,-.12,3.9,.8,3.15)
rounded(pine,0,7.01,1.49,3.26,.18,1.22)
coin(honey,0,7.45,1.475,.65,.15)
letter(0,7.43,1.57,.5)
box(pine,0,1.27,2.94,5.48,.96,.17)
text('POST',butter,0,1.29,3.044,3.42,.62,.102)
for i in (-1,1):coin(gold,i*2.41,1.29,3.054,.16)
for x in (-3.26,-2.29):parcel(x,2.16,-1.55,.81)

k.start('pigeonholes',['Letter cubbies',6.35,2.38,4.99,'pine'])
legs(0,.38,0,2.58,.55,wood)
box(pine,0,2.49,0,6.22,4.61,1.79,**finish)
box(wood,0,2.2,.9,5.89,3.37,.14)
for j in range(4):
    for i in range(5):
        x=-2.35+1.17*i;y=.98+j*.84
        metal=(i+j*3)%4!=2
        box(jade if metal else cocoa,x,y,.96,1.107,.764,.136)
        if metal:
            box(gold,x,y,.996,.54,.29,.181)
            box(white,x,y,1.094,.39,.186,.028)
            for k0 in range(3):box(ink,x-.094+.095*k0,y,1.115,.042,.096 if k0%2==0 else .064,.018)
        else:letter(x,y,1.12,.88,ivory if i%2 else foam)
box(gold,0,4.056,.94,6.09,.084,.1)
text('LETTERS',ivory,0,4.42,.921,3.01,.47,.11)

k.start('pushcart',['Parcel cart',3.82,2.43,2.94,'ochre'])
for x in (-1.26,1.26):
    for z in (-.83,.83):wheel(x,.39,z,.39)
box(gold,0,.82,0,3.53,.32,2.17,**finish)
for z in (-.93,.93):
    rod(pine,-1.64,1.71,z,.166,1.77)
    ball(pine,-1.64,2.56,z,.187)
rod(wood,-1.64,2.56,0,.235,1.92,rx=HALF)
parcel(-.609,.99,.03,1.64,pine)
parcel(1,.99,-.21,1.28,scarlet)
parcel(-.39,2.14,.115,.86,teal)
letter(1.04,1.32,.65,.71)

# A brass research sub parked on its launch cradle. Three large arc windows,
# porcelain knobs, a little cable coil, whisker antenna and a striped tail.
k.start('nautilus',['Little Nautilus',11.4,6.46,6.4,'ochre'])
for x in (-3.1,2.2):
    box(wood,x,.21,0,.91,.42,5.19)
    for s in (-1,1):
        rounded(pine,x,.77,s*1.55,.84,1.42,1.19,rx=-s*.44)
        rod(gold,x,.42,s*2,.28,.23)
ball(gold,-.47,2.65,0,8.52,4.39,5.48,**finish)
# One continuous hull avoids a faceted seam between nested skins.
ball(pine,-.37,1.19,0,6.71,1.61,4.37)
for i in (-1,0,1):
    x=i*2.13-.48
    z=2.19 if i else 2.63
    w=1.841 if i else 2.23
    coin(wood,x,2.81,z,w,.57)
    coin(teal,x,2.81,z+.332,w*.94,.24)
    coin(lagoon,x-.041,3.007,z+.46,w*.74,.068)
    rim(pine,x,2.81,z+.42,w*1.04)
    rim(honey,x,2.81,z+.484,w*.894,d=w*.74,kind='hoop')
    for j in range(10):
        a=j*TAU/10
        ball(ivory,x+cos(a)*w*.45,2.81+sin(a)*w*.45,z+.536,.114)
    for q in (0,1):ball(white,x-.316+q*.249,3.21+.062*q,z+.522,.177 if q else .297,.12,.051,rz=.33)
# Propeller and ballast fins
ball(clay,3.34,3.45,-.13,1.91,2.91,.56,rz=.62)
ball(clay,3.31,1.91,-.08,1.63,2.3,.573,rz=-.68)
rod(ink,3.91,2.65,0,1.07,1.68,rz=HALF)
rod(gold,4.47,2.65,0,.71,1.29,rz=HALF)
ball(clay,5.018,2.65,0,.59)
for a in range(3):
    phi=a*TAU/3
    ball(dusk,4.96,2.65+cos(phi)*.63,sin(phi)*.63,.37,1.51,.57,rx=phi)
rod(pine,-1.03,4.9,-.07,2.66,.99,2.02)
rod(white,-1.03,5.31,-.07,2.81,.18,2.16)
for x in (-1.66,-1.01,-.36):
    rounded(lagoon,x,4.986,.88,.51,.41,.14)
rod(ink,-.971,5.875,-.07,.397,1.12)
ball(ink,-.97,6.434,-.07,.46)
rod(ink,-1.4,6.434,-.07,.41,.9,rz=HALF)
rod(clay,-1.86,6.434,-.07,.66,.24,rz=HALF)
rod(white,-2.01,6.434,-.07,.494,.068,rz=HALF)
for i in range(3):ball(pine,-4.31,2.028+.41*i,.884,.241)
box(pine,-.45,1.19,2.11,2.97,.503,.156)
text('TIDE  07',butter,-.45,1.19,2.204,2.38,.29)
for x,h in ((-4.61,.89),(3.76,.77)):
    for j in (-1,0,1):ball(0x708486,x+.38*j,.327,1.76-.16*abs(j),.83,h+j*.142,.7)
    coral(x,.531,1.61,1.44,pink if x<0 else rose)

k.start('gardenreef',['Coral nursery',5.89,3.46,3.12,'petrol'])
rounded(teal,0,.519,0,5.81,1.039,3.38,**finish)
box(gold,0,.228,0,5.88,.107,3.411)
rounded(white,0,1,0,5.88,.21,3.44)
rounded(lagoon,0,1.091,0,5.42,.091,3.09)
for i,x in enumerate((-2.08,-1,.12,.94,1.94)):
    ball(dusk if i%2 else blue,x,1.22,-.31,1.42,.87,1.67)
    if i%2:kelp(x,1.43,-.566,1.18+.24*i,sea if i==1 else lime)
    else:coral(x,1.32,-.38,1.611+.32*(i==2),[clay,pink,butter,clay,pink][i],-1 if i==4 else 1)
for i in range(9):
    ball([peach,plum,ivory][i%3],-2.13+i*.521,1.211,.708,.629,.31+.42*sin(i)**2,.686)

k.start('divingbell',['Diving helmet',2.53,2.34,2.65,'ochre'])
rod(wood,0,.227,0,2.33,.457,1.98)
rod(gold,0,.43,0,2.27,.127,1.94)
ball(gold,0,1.42,0,2.14,2.28,2.081,**finish)
for i in (-1,1):
    rod(cocoa,i*1.057,1.483,-.041,.863,.31,rz=HALF)
    rod(jade,i*1.244,1.483,-.041,.621,.13,rz=HALF)
coin(pine,0,1.434,.961,1.58,.264)
coin(blue,0,1.434,1.122,1.24,.12)
rim(oak,0,1.434,1.147,1.434)
for i in (-1,0,1):
    box(gold,i*.29,1.43,1.203,.051,1.24,.061)
    box(gold,0,1.43+i*.29,1.211,1.24,.061,.061)
rod(cocoa,0,2.49,0,.711,.28)
rim(gold,0,2.83,0,.65)

# Old light station with a real gallery, enclosed lantern room, and keeper's hut.
# It is compact enough to sit on a player-designed roof without clipping a ceiling.
k.start('lanternhouse',['North Light',12.55,8.1,11.61,'clay'])
for j in range(12):
    a=j*TAU/12
    xx=-.63+3.974*sin(a)
    zz=2.813*cos(a)
    ball([dusk,0x506473,0x6f827d][j%3],xx,.511,zz,2.71,1.14+.646*(j%2),2.161,ry=a)
rod(pine,-1.03,.447,0,7.89,.89,5.883)
rod(foam,-1.03,.914,0,7.51,.221,5.641)
X=-1.479
for i in range(5):
    w=4.66-i*.411
    part('funnel',ivory if i%2==0 else clay,X,1.551+i*1.18,-.57,w,1.277,w,rx=PI,finish=i%2==1)
    # Fill the tapered courses so the silhouette reads as a single tower.
    rod(ivory if i%2==0 else clay,X,1.516+i*1.18,-.57,w-.7,1.26,w-.7,finish=i%2==1)
    if i>0:
        z=-.57+w*.46
        coin(wood,X,1.647+i*1.18,z,.703,.231)
        coin(pine,X,1.647+i*1.18,z+.13,.503,.119)
        coin(lagoon,X-.071,1.737+i*1.18,z+.209,.314,.033)
rounded(wood,X,1.972,1.523,1.35,2.05,.634)
rounded(pine,X,1.987,1.85,1.157,1.856,.28)
for j in (-1,0,1):box(jade,X+j*.29,1.898,2.014,.185,1.61,.113)
ball(gold,X+.411,1.91,2.114,.168)
for j in range(4):box(0x869b91,X,.918-.232*j,2.196+.46*j,1.981,.252,.681)
rod(ink,X,6.91,-.57,4.113,.393)
rod(gold,X,7.047,-.57,4.184,.139)
ring(ink,X,8.037,-.57,4.181,2.38,4.181)
for i in range(18):
    a=i*TAU/18
    rod(pine,X+1.871*sin(a),7.574,-.57+1.871*cos(a),.074,1.01)
rod(pine,X,7.342,-.57,2.447,.467)
rod(gold,X,7.579,-.57,2.544,.133)
for i in range(6):
    a=(i+.5)*TAU/6
    rod(ink,X+1.121*sin(a),8.474,-.57+1.121*cos(a),.123,1.829)
rod(butter,X,8.468,-.57,1.01,1.794)
for i in range(7):
    rod(sun if i%2 else honey,X,7.709+i*.222,-.57,1.734-.096*abs(3-i),.203)
rod(ink,X,9.461,-.57,2.86,.184)
part('shade',clay,X,10.133,-.57,3.49,1.3,3.49,**finish)
part('finial',gold,X,10.941,-.57,.567,1.063)
rod(ink,X,11.592,-.57,.088,1.031)
ball(honey,X,12.176,-.57,.271)
box(clay,X+.584,11.848,-.57,1.134,.51,.086)
box(ivory,X+.439,11.848,-.524,.169,.49,.041)
# Watchman's cottage
rounded(ivory,3.101,1.861,-.421,4.121,3.54,3.662)
for side in (-1,1):
    box(pine,3.11+side*1.194,4.153,-.423,2.983,.31,4.399+.013*side,rz=-side*.54)
    for j in range(10):box(jade,3.11+side*1.236,4.294,-2.368+j*.43,2.806,.223,.136,rz=-side*.54)
    for j in range(2):
        xx=3.08+side*1.181
        box(oak,xx,2.294,1.421,.976,1.241,.133)
        box(butter,xx,2.294,1.509,.829,1.084,.057)
        box(wood,xx,2.294,1.561,.086,1.119,.044)
        box(wood,xx,2.294,1.577,.924,.073,.049)
        break
for j in range(6):
    box(ivory,3.111,3.59+j*.225,-.41,4.121-j*.64,.263,3.633)
box(pine,3.1,1.371,1.523,.861,2.14,.174)
box(wood,4.356,4.781,-1.484,.667,1.646,.679)
box(clay,4.356,5.624,-1.484,.821,.241,.821)
nautical(4.23,1.067,1.856,1.39)
for j in range(3):
    xx=1.445+1.396*j
    ball(0x607772,xx,.43,2.015,2.063,.998,1.418)
    kelp(xx,.691,2.15,.91,0x739b64)

k.start('signal',['Signal flags',6.46,2.24,4.92,'pine'])
for s in (-1,1):
    rod(wood,s*2.761,.151,0,.812,.3)
    rod(pine,s*2.761,2.511,0,.181,4.741,**finish)
    ball(gold,s*2.761,4.977,0,.391)
    ball(ivory,s*2.761,.518,0,.451)
for n in range(2):
    for i in range(7):
        xx=-2.41+i*.802
        yy=3.992-n*1.652+.66*(xx/2.76)**2
        yy0=3.992-n*1.652+.66*((xx-.406)/2.76)**2
        yy1=3.992-n*1.652+.66*((xx+.406)/2.76)**2
        line(cocoa,(xx-.406,yy0,0),(xx+.406,yy1,0),.05)
        color=[blue,honey,clay,white,teal,sea,ink][(i+2*n)%7]
        box(color,xx,yy-.548,.012,.674,.957,.081)
        if (i+n)%3==0:box(ivory,xx,yy-.548,.061,.217,.94,.029)
        if (i+n)%3==1:coin(ink,xx,yy-.548,.061,.397,.041)
        if (i+n)%3==2:box(gold,xx,yy-.548,.061,.646,.319,.023)
nautical(-2.751,1.342,.341,1.732)

k.start('sail',['Paper regatta',5.75,2.94,4.21,'petrol'])
legs(0,.39,0,1.84,.85)
box(wood,0,.49,0,5.41,.372,2.514)
rounded(blue,0,.786,0,5.483,.524,2.594,**finish)
rounded(lagoon,0,1.071,0,5.17,.15,2.364)
for j in (-1,0,1):
    x=j*1.523;z=.342*cos(2*j);h=1.78+.83*(j==0)
    ball(clay if j else pine,x,1.241,z,1.53,.622,.673)
    box(ivory,x,1.402,z,1.38,.127,.642)
    rod(wood,x,1.47+h*.5,z,.069,h)
    # Overlapping stepped battens give the miniature sails a stitched edge.
    for i in range(12):
        w=.58*(1.068-i/12)
        box(ivory,x-w*.5-.053,1.619+i*h*.068,z,w,.076*h,.091)
        if i<9:box([honey,peach,pink][j+1],x+w*.423+.041,1.619+i*h*.061,z,w*.819,.073*h,.106)
    box(scarlet,x+.227,1.453+h,z,.426,.22,.063)
    for i in range(3):ball(white,x-.411+.351*i,1.142,z+.426+.079*i,.094+i*.05)

# An open-front tram. Visible passenger, hinged gates in Kotlin, padded seats.
k.start('skycar')
rounded(pine,0,.087,0,5.768,.455,3.896)
box(clay,0,.806,0,5.646,1.37,3.842)
box(wood,0,1.51,0,5.41,.192,3.521)
box(ivory,0,1.488,1.881,5.657,.207,.192)
box(gold,0,.596,1.935,5.469,.102,.087)
for side in (-1,1):
    for z in (-1.522,1.522):
        rounded(clay,side*2.628,2.726,z,.381,3.176,.443)
        box(butter,side*2.511,2.806,z,.073,2.907,.224)
    rounded(teal,side*1.91,1.825,-.123,1.128,.582,2.639)
    rounded(jade,side*2.22,2.119,.014,.376,1.324,2.26)
    for j in (-1,1):coin(honey,side*(2.09+.35*j),.98,1.933,.266)
# Clear center gate. The sliding glass is articulated by the renderer.
for i in (-1,1):
    box(jade,1.67*i,2.873,-1.791,1.72,2.82,.18)
    rounded(foam,i*1.59,2.98,-1.668,1.416,1.981,.143)
    box(ivory,i*1.59,3.853,-1.573,1.035,.082,.059)
rounded(white,0,4.332,0,5.893,.351,4.007)
rounded(clay,0,4.612,0,5.731,.425,3.854)
box(gold,0,4.893,0,2.51,.21,2.078)
for x in (-.891,.891):
    line(ink,(x,4.88,0),(x*.53,6.295,0),.194)
    wheel(x*.51,6.296,.022,.397)
box(ink,0,6.11,.26,1.997,.21,.196)
box(pine,0,.991,1.994,2.631,.604,.127)
text('LINE 01',white,0,1.008,2.083,2.119,.372)
for z in (-1.413,1.413):
    for x in (-1.998,1.998):rod(ink,x,-.197,z,.381,.242)

# Shared station fixtures and discoveries.
k.start('depotclock')
clock(0,0,0,1.81)
for i in (-1,1):
    for j in range(3):rounded(gold,2.53*i,-.444+j*.418,-.11,1.676+j*.617,.274,.222)
k.start('dock')
for i in (-1,1):
    box(pine,i*3.541,3.581,-2.497,.404,7.161,.581)
    box(gold,i*3.541,6.962,-2.497,.536,.81,.71)
    line(gold,(i*3.444,4.994,-2.491),(i*1.766,6.822,-2.491),.19)
    ball(butter,i*3.551,7.544,-2.484,.517)
box(pine,0,6.961,-2.527,7.6,.549,.684)
rounded(clay,0,6.947,-2.105,4.62,1.01,.284)
text('LANTERN',ivory,0,6.924,-1.943,3.708,.523,.123)
for i in range(-7,8):
    box(wood if i%2 else oak,i*.523,-.176,0,.512,.291,5.78)
for z in (-2.741,2.741):
    box(pine,0,-.457,z,7.916,.482,.31)
    box(gold,0,-.114,z,7.947,.101,.354)
for i in (-1,1):
    for z in (-2.181,2.181):
        box(pine,i*3.484,-1.043,z,.36,1.111,.45)
        line(gold,(i*3.481,-1.447,z),(i*1.911,-.361,z),.14)
k.start('porthole')
rim(gold,0,0,0,3.58)
rim(pine,0,0,.014,3.21)
coin(blue,0,0,-.113,3.12,.277)
coin(lagoon,.06,.117,.043,2.686,.151)
for j in range(12):
    a=j*TAU/12
    ball(ivory,1.534*cos(a),1.534*sin(a),.264,.137)
ball(foam,-.477,.73,.167,1.009,.224,.1,rz=.45)
k.start('departure')
box(ink,0,0,0,10.211,2.22,.493)
box(gold,0,1.038,.235,10.099,.096,.19)
box(gold,0,-1.038,.235,10.099,.096,.19)
for j,line0 in enumerate(['1   HQ    ON TIME','2   BAY   ON TIME']):
    for i,c in enumerate(line0):
        x=-4.473+i*.558
        box(dusk,x,.402-j*.819,.249,.512,.729,.121)
        if c!=' ':text(c,honey if i<8 else foam,x,.408-j*.819,.337,.341,.434,.072)
        box(ink,x,.396-j*.819,.353,.506,.024,.135)
k.start('stationname')
box(pine,0,0,0,13.52,1.69,.35)
text("LANTERN  HOUSE",ivory,0,.028,.195,11.351,.89,.11)
k.start('tidesign')
box(navy,0,0,0,9.12,1.49,.35)
text("TIDE  LAB",butter,0,.028,.195,7.321,.813,.11)

k.save()
k.proofs()
