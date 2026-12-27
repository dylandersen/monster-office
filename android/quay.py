"""The studio and Lantern House waterfront miniatures.

Run outline.py once to build letter outlines. Rebuild in this directory with
blender -b --factory-startup --python-exit-code 1 -P quay.py
Append -- --renders --only launch van (or other model keys) for turnarounds.
All assembled positions and the two building cutaways live in shore.mjs.
"""
import sys
from pathlib import Path
from math import sin, cos
sys.path.insert(0, str(Path(__file__).resolve().parent))
from atelier import Kit, PI, TAU, HALF, bpy, bmesh

import puddlebus
from grove import grow
from promenade import promenade
from shopfronts import shops

k = Kit('quay')
grow(k)
promenade(k)
shops(k)
box, soft, ball, rod, ring, part, line, text = k.box, k.round, k.ball, k.rod, k.ring, k.part, k.line, k.label
pine, jade, glass = 0x164948, 0x348676, 0x8ed1d0
cream, white, sand, gold, honey, bell = 0xffedc9, 0xfff9e3, 0xe6b880, 0xe6a348, 0xffcc5a, 0xffed93
clay, brick = 0xe0523b, 0x993d34
navy, teal, blue, ink, wood = 0x253c59, 0x186476, 0x3687a1, 0x1c333c, 0x8c553d
oak, lagoon, foam = 0xc98248, 0x3ba6ae, 0xb5ebd9
sides = (-1, 1)


def coin(c, x, y, z, w, d=.09):
    rod(c, x, y, z, w, d, w, rx=HALF)


def rim(c, x, y, z, diameter, depth=None, shape='ring'):
    part(shape, c, x, y, z, diameter, depth or diameter, diameter, rx=HALF)


def casting(name, points, bevel=.037):
    """Extrude a face in the XY plane; ease the rim but leave the face flat."""
    n = len(points)
    vertices = [(x, d, y) for d in (-.5, .5) for x, y in points]
    faces = [tuple(range(n)), tuple(range(n, 2*n))]
    faces += [(i, (i+1)%n, n+(i+1)%n, n+i) for i in range(n)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00005)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    for face in mesh.polygons:
        face.use_smooth = abs(face.normal.y) < .999
    k._put(name, bpy.data.objects.new(name, mesh), False)


# D-pad and candy buttons are also the brass motif above the studio doors.
casting('joypad', [(-.51,-.16),(-.413,.164),(-.323,.241),(-.204,.241),
                   (-.151,.214),(.151,.214),(.204,.241),(.323,.241),(.413,.164),
                   (.51,-.16),(.474,-.23),(.386,-.261),(.232,-.101),(-.232,-.101),
                   (-.386,-.261),(-.474,-.23)], .019)


def controller(x, y, z, w, side=1):
    part('joypad', cream, x, y, z, w, w, .084*w)
    z += side*.048*w
    for a,b in [(.194,.061),(.061,.194)]:
        box(navy, x-side*.259*w, y+.036*w, z, a*w,b*w,.029*w)
    for dx,dy,c in [(.218,.003,clay),(.331,.077,jade)]:
        coin(c,x+side*dx*w,y+dy*w,z,.092*w,.034*w)


# A mobile game demo van. Both sides carry the same readable badge.
k.start('van')
soft(ink, 0,.69,0,6.61,.78,2.72)
soft(clay,-.882,1.914,0,4.314,2.951,2.936)
soft(clay,1.806,1.69,0,2.676,2.59,2.82)
soft(cream,-.85,3.381,0,4.281,.37,2.911)
soft(cream,2.011,3.031,0,2.193,.266,2.812)
soft(ink,2.335,2.241,0,1.903,1.219,2.835)
soft(glass,2.403,2.249,0,1.829,1.042,2.894)
for s in sides:
    box(honey,-.656,2.963,s*1.426,4.165,.177,.083)
    soft(pine,-.824,2.12,s*1.482,3.03,1.487,.181)
    controller(-.825,2.14,s*1.598,2.22,s)
    for x in [-2.06,2.126]:
        z=s*1.32
        coin(ink,x,.731,z,1.452,.65)
        coin(cream,x,.731,z+s*.309,1.043,.127)
        coin(pine,x,.731,z+s*.385,.81,.091)
        coin(honey,x,.731,z+s*.432,.426,.082)
    box(clay,3.129,2.26,s*1.344,.237,1.471,.299)
    box(cream,1.91,1.546,s*1.427,.421,.126,.099)
    box(cream,2.699,2.263,s*1.426,.113,1.155,.091)
    box(ink,2.985,2.162,s*1.539,.122,.121,.508)
    soft(pine,3.026,2.267,s*1.789,.182,.432,.29)
    soft(clay,3.16,1.221,s*.74,.366,.864,1.163)
    rod(bell,3.393,1.37,s*.933,.455,.22,rz=HALF)
    rod(gold,3.389,1.061,s*1.151,.16,.159,rz=HALF)
    box(cream,.664,1.402,s*1.402,.089,1.544,.152)
    box(cream,3.27*s,.732,0,.332,.293,3.019)
    soft(cream,-2.978,1.97,s*.666,.173,2.359,1.243)
    box(blue,-3.098,2.422,s*.665,.143,.788,1.009)
    box(gold,-3.085,1.59,s*.243,.177,.229,.111)
    box(ink,-.606,3.67,s*.838,3.11,.213,.109)
box(clay,3.141,1.263,0,.479,.626,1.091)
for z in [-.36,0,.36]:
    box(pine,3.404,1.254,z,.106,.383,.151)
# Travel case with clipped corners, handles and two brass latches.
for x in [-1.74,-.53,.62]:
    box(wood,x,3.602,0,.195,.203,2.276)
soft(gold,-.812,4.019,0,2.179,.725,1.483)
box(pine,-.812,4.056,0,2.196,.114,1.518)
for s in sides:
    for x in (-1.597,-.027):
        box(cream,x,4.049,s*.77,.148,.296,.077)
    soft(ink,-.81,3.927,s*.772,.603,.115,.127)
rod(pine,2.381,3.228,0,.689,.21)
ball(honey,2.381,3.483,0,.672,.615,.672)


# A ferry with flared gunwales, a swept bow and a rounded transom. Each
# sheer line follows the same hull contour, including the white boot stripe.
def hull():
    verts, faces = [], []
    n = 56
    for row,(r,h) in enumerate([(.773,-.5),(.872,-.446),(.997,.365),(1,.46),(.983,.5)]):
        for j in range(n):
            t=j*TAU/n
            u=cos(t)
            x=(1 if u>=0 else -1)*abs(u)**.72
            z=sin(t)*(1+.47*u*u-.38*u)
            verts.append((.5*r*x, -.478*r*z, h+.057*max(0,x)**4))
            if row:
                a=(row-1)*n+j; b=(row-1)*n+(j+1)%n
                faces.append((a,a+n,b+n,b))
    faces.extend([tuple(range(n)),tuple(reversed(range(4*n,5*n)))])
    mesh=bpy.data.meshes.new('ferry')
    mesh.from_pydata(verts,[],faces)
    k._put('ferry',bpy.data.objects.new('ferry',mesh))


hull()
k.start('launch')
part('ferry',brick,0,.469,0,10.41,1.16,3.427)
part('ferry',navy,0,.946,0,10.868,1.041,3.633)
part('ferry',white,0,1.415,0,10.891,.254,3.662)
part('ferry',sand,0,1.565,0,10.387,.147,3.383)
soft(cream,.69,2.318,0,4.838,1.61,2.768)
soft(teal,.711,3.349,0,4.826,1.15,2.786)
soft(clay,.71,3.937,0,5.291,.341,3.225)
for s in sides:
    for x in [-1.044,.107,1.258,2.409]:
        box(glass,x,3.344,s*1.397,1.003,.858,.079)
        box(cream,x-.354,3.568,s*1.439,.121,.291,.048,rz=-.373)
        coin(pine,x,2.217,s*1.4,.696,.146)
        coin(honey,x,2.217,s*1.492,.545,.077)
        coin(blue,x,2.217,s*1.54,.412,.087)
    for x,z in [(-3.731,1.884),(3.266,1.451)]:
        for t in sides:
            line(wood,(x+t*.31,1.69,s*(z-.478)),(x+t*.162,1.266,s*z),.079)
        rim(ink,x,1.137,s*z,.895,1.36,'wheel')
    box(ink,.691,2.816,s*1.414,4.845,.119,.097)
    box(glass,3.105,3.36,s*.61,.1,.824,1.068)
    rod(ink,3.862,1.945,s*.61,.149,.744)
    ball(gold,3.862,2.313,s*.61,.265)
    # Slatted passenger benches on the stern.
    for i in range(3):
        box(oak,-3.443,1.948,s*(.709+.241*i),1.753,.147,.218)
    box(pine,-3.442,1.774,s*.969,1.297,.345,.719)
    box(oak,-3.444,2.264,s*1.303,1.76,.558,.146,rx=s*.141)
rod(pine,-2.128,3.242,0,.882,3.52)
rod(clay,-2.128,4.604,0,.974,.802)
rod(pine,-2.128,5.012,0,1.036,.194)
rod(gold,1.937,4.984,0,.126,1.974)
ball(honey,1.937,5.999,0,.261)
casting('burgee',[(-.5,.29),(.51,.29),(.51,-.29),(-.5,-.29),(-.23,0)])
part('burgee',clay,1.416,5.589,0,1.042,1,.083)
box(cream,1.622,5.59,0,.168,.592,.112)
# The deck buoy is held on a bracket rather than floating above the roof.
box(teal,-.354,4.112,0,.721,.212,.42)
rim(clay,-.354,4.783,0,1.335,1.486,'wheel')
for i in range(4):
    a=i*HALF
    box(cream,-.354+.511*cos(a),4.783+.511*sin(a),0,.338,.221,.375,rz=a)

# Entrance marquees sit clear of both the glazing and the first floor.
for name,label in [('headsign','MONSTER  OFFICE'),('portname','LANTERN  HOUSE')]:
    port=name=='portname'
    k.start(name)
    soft(gold,0,0,0,16.35,2.173,.436)
    soft(teal if port else pine,0,0,.169,16.079,1.956,.329)
    text(label,cream,0,0,.351,12.044,.926,.136)
    for s in sides:
        if port:
            # Four-point compass roses.
            for a in [0,HALF]:
                ball(honey,s*7.076,0,.386,.29,1.051,.195,rz=a)
            coin(white,s*7.076,0,.475,.251)
        else:
            controller(s*7.035,0,.365,1.146)

k.start('boulevard')
for y,d,h in [(.218,1.31,.436),(.764,.857,1.041),(1.254,.914,.22),(3.474,.374,4.836),(5.283,.711,.461)]:
    rod(pine,0,y,0,d,h)
for y in [.534,1.146,5.336]:
    rod(gold,0,y,0,.921,.127)
for s in sides:
    line(pine,(0,4.991,0),(s*1.037,6.291,0),.211)
    line(pine,(0,5.774,0),(s*1.286,6.307,0),.239)
    rod(gold,s*1.227,6.289,0,.617,.356)
    ball(bell,s*1.227,6.895,0,1.109,1.183,1.109)
    rod(pine,s*1.227,7.394,0,.891,.141)
    ball(gold,s*1.227,7.584,0,.276)

# One arched casting, repeated as nested stone, inset enamel and glass.
# The half-ellipse has a flat baseline so no mullion runs past its sill.
k.start('studioBay')
for c,z,w,h,d in [(sand,.041,4.866,3.382,.233),(pine,.188,4.528,3.083,.185),
                  (0x508f96,.315,4.121,2.725,.136)]:
    part('fanlight',c,0,0,z,w,h,d)
# A brass fan over two divided panes. The small panes reflect the sky.
box(pine,0,.465,.397,4.244,.165,.158)
for s in sides:
    box(pine,s*.784,-.458,.405,.146,1.869,.144)
    line(gold,(s*.092,.516,.427),(s*1.176,1.222,.427),.093)
    box(0x83c5c1,s*1.461,.105,.388,.951,.421,.048)
    box(cream,s*1.753,.092,.426,.139,.354,.054,rz=-.39)
box(sand,0,-1.686,.282,5.077,.246,.906)
box(wood,0,-1.867,.126,4.622,.168,.623)

# Lantern House seawall windows: polished porthole with a louver on each
# side. The sill doubles as the drip ledge beneath the circular frame.
k.start('portBay')
for s in sides:
    box(teal,s*2.044,0,.078,.716,2.441,.201)
    for j in range(-2,3):
        part('batten',jade,s*2.044,j*.433,.197,.622,.301,.18,rx=-.28)
for c,z,r,d in [(navy,.062,3.698,.243),(cream,.205,3.463,.196),
                (gold,.321,3.092,.145),(teal,.42,2.863,.113),(lagoon,.488,2.594,.076)]:
    coin(c,0,0,z,r,d)
for i in range(8):
    a=(i+.5)*PI/4
    part('pier-pin',gold,1.624*cos(a),1.624*sin(a),.325,.137,.079,.137,rx=HALF)
# Two short glints sit above a darker reflection.
part('pier-pip',foam,-.472,.716,.525,1.055,.238,.064,rz=.537)
part('pier-pip',white,.216,.892,.526,.262,.133,.067,rz=-.19)
part('pier-pip',teal,.287,-.853,.527,1.115,.208,.071,rz=.29)
box(cream,0,-1.857,.238,4.782,.226,.873)
for s in sides:
    box(teal,s*1.823,-2.021,.19,.354,.254,.434)

# The lamps have different silhouettes so each bank can be recognised even
# beside the bridge. Three glazed panels frame the observation deck lantern.
k.start('quaylight')
for c,y,w,h in [(navy,.152,1.166,.304),(teal,.692,.873,.823),(gold,1.134,.895,.185),
                (teal,2.822,.383,3.365),(gold,4.314,.58,.243),(navy,4.54,1.445,.23)]:
    rod(c,0,y,0,w,h)
part('funnel',bell,0,5.322,0,1.451,1.443,1.451)
for i in range(6):
    a=i*TAU/6
    line(teal,(.51*sin(a),4.58,.51*cos(a)),(.741*sin(a),6.04,.741*cos(a)),.092)
rod(teal,0,6.021,0,1.64,.175)
part('shade',clay,0,6.431,0,1.862,.724,1.862)
ball(gold,0,6.843,0,.384)
# Low courtyard sconces flanking the stair to the leisure club.
k.start('sconce')
box(navy,0,.041,0,.373,1.452,.156)
box(gold,0,.719,.321,.179,.137,.838)
rod(gold,0,.558,.662,.461,.287)
part('vase',bell,0,-.012,.662,.821,1.017,.821,rx=PI)
rod(teal,0,-.532,.662,.595,.149)



# A sheltered stop on the studio jetty. Back-lit timetable and alternating
# roof seams are big enough to survive the low camera angle in campus view.
k.start('ferryStop')
for s in sides:
    for z in [-1.309,1.195]:
        x=s*2.385
        box(pine,x,2.26,z,.213,4.52,.195)
        box(gold,x,.328,z,.324,.656,.331)
        line(pine,(x,3.258,z),(x-s*.745,4.168,z),.149)
        box(wood,x,4.104,0,.393,.297,3.422)
box(cream,0,2.254,-1.278,4.814,3.913,.166)
for i in range(-4,5):
    part('batten',sand if i%3 else oak,.485*i,1.082,-1.156,.456,1.555,.128)
soft(pine,0,2.937,-1.14,3.24,1.784,.213)
for i in range(3):
    color=bell if i==0 else cream
    part('batten',color,-.44,3.349-i*.425,-1.026,1.753-.195*i,.131,.073)
    part('batten',color,.927,3.349-i*.425,-1.026,.62,.131,.073)
for s in sides:
    box(teal,1.491*s,.493,-.463,.294,.986,1.2)
for i in range(3):
    box(oak,0,1.006,-.917+i*.413,4.231,.181,.39)
for s in sides:
    box(pine,0,4.556,s*.954,5.922,.276,2.167,rx=s*.361)
    for i in range(-4,5):
        part('batten',jade,.662*i,4.677,s*.987,.083,.135,2.129,rx=s*.361)
rod(gold,0,4.995,0,.236,6.106,rz=HALF)
soft(cream,0,4.103,1.955,4.821,1.178,.266)
text('FERRY',teal,0,4.137,2.106,3.047,.577,.078)
for s in sides:
    coin(gold,s*1.964,4.103,2.091,.235,.092)

# Brass face and scroll bracket for the studio clock on the waterfront.
k.start('clock')
for c,y,w,h in [(pine,.18,1.66,.36),(wood,.813,.893,1.124),(gold,1.375,1.074,.192),
                (pine,2.799,.506,2.869),(gold,4.117,.694,.266)]:
    rod(c,0,y,0,w,h)
for s in sides:
    line(pine,(0,3.218,0),(s*1.283,4.605,0),.172)
    line(pine,(0,3.986,0),(s*1.637,4.516,0),.138)
    ball(gold,s*1.637,4.516,0,.297)
coin(pine,0,5.41,0,2.849,.689)
for s in sides:
    coin(gold,0,5.41,s*.367,2.685,.148)
    coin(cream,0,5.41,s*.459,2.36,.098)
    for i in range(12):
        a=i*TAU/12
        part('batten',pine,1.003*sin(a),5.41+1.003*cos(a),s*.523,.093,.234 if not i%3 else .132,.062,rz=-a)
    line(ink,(0,5.41,s*.547),(-s*.579,5.731,s*.547),.129)
    line(ink,(0,5.41,s*.551),(s*.679,5.887,s*.551),.092)
    coin(clay,0,5.41,s*.588,.258,.139)
ball(gold,0,6.941,0,.449)

# Moored clinker-built dinghy. Share the ferry hull's sheer. The darker
# inset, thwarts and diagonal oars give the open boat its own silhouette.
k.start('dinghy')
for c,y,w,h,d in [(teal,.577,7.432,1.166,3.226),(cream,1.137,7.462,.262,3.251),
                  (oak,1.283,7.457,.151,3.258),(wood,1.362,6.815,.098,2.75)]:
    part('ferry',c,0,y,0,w,h,d)
for x in [-1.739,.388,2.077]:
    box(sand,x,1.444,0,.579,.157,2.652-.348*x)
for s in sides:
    line(cream,(-2.69,1.539,s*.72),(1.58,1.539,s*.127),.107)
    soft(sand,-2.417,1.552,s*.682,1.231,.127,.458,ry=.136*s)
part('ring',sand,-.632,1.454,.069,.926,1.091,.926)

# An unbroken curved brace rather than overlapping diagonal planks. Hide the
# springing points in the stone piers and follow the curve with an ivory lip.
span=[(-.5,.5),(.5,.5),(.5,-.5)]
span.extend((.486*cos(j*PI/32),-.5+.827*sin(j*PI/32)) for j in range(33))
span.append((-.5,-.5))
casting('viaduct',span,.006)
k.start('span')
part('viaduct',teal,0,0,0,22.008,4.981,1.326)
part('viaduct',cream,0,-.233,.014,21.886,4.854,1.165)
for s in sides:
    box(cream,0,1.757,s*.671,1.237,1.947,.385)
    coin(gold,0,1.713,s*.929,.87,.217)
    coin(teal,0,1.713,s*1.047,.552,.122)
    for d in sides:
        for j in range(4):
            part('stud',gold,d*(3.412+1.811*j),2.039-.06*j*j,s*.68,.267,.157,.267,rx=HALF)

puddlebus.build(k)

k.save()
k.proofs()
