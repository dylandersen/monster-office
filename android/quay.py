"""Street miniatures for the old harbor. Run in background Blender only."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import Kit,PI,TAU,HALF
from math import sin,cos

k=Kit("quay")
box=k.box
soft=k.round
ball=k.ball
rod=k.rod
ring=k.ring
part=k.part
line=k.line
text=k.label
leaf=0x79a568
pine=0x1b5252
moss=0x337561
jade=0x448d76
mint=0x68c9b1
glass=0x95ded4
cream=0xffedc9
white=0xfff9e3
wheat=0xe9b670
gold=0xe6a348
honey=0xffcc5a
bell=0xffed93
clay=0xd55742
brick=0x9b493e
rust=0xb4523b
navy=0x263c51
gray=0x83918b
blue=0x2e7483
ink=0x243334
charcoal=0x273842
wood=0x8c553d
rose=0xe58578

def coin(c,x,y,z,w,d=.09):
    rod(c,x,y,z,w,d,w,rx=HALF)
def envelope(x,y,z,w,sides=(1,)):
    box(cream,x,y,z,1.23*w,.887*w,.102*w)
    for facing in sides:
        for s in [-1,1]:
            line(brick,(x,y-.14*w,z+.067*w*facing),(x+.559*s*w,y+.349*w,z+.067*w*facing),.067*w)
        coin(clay,x,y-.122*w,z+.107*w*facing,.227*w,.067*w)
def hub(x,y,z,w,s):
    coin(ink,x,y,z,w,.54*w)
    coin(cream,x,y,z+.252*w*s,.73*w,.126*w)
    coin(pine,x,y,z+.333*w*s,.482*w,.058*w)
    coin(honey,x,y,z+.373*w*s,.238*w,.067*w)

# Low, round electric postal van, driver side on the quay.
k.start('van')
soft(pine,0,.664,0,6.7,.81,2.739)
soft(clay,-.882,1.914,0,4.314,2.951,2.936)
soft(clay,1.806,1.69,0,2.676,2.59,2.82)
soft(cream,-.85,3.381,0,4.281,.37,2.911)
soft(cream,2.011,3.031,0,2.193,.266,2.812)
soft(ink,2.335,2.241,0,1.903,1.219,2.835)
soft(glass,2.403,2.249,0,1.829,1.042,2.894)
for s in [-1,1]:
    box(honey,-.656,2.963,s*1.426,4.165,.177,.083)
    soft(pine,-.764,2.019,s*1.482,2.717,1.361,.181)
    envelope(-.781,2.028,s*1.581,.937,(s,))
    box(clay,3.129,2.26,s*1.344,.237,1.471,.299)
    box(cream,1.91,1.351,s*1.423,.491,.138,.099)
    box(cream,2.699,2.263,s*1.426,.113,1.155,.091)
    for x in [-2.06,2.126]:hub(x,.731,s*1.259,1.452,s)
    soft(clay,3.16,1.221,s*.74,.366,.864,1.163)
    rod(bell,3.393,1.37,s*.933,.455,.22,rz=HALF)
    rod(gold,3.389,1.061,s*1.151,.16,.159,rz=HALF)
    box(cream,.664,1.402,s*1.402,.089,1.544,.152)
box(clay,3.141,1.263,0,.479,.626,1.091)
for z in [-.36,0,.36]:
    box(pine,3.404,1.254,z,.106,.383,.151)
for s in [-1,1]:
    box(cream,3.27*s,.732,0,.332,.293,3.019)
    soft(cream,-2.978,1.97,s*.666,.173,2.359,1.243)
    box(blue,-3.098,2.422,s*.665,.143,.788,1.009)
    box(gold,-3.085,1.59,s*.243,.177,.229,.111)
    box(ink,-.606,3.67,s*.838,3.11,.213,.109)
for x in [-1.74,-.53,.62]:box(wood,x,3.602,0,.195,.203,2.276)
box(wheat,-.976,4.036,0,1.768,.723,1.599)
box(cream,-.976,4.041,0,.237,.753,1.64)
box(cream,-.976,4.051,0,1.777,.762,.177)
rod(pine,2.381,3.228,0,.689,.21)
ball(honey,2.381,3.483,0,.672,.615,.672)

# Vintage postal launch. Its skipper and cargo hide in the pilot house.
k.start('launch')
soft(brick,0,.438,0,9.869,.89,3.214)
soft(pine,0,.827,0,10.769,1.04,3.632)
soft(white,0,1.329,0,10.775,.22,3.641)
soft(0xd4a66e,0,1.472,0,10.31,.139,3.333)
box(cream,1.255,2.232,0,4.838,1.61,2.768)
soft(blue,1.263,3.349,0,4.725,1.15,2.786)
soft(clay,1.27,3.937,0,5.219,.341,3.172)
for s in [-1,1]:
    for x in [-.484,.667,1.818,2.969]:
        box(glass,x,3.344,s*1.397,1.003,.858,.079)
        box(cream,x-.354,3.568,s*1.439,.121,.291,.048,rz=.373)
        coin(pine,x,2.191,s*1.402,.682,.146)
        coin(honey,x,2.191,s*1.492,.534,.077)
        coin(blue,x,2.191,s*1.54,.412,.087)
    for t in [-1,1]:
        for x in [-3.731,4.085]:
            box(ink,x+t*.31,1.461,s*1.373,.097,.67,.079)
            line(ink,(x+t*.31,1.768,s*1.37),(x+t*.162,1.251,s*1.848),.077)
        ring(ink,t*3.944,1.103,s*1.851,1.043,2.534,1.043,rx=HALF)
    box(ink,1.263,2.785,s*1.419,4.845,.119,.097)
    box(glass,3.621,3.36,s*.61,.092,.824,1.068)
    rod(ink,4.596,1.887,s*1.184,.149,.764)
    ball(gold,4.596,2.28,s*1.184,.265)
    box(wood,-3.35,1.889,s*.76,1.812,.738,1.329)
    box(cream,-3.35,1.889,s*.76,.142,.801,1.37)
rod(pine,-1.758,3.24,0,.92,3.572)
rod(clay,-1.758,4.604,0,1.034,.802)
rod(pine,-1.758,5.012,0,1.092,.194)
rod(gold,2.69,4.984,0,.126,1.974)
ball(honey,2.69,5.999,0,.261)
box(clay,2.169,5.589,0,1.042,.419,.083)
envelope(.36,4.601,0,1.353,(-1,1))

# Curved awning, chest-height counter and stack of books for the quayside shop.
k.start('bookstall')
for s in [-1,1]:
    for z in [-1.469,1.469]:box(wood,s*2.787,2.368,z,.211,4.736,.22)
box(pine,0,1.142,0,5.85,2.284,3.177)
box(wood,0,2.297,0,6.127,.23,3.515)
for n in range(-7,8):
    box(jade,n*.37,1.182,1.617,.213,1.799,.139)
soft(cream,0,1.233,1.758,3.762,1.206,.168)
text("BOOKS",pine,0,1.233,1.841,2.859,.562,.112)
for n in range(-5,6):
    c=clay if n%2 else cream
    box(c,n*.599,5.036,-.13,.61,.239,4.938,rx=.191)
    soft(c,n*.599,4.372,2.259,.606,.754,.222)
for n in range(-6,7):
    c=[rose,blue,wood,honey,pine][n%5]
    h=.66+.27*math.cos(n*1.517)
    box(c,n*.348,2.413+h*.5,-.685,.334,h,.716)
    box(cream,n*.348,2.567,-.316,.336,.106,.036)
for x in [-1.665,0,1.665]:
    for i in range(3):
        y=2.479+i*.156
        box([clay,pine,gold][i],x,y,.634,1.338,.14,.826)
        box(cream,x,y,.674,1.29,.085,.812)
for s in [-1,1]:
    rod(gold,s*2.584,4.021,1.271,.086,1.099)
    ball(honey,s*2.58,3.398,1.271,.492,.607,.492)

# Two street signs are mounted on the front of the masonry entrance halls.
for name,label in [('headsign','MONSTER  OFFICE'),('portname','LANTERN  HOUSE')]:
    k.start(name)
    box(gold,0,0,0,16.35,2.316,.338)
    box(pine,0,0,.142,16.08,2.148,.284)
    text(label,cream,0,0,.267,13.899,1.003,.168)
    for s in [-1,1]:
        for y in [-.564,0,.564]:coin(honey,s*7.539,y,.305,.173)

# Boulevard lighting and post boxes.
k.start('mailbox')
rod(ink,0,.169,0,1.702,.326)
rod(clay,0,1.712,0,1.42,2.903)
rod(brick,0,.652,0,1.429,.579)
rod(ink,0,.919,0,1.481,.107)
rod(honey,0,2.945,0,1.49,.116)
rod(clay,0,3.121,0,1.73,.24)
ball(clay,0,3.191,0,1.503,.65,1.503)
soft(ink,0,2.506,.681,1.098,.327,.171)
box(gold,0,2.677,.738,1.198,.106,.229)
envelope(0,1.729,.698,.591)
k.start('boulevard')
for y,d,h in [(.218,1.31,.436),(.764,.857,1.041),(1.254,.914,.22),(3.474,.374,4.836),(5.283,.711,.461)]:
    rod(pine,0,y,0,d,h)
for y in [.534,1.146,5.336]:rod(gold,0,y,0,.921,.127)
for s in [-1,1]:
    line(pine,(0,4.991,0),(s*1.037,6.291,0),.211)
    line(pine,(0,5.774,0),(s*1.286,6.307,0),.239)
    rod(gold,s*1.227,6.289,0,.617,.356)
    ball(bell,s*1.227,6.895,0,1.109,1.183,1.109)
    rod(pine,s*1.227,7.394,0,.891,.141)
    ball(gold,s*1.227,7.584,0,.276)
k.save()
k.proofs()
