"""Monster Office. Nine painted display prizes for the studio games.

Run in background Blender with --factory-startup -P prizes.py. Add
-- --renders to generate catalog stills for node cards.mjs prizes.
Y is up, the base sits at zero, and positive Z faces the viewer.
"""
import sys
from functools import partial
from math import asin, atan2, ceil, cos, sin, sqrt
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atelier import Kit, HALF, PI, TAU, bpy, bmesh


# Catalog names, default paint from the office palette, and unpainted gold trim.
PRIZES = {
    'prizecloud': ('Cloudbreak', 'petrol', 0x407086),
    'prizereef': ('Reef Rush', 'pine', 0x215450),
    'prizecake': ('Batter Up', 'rose', 0xcd8887),
    'prizeneon': ('Neon Quartet', 'ink', 0x374355),
    'prizegarden': ('Garden Guard', 'moss', 0x899556),
    'prizerain': ('Static Dash', 'petrol', 0x407086),
    'prizemoon': ('Moonshot', 'lilac', 0x9685ab),
    'prizelight': ('North Light', 'pine', 0x215450),
    'prizebus': ('Puddlehop Express', 'clay', 0xc2654b),
}


def closed_mesh(name, vertices, faces):
    """Orient hand-drawn outlines consistently before optional bevels or shading."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def sweep(k, name, rows, loop=False, smooth=True):
    """Loft equal-size rings in Y-up game axes. Cap the two ends unless closed."""
    count = len(rows[0])
    vertices = [(x,-z,y) for row in rows for x,y,z in row]
    faces = []
    for j in range(len(rows) if loop else len(rows)-1):
        for i in range(count):
            a = j*count+i
            b = j*count+(i+1)%count
            faces.append((a,b,(b+count)%len(vertices),(a+count)%len(vertices)))
    if not loop:
        faces.extend([tuple(range(count)), tuple(range(len(vertices)-count,len(vertices)))])
    mesh = closed_mesh(name, vertices, faces)
    k._put(name, bpy.data.objects.new(name,mesh),smooth)


def badge(k, name, points):
    rings = [[(x*s,y*s,z) for x,y in points]
             for z,s in [(-.5,.918),(-.251,1),(.251,1),(.5,.918)]]
    sweep(k, name, rings, smooth=False)


def profiles(k):
    # The small relief pieces keep a light profile even in a close-up.
    k.bevel('gem-box', .082, 1)
    for name, sides in [('gem-pin', 10), ('gem-dial', 24)]:
        k.lathe(name, [(.408,-.5),(.5,-.398),(.5,.398),(.408,.5)], sides)
    k.bevel('gem-pill', .205, 2)

    # Build rings in a fixed order. Blender's UV operator can change the
    # export's vertex order and pole normals across otherwise identical runs.
    for name, n, m in [('gem-dot', 8, 4), ('gem-drop', 12, 6), ('gem-orb', 24, 12)]:
        vertices = [(0,0,-.5)]
        faces = []
        for j in range(1,m):
            z, r = -.5*cos(PI*j/m), .5*sin(PI*j/m)
            for i in range(n):
                vertices.append((r*cos(TAU*i/n), r*sin(TAU*i/n), z))
                a = 1+(j-1)*n+i
                b = 1+(j-1)*n+(i+1)%n
                if j == 1:
                    faces.append((0,b,a))
                else:
                    faces.append((a-n,b-n,b,a))
                if j == m-1:
                    faces.append((a,b,1+n*(m-1)))
        vertices.append((0,0,.5))
        mesh = closed_mesh(name, vertices, faces)
        k._put(name, bpy.data.objects.new(name, mesh))

    badge(k, 'gem-star',[(sin(i*PI/5)*r,cos(i*PI/5)*r) for i,r in enumerate([.518,.283]*5)])
    badge(k, 'gem-heart',[(16*sin(t)**3/32,(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+2.54)/29.5)
                         for t in (i*TAU/24 for i in range(24))])

    k.lathe('gem-base', [(.454,-.5),(.49,-.412),(.5,-.25),(.5,.27),(.49,.422),(.454,.5)], 32)


def pedestal(k, name):
    label, finish, paint = PRIZES[name]
    k.start(name, [label+' trophy', 0, 0, 0, finish])
    part = k.part
    navy, gold, honey, gleam = 0x1b3046, 0xd38629, 0xffc44c, 0xffeb98
    part('gem-base', navy, 0,.066,0, 1.928,.132)
    part('gem-base', gold, 0,.12,0, 1.956,.089)
    part('gem-base', paint, 0,.279,0, 1.854,.313, finish=True)
    part('gem-base', honey, 0,.441,0, 1.946,.105)
    part('gem-base', gleam, 0,.488,0, 1.816,.064)
    # Enamel seal and two little studs sit proud of the painted band.
    part('gem-dial', honey, 0,.278,.939, .337,.089,.337, rx=HALF)
    part('gem-dial', navy, 0,.278,.977, .271,.055,.271, rx=HALF)
    part('gem-star', gleam, 0,.278,1.007, .224,.224,.059)
    for sign in (-1,1):
        part('gem-drop', honey, sign*.295,.278,.877, .081,.081,.074)


def coast(k):
    """The spring, the seaside and the final stop on the Puddlehop line."""
    ink, navy, teal, sea, spray = 0x172340, 0x1f4060, 0x15596a, 0x1db2ad, 0x63ecd7
    white, milk, lemon = 0xfffcf6, 0xffefc4, 0xffe58c
    gold, honey, marigold, bronze = 0xffb628, 0xffd54f, 0xf9951c, 0xb96121
    cherry, coral, peach, blush = 0xc63041, 0xff5352, 0xff995f, 0xff888f
    sky, pool = 0x52c7ec, 0x2881b4
    part = k.part
    block = partial(part, 'gem-box')
    pill = partial(part, 'gem-pill')
    pin = partial(part, 'gem-pin')
    dial = partial(part, 'gem-dial')
    dot = partial(part, 'gem-dot')
    drop = partial(part, 'gem-drop')
    orb = partial(part, 'gem-orb')

    def smile(color, x, y, z, size, **kw):
        part('coast-smile', color, x,y,z, size,size,size, **kw)

    def eye(x, y, z, width, height, depth):
        drop(ink,x,y,z,width,height,depth)
        dot(white,x-.118*width,y+.19*height,z+depth*.418,.365*width,.365*width,depth*.271)

    # A curved stroke, with tapered tips to keep the outside of a smile soft.
    rings = []
    for j in range(13):
        angle = (j-6)*.18
        r = .033 if j in (0,12) else .087
        rings.append([((.477+r*cos(a))*sin(angle), .356-(.477+r*cos(a))*cos(angle), r*sin(a))
                      for a in (i*TAU/7 for i in range(7))])
    sweep(k, 'coast-smile', rings)

    # Cloudbreak. A little brass coil catches the whole sun between the rays.
    pedestal(k, 'prizecloud')
    rings = []
    for j in range(65):
        a = TAU*2.35*j/64
        radial = Vector((cos(a),0,sin(a)))
        tangent = Vector((-.203*sin(a),.616/(TAU*2.35),.203*cos(a))).normalized()
        axis = tangent.cross(radial)
        center = Vector((0,.616*(j/64-.5),0))+.203*radial
        rings.append([center+.042*(cos(b)*radial+sin(b)*axis) for b in (TAU*i/8 for i in range(8))])
    sweep(k, 'coast-coil',rings)
    # Blend the puffs into a continuous cushion. Cast rays from the middle
    # to give the cloud a smooth underside and avoid seams across the face.
    puffs = [
        (0,.746,.002,.812,.259,.582), (0,.947,.155,.689,.357,.489),
        (-.632,.913,-.017,.347,.332,.433), (.672,.855,-.017,.311,.298,.423),
        (-.111,1.119,-.041,.394,.391,.521), (.359,1.044,-.068,.295,.311,.477),
        (0,.913,-.219,.654,.37,.417),
    ]

    def field(x,y,z):
        dist = 10
        for a,b,c,rx,ry,rz in puffs:
            plane = (sqrt(((x-a)/rx)**2+((y-b)/ry)**2+((z-c)/rz)**2)-1)*min(rx,ry,rz)
            dist = min(dist,plane)-max(0,.052-abs(dist-plane))**2/.208
        return dist

    def surface(x,y,z):
        lo,hi = 0,1.22
        for j in range(17):
            mid = (lo+hi)/2
            if field(x*mid,.949+y*mid,z*mid)>0:
                hi = mid
            else:
                lo = mid
        return x*mid, .949+y*mid, z*mid

    rings = []
    for j in range(31):
        angle = (.002-PI/2)*(1-j/15)
        rings.append([surface(sin(angle),.61*cos(angle)*cos(a),.71*cos(angle)*sin(a))
                      for a in (i*TAU/42 for i in range(42))])
    sweep(k, 'coast-cloud',rings)
    part('coast-cloud',0xf2faff,0,0,0,1)
    for s in (-1,1):
        drop(sky,s*.672,.644,.365,.178,.302,.154,rz=-.43*s)
        eye(s*.258,1.055,.586,.13,.194,.088)
        drop(blush,s*.38,.948,.556,.144,.066,.046,ry=s*.412)
    smile(teal,0,.991,.645,.246)
    dial(gold,0,1.405,-.072,.393,.149)
    dial(marigold,0,1.485,-.072,.498,.119)
    part('coast-coil',honey,0,1.747,-.072,1, .891,1)
    dial(marigold,0,1.98,-.072,.448,.086)
    for i in range(10):
        a = TAU*i/10
        r = .467 if i%2==0 else .442
        pill(marigold if i%2 else gold,r*sin(a),2.293+r*cos(a),-.066,.122,
             .257 if i%2==0 else .223,.163,rz=-a)
    orb(marigold,0,2.293,-.103,.772,.771,.418)
    orb(honey,0,2.293,-.003,.733,.737,.46)
    for s in (-1,1):
        smile(ink,s*.149,2.309,.208,.116,ry=s*.181,rz=PI)
        dot(peach,s*.222,2.243,.173,.079,.043,.047)
    smile(bronze,0,2.238,.226,.109)
    drop(lemon,-.102,2.505,.158,.201,.059,.047,rx=-.27,rz=.471)

    # Use fewer roll segments on inset, dime-sized fasteners.
    k.lathe('coast-pin', [(.407,-.5),(.5,-.271),(.5,.249),(.412,.5)], 15)
    stud = partial(part, 'coast-pin')

    # The campaign award is a squat gold edition of the street bus.
    # Its wheels stand high on a winged boarding pass medallion.
    pedestal(k, 'prizebus')
    k.bevel('coast-body', .141, 3)
    shell = partial(part, 'coast-body')
    for sign in (-1,1):
        block(cherry,.195*sign,.825,.219,.239,.628,.097,rz=.39*sign)
        block(coral,.197*sign,.826,.272,.153,.631,.038,rz=.39*sign)
        for i in range(3):
            pill((honey,gold,marigold)[i],sign*(.469-i*.046),1.006-i*.111,.352,
                 .48-i*.088,.132,.121,rz=sign*.364)
    dial(bronze,0,.862,0,.582,.617)
    dial(gold,0,.615,0,.802,.229)
    dial(honey,0,1.114,0,.757,.184)
    for color,z,r,d in [(bronze,.315,.687,.326),(gold,.481,.663,.129),(lemon,.537,.599,.097),
                        (teal,.585,.503,.086)]:
        dial(color,0,.872,z,r,d,r,rx=HALF)
    # A punched ticket with a contrasting heart sits on the central seal.
    badge(k, 'coast-ticket', [(-.5,-.5),(.5,-.5),(.5,-.131),(.424,0),
                              (.5,.131),(.5,.5),(-.5,.5),(-.5,.131),(-.424,0),(-.5,-.131)])
    part('coast-ticket',honey,0,.872,.642,.391,.231,.051,rz=.179)
    part('gem-heart',cherry,0,.872,.674,.149,.142,.049,rz=.179)

    # Roll out the two tapered horns from short brass sockets.
    sweep(k, 'coast-horn',[[(r*cos(a)+bend,y,r*sin(a)) for a in (TAU*i/14 for i in range(14))]
                        for y,r,bend in [(-.5,.387,0),(-.356,.445,.007),(-.144,.431,.028),
                                          (.113,.366,.082),(.348,.225,.225),(.46,.11,.363),(.483,.042,.397)]])
    pill(navy,0,1.285,-.049,1.621,.256,1.456)
    shell(marigold,0,1.769,-.039,1.664,1.182,1.482)
    shell(gold,0,1.957,-.045,1.687,1.006,1.482)
    shell(honey,0,2.404,-.061,1.796,.143,1.583)
    shell(milk,0,2.497,-.061,1.819,.17,1.603)
    pill(lemon,0,2.572,-.231,1.078,.119,.726)
    pill(sea,0,2.607,-.231,.914,.097,.645)
    pill(spray,0,2.635,-.231,.792,.084,.525)
    pill(gold,0,2.655,.407,.809,.372,.329)
    pill(navy,0,2.655,.514,.772,.333,.193)
    part('gem-heart',coral,0,2.672,.608,.247,.241,.082)
    # A toy windshield set in cream enamel, with two drops of light per eye.
    pill(bronze,0,1.971,.673,1.563,.84,.131)
    shell(milk,0,1.988,.707,1.527,.789,.127)
    shell(teal,0,1.99,.753,1.433,.707,.118)
    smile(milk,0,1.901,.812,.254)
    pill(milk,0,1.281,.68,1.606,.168,.193)
    block(honey,0,1.276,.762,1.38,.069,.081)
    for j in range(3):
        block(bronze,0,1.437+j*.063,.71,.471-j*.045,.04,.038)
    for sign in (-1,1):
        stud(marigold,.538*sign,2.6,.403,.305,.126)
        part('coast-horn',lemon,.538*sign,2.735,.403,.32,.314,.306,ry=PI if sign<0 else 0)
        dot(honey,sign*.271,2.662,.613,.067,.067,.041)
        eye(.351*sign,2.019,.814,.207,.292,.098)
        dot(white,.351*sign+.052,1.967,.851,.034,.034,.021)
        drop(blush,sign*.488,1.849,.808,.176,.069,.045)
        block(gold,.861*sign,2.155,.474,.283,.057,.106)
        pill(spray,.986*sign,2.143,.526,.189,.288,.119)
        pill(teal,.986*sign,2.143,.475,.147,.226,.077)
        for color,z,r,d in [(bronze,.708,.242,.099),(milk,.75,.201,.079),(honey,.797,.146,.072)]:
            stud(color,sign*.582,1.491,z,r,d,r,rx=HALF)
        for j in (-1,1):
            z = -.054+.382*j
            stud(navy,.775*sign,1.264,z,.479,.216,.479,rz=HALF)
            stud(honey,.882*sign,1.264,z,.308,.083,.308,rz=HALF)
            pin(milk,.915*sign,1.264,z,.161,.087,.161,rz=HALF)
            block(milk,.823*sign,1.983,z-.018,.083,.739,.642)
            pill(teal,.852*sign,1.984,z-.018,.073,.641,.556)
            block(spray,.889*sign,2.157,z-.056,.033,.056,.298,rx=-.24)
        block(milk,.83*sign,1.572,-.043,.054,.063,1.343)
        pill(coral,.609*sign,1.432,-.773,.219,.123,.07)
    pill(milk,0,1.979,-.768,1.463,.791,.117)
    pill(teal,0,1.984,-.811,1.341,.665,.104)
    for i in range(-1,2):
        r = .328 if i==0 else .206
        part('gem-star',honey,i*.385,1.987,-.863,r,r,.067,ry=PI,rz=-i*.327)

    # North Light. One stripe at a time, tapering up to the gallery.
    pedestal(k, 'prizelight')
    rings = []
    for y,r in [(-.5,.436),(-.31,.483),(.027,.485),(.326,.463),(.442,.408)]:
        ring = []
        for j in range(40):
            a = TAU*j/40
            radius = r*(1+.032*sin(7*a)+.033*cos(5*a+.25))
            ring.append((radius*sin(a),y+.034*sin(a*6),radius*cos(a)))
        rings.append(ring)
    sweep(k, 'coast-tide',rings)
    part('coast-tide',pool,0,.589,0,1.838,.173,1.812)
    part('coast-tide',sea,0,.656,0,1.789,.137,1.735,ry=.467)
    x,z = -.208,-.192
    orb(navy,x,.705,z,1.273,.423,1.201)
    dial(teal,x,.835,z,1.021,.163)
    dial(lemon,x,.901,z,.984,.108)
    k.lathe('coast-wall', [(.468,-.5),(.5,-.454),(.444,.443),(.416,.5)], 28)
    for color,y,h,w in [(coral,1.074,.341,.904),(white,1.441,.442,.814),(coral,1.816,.354,.727)]:
        part('coast-wall',color,x,y,z,w,h,w)
    for s in (-1,1):
        eye(x+s*.138,1.487,z+.354,.093,.139,.058)
        dot(blush,x+s*.221,1.402,z+.304,.096,.043,.062,ry=s*.597)
    smile(teal,x,1.404,z+.391,.149)
    # Three brass portholes face the sides and back of the room.
    for a in (-HALF,HALF,PI):
        for radius,color,w in [(.383,gold,.193),(.41,teal,.129)]:
            stud(color,x+radius*sin(a),1.409,z+radius*cos(a),w,.061,w,rx=HALF,rz=-a)
    for color,y,d,h in [(navy,1.962,1.042,.113),(gold,2.017,.984,.072),
                        (teal,2.058,.721,.13),(honey,2.293,.553,.425),(teal,2.508,.733,.111)]:
        dial(color,x,y,z,d,h)
    for j in range(8):
        a = PI*(j+.5)/4
        pin(navy,x+.285*sin(a),2.29,z+.285*cos(a),.046,.412)
        pin(teal,x+.454*sin(a),2.124,z+.454*cos(a),.046,.211)
    bpy.ops.mesh.primitive_torus_add(major_radius=.462, minor_radius=.038,
                                    major_segments=28, minor_segments=6)
    k._put('coast-gallery',bpy.context.object)
    part('coast-gallery',gold,x,2.219,z,.985,.865,.985)
    part('gem-star',white,x,2.312,z+.279,.185,.192,.041)
    k.lathe('coast-roof', [(.457,-.5),(.5,-.381),(.497,-.268),(.195,.34),(.064,.49)], 28)
    part('coast-roof',cherry,x,2.611,z,.972,.314,.972)
    stud(gold,x,2.757,z,.174,.121)
    drop(honey,x,2.821,z,.133,.148,.133)
    # A carved sailing dinghy passes the striped tower. Folded edges help
    # both sails and their swallowtail flag read from across the office.
    badge(k,'coast-sail',[(-.5,-.5),(.498,-.414),(.366,-.176),(.146,.084),
                          (-.152,.312),(-.5,.5)])
    badge(k,'coast-keel',[(-.5,.5),(.5,.5),(.416,-.119),(.242,-.413),(-.321,-.499),(-.439,-.148)])
    badge(k,'coast-flag',[(-.5,-.5),(.5,-.348),(.205,0),(.5,.424),(-.5,.5)])
    bx,bz = .463,.422
    part('coast-keel',cherry,bx,.786,bz,.807,.237,.331)
    pill(milk,bx,.899,bz,.833,.076,.36)
    pill(marigold,bx,.929,bz,.721,.056,.271)
    pill(teal,bx,.952,bz,.579,.042,.191)
    pin(bronze,bx-.036,1.228,bz,.047,.685)
    part('coast-sail',milk,bx+.142,1.234,bz,.379,.544,.087)
    part('coast-sail',gold,bx-.194,1.167,bz,.318,.409,.08,ry=PI)
    part('coast-flag',coral,bx+.066,1.577,bz,.239,.129,.056)
    part('gem-heart',coral,bx+.063,1.121,bz+.044,.108,.105,.031)
    drop(spray,.225,.713,.654,.219,.055,.058,ry=.168)
    drop(spray,-.195,.71,.659,.188,.048,.043,ry=-.29)
    for i in range(3):
        drop(white,bx-.334-.079*i,.705,bz+.039+.073*i,.206,.091,.123,ry=.321)
    for dx,dz,d,c in [(-.689,.117,.438,teal),(-.494,.34,.35,pool),(-.34,.508,.242,sea),(.15,-.557,.396,pool)]:
        drop(c,dx,.757,dz,d,.45*d+.079,d*.981)
    for i in (-1,0,1):
        drop(spray,-.508+.1*i,.921,.374-.043*i,.096,.347-.064*abs(i),.086,rz=-.576*i)
    for side in (-1,1):
        dot(milk,bx+.223*side,.803,bz+.163,.068,.057,.049)


def wild(k):
    # Two little adventurers, one on land and one among the reef gardens.
    part = k.part
    dot, drop, orb = (partial(part,'gem-'+name) for name in ('dot','drop','orb'))
    ink, wine, rose, scarlet, poppy = 0x232039, 0x6a1935, 0xff7798, 0xd82742, 0xff4147
    gold, honey, lemon, ivory, brass = 0xffad17, 0xffcd30, 0xffe658, 0xfff9e9, 0xcd6d22
    leaf, lime, spruce, teal, foam = 0x46b750, 0x91d74b, 0x106343, 0x06877d, 0x7ae9ce
    orange, fire, tangerine, blush = 0xff7b19, 0xf13d24, 0xff9920, 0xff7249

    def skin(name, sides, rings, section, hem=False):
        vertices, faces = [], []
        for j, ring in enumerate(rings):
            for i in range(sides):
                x,y,z = section(TAU*i/sides,*ring)
                vertices.append((x,-z,y))
                if j:
                    a, b = (j-1)*sides+i, (j-1)*sides+(i+1)%sides
                    faces.append((a,b,b+sides,a+sides))
        faces.append(tuple(range(sides)))
        last = len(vertices)-sides
        if hem:
            # Bridge opposite sides of the notched, non-planar silk hem.
            for i in range(sides//2):
                arc = (i,i+1,sides-i-1,(sides-i)%sides)
                faces.append(tuple(dict.fromkeys(last+a for a in arc)))
        else:
            faces.append(tuple(range(last,len(vertices))))
        mesh = closed_mesh(name,vertices,faces)
        k._put(name,bpy.data.objects.new(name,mesh))

    # Plump pointed petals with a rolled tip and a shallow centre fold.
    skin('wild-petal',10,[
        (-.5,.097,.03),(-.382,.267,-.02),(-.194,.433,-.058),(.043,.5,-.06),
        (.238,.461,.018),(.398,.304,.144),(.487,.102,.277),(.5,.034,.285)],
        lambda a,y,r,z: (r*cos(a),y,z+r*(.738*sin(a)+.337*cos(a)**2)))
    badge(k,'wild-smile',[
        (-.49,.283),(-.452,.408),(-.294,.353),(0,.302),(.293,.371),(.463,.449),
        (.495,.276),(.436,-.07),(.351,-.298),(.18,-.45),(0,-.5),
        (-.211,-.426),(-.356,-.285),(-.443,-.073)])

    def stick(c,a,b,r):
        a,b = Vector(a),Vector(b)
        v = b-a
        part('gem-pin',c,*((a+b)*.5),r,v.length,r,rx=atan2(v.z,v.y),rz=asin(-v.x/v.length))

    pedestal(k,'prizegarden')
    # Turquoise planter with a foot, a gilt edge and a heart-shaped glaze.
    k.lathe('wild-pot',[(.302,.481),(.343,.514),(.356,.568),(.421,.829),(.44,.864),(.426,.909)],24)
    part('wild-pot',teal,0,0,0,1)
    part('gem-dial',brass,0,.553,0,.741,.091)
    part('gem-dial',honey,0,.59,0,.76,.052)
    part('gem-dial',gold,0,.873,0,.933,.131)
    part('gem-dial',lemon,0,.904,0,.944,.058)
    part('gem-heart',ivory,0,.714,.39,.228,.207,.087,rx=.218)
    drop(spruce,0,.904,0,.83,.182,.82)
    # A leaf lifts the ladybug to face level. The other catches the cape.
    stick(spruce,(.064,.83,-.027),(-.057,2.004,-.212),.212)
    for c,x,y,z,w,h,d,r in [
        (leaf,-.504,1.013,.148,.416,.978,.313,1.397),
        (lime,.47,1.078,.123,.391,.951,.297,-1.187),
        (lime,-.24,.978,-.233,.395,.677,.216,.976),
        (leaf,.255,1.014,-.215,.37,.682,.249,-.84),
        (lime,-.169,1.041,.259,.237,.387,.195,1.052),
        (leaf,.201,1.017,.235,.207,.443,.164,-1.308),
    ]:
        part('wild-petal',c,x,y,z,w,h,d,rx=-.28,rz=r)
    # A scarlet silk kerchief streams out from the raised collar.
    skin('wild-ribbon',12,[
        (.026,1.174,-.062,.064,.053,0),(.178,1.193,-.124,.099,.076,0),
        (.397,1.361,-.184,.128,.075,0),(.594,1.473,-.151,.151,.066,0),
        (.748,1.532,-.093,.153,.061,0),(.868,1.531,-.04,.146,.055,.026),
        (.952,1.497,.018,.134,.045,.076),(1.02,1.484,.034,.117,.023,.117)],
        lambda a,x,y,z,h,d,cut: (x-cut*(1-abs(cos(a))),y+h*cos(a),z+d*sin(a)),hem=True)
    part('wild-ribbon',scarlet,0,0,0,1)
    drop(scarlet,.032,1.206,.018,.454,.221,.443,rz=-.131)
    drop(poppy,.113,1.198,.207,.262,.227,.198)
    part('gem-star',honey,.107,1.192,.302,.158,.16,.042)

    # Two offset whorls make warm amber gaps between the lemon rays.
    cx,cy = -.047,2.035
    for i in range(11):
        a = TAU*(i+.5)/11
        drop(orange,cx+.563*sin(a),cy+.563*cos(a),-.13,.369,.498,.196,rz=-a)
        a -= PI/11
        part('wild-petal',honey if i%3==1 else lemon,cx+.554*sin(a),cy+.554*cos(a),
             -.013,.401,.579,.257,rz=-a)
    k.lathe('wild-cap',[(.293,-.5),(.443,-.252),(.5,.046),(.474,.276),(.336,.438),(.166,.5)],22)
    part('wild-cap',spruce,cx,cy,-.176,1.05,.453,1.016,rx=-HALF)
    for i in range(5):
        a = TAU*i/5
        drop(leaf,cx+.241*sin(a),cy+.241*cos(a),-.352,.238,.44,.121,rz=-a)
    drop(lime,cx,cy,-.386,.362,.36,.131)
    part('wild-cap',0xae511f,cx,cy,.046,1.074,.421,1.023,rx=HALF)
    orb(0xdd8039,cx,cy,.139,.986,.951,.412)
    for s in (-1,1):
        x = cx+.191*s
        drop(ink,x,cy+.038,.317,.148,.198,.084,ry=.149*s)
        dot(ivory,x-.019,cy+.071,.352,.051,.061,.042)
        drop(wine,x+.027*s,cy+.2,.279,.171,.057,.069,ry=.172*s,rz=.375*s)
        drop(blush,cx+.316*s,cy-.087,.281,.174,.106,.051,ry=.384*s)
        for j in range(2):
            dot(honey,cx+(.351+.039*j)*s,cy+.083-.068*j,.271-.012*j,.048,.048,.054)
    part('wild-smile',ink,cx,cy-.127,.345,.308,.175,.059,rx=.091)
    drop(rose,cx+.009,cy-.166,.367,.185,.064,.032,rx=.108)

    # The beetle has a dark belly, domed lacquer wings and gold antennae.
    drop(ink,-.768,1.201,.223,.399,.245,.302)
    drop(poppy,-.798,1.267,.215,.353,.278,.322,rz=-.194)
    for x,y,z in [(-.835,1.293,.338),(-.718,1.375,.335),(-.834,1.4,.19),
                  (-.749,1.331,.074),(-.855,1.278,.106)]:
        dot(ink,x-.054,y-.028,z,.072)
    drop(ink,-.636,1.221,.299,.238,.242,.212)
    for s in (-1,1):
        dot(ivory,-.616+.046*s,1.239,.394,.049,.065,.044)
        p = (-.645+.082*s,1.402,.333)
        stick(ink,(-.628+.039*s,1.289,.297),p,.026)
        dot(honey,*p,.057)

    pedestal(k,'prizereef')
    # A fluted oyster, with a second, upright valve supporting the diver.
    # Each rib radiates from a single hinge just behind the pearl.
    # Its high point rolls under the shell and curls up at the flared lip.
    def flute(a,t,y,relief,count=8,depth=1):
        wave = cos(count*a)
        r = t*(1+.047*wave*t*depth)
        return (.481+.106*cos(a))*r*sin(a), y-relief*wave*depth, -.274+r*(.463*cos(a)+.274)

    fan = [(.255,-.49,0),(.527,-.394,.073),(.815,-.143,.13),(.967,.142,.096),
           (1,.284,.072),(.928,.379,.054),(.344,.012,0)]
    skin('wild-shell',48,fan,flute)
    skin('wild-cockle',50,fan,partial(flute,count=10,depth=1.68))
    ocean, surf, lagoon = 0x155e86, 0x49e5db, 0x0cb2b0
    pearl, shell = 0xfffef5, 0xa16cda
    part('wild-shell',ocean,0,.701,.041,1.642,.458,1.731)
    part('wild-shell',lagoon,0,.75,.043,1.588,.406,1.692)
    part('wild-cockle',shell,0,1.142,-.369,1.439,.461,1.357,rx=1.254,ry=PI)
    # Lustre is part of the sculpture, also visible in flat studio light.
    orb(0xd2c1ef,.009,1.064,.491,.838)
    drop(pearl,-.151,1.214,.843,.141,.24,.071,rx=-.32,ry=-.429,rz=-.466)
    dot(ivory,-.203,1.063,.847,.062)
    part('gem-star',ivory,.186,1.219,.829,.147,.158,.062,rx=-.385,ry=.482,rz=.124)
    for s in (-1,1):
        for j,c in enumerate((ocean,surf)):
            part('wild-petal',c,s*(.573+.139*j),.918+.248*j,.107-.221*j,
                 .348,.704+.226*j,.255,rx=-.397,rz=-s*(.851-.443*j))
        part('gem-star',honey,s*.527,.965,.461,.276,.259,.128,rx=-.33,ry=s*.288,rz=s*.3)
        dot(gold,s*.689,.896,.319,.162)
        dot(ivory,s*.688,.987,.292,.108)
    # The fish pitches and banks in its own frame. Each layer of the mask
    # follows the curve of its cheek, including the reflected pinlights.
    def spin(x=0,y=0,z=0):
        return Matrix.Rotation(x,3,'X') @ Matrix.Rotation(y,3,'Y') @ Matrix.Rotation(z,3,'Z')

    frame = spin(.234,-.178,.211)
    centre = Vector((.033,1.983,-.061))

    def fish(shape,c,p,w,h=None,d=None,x=0,y=0,z=0):
        q = frame @ spin(x,y,z)
        part(shape,c,*(centre+frame@Vector(p)),w,h,d,
             rx=atan2(-q[1][2],q[2][2]),ry=asin(q[0][2]),rz=atan2(-q[0][1],q[0][0]))

    # Matching stations keep the narrow cream saddle flush all around
    # the fish, including across the belly when seen from underneath.
    levels = [-.499,-.478,-.429,-.35,-.251,-.197,-.126,-.031,
              .079,.188,.287,.371,.437,.483,.499]
    k.lathe('wild-fry',[(sqrt(.25-u*u),u) for u in levels],24)
    k.lathe('wild-saddle',[(sqrt(.25-u*u)+r,u) for u,r in
        [(-.25,-.015),(-.241,.008),(-.197,.009),(-.136,.008),(-.129,-.012)]],24)
    fish('wild-fry',orange,(0,0,0),1.265,1.483,1.198,x=HALF)
    fish('wild-saddle',ivory,(0,0,0),1.265,1.483,1.198,x=HALF)
    fish('gem-dial',ocean,(0,.085,0),1.332,.129,1.556)
    # Paired fins sweep forward while the tail flicks up behind the mask.
    for s in (-1,1):
        fish('wild-petal',fire,(s*.726,-.109,.083),.439,.632,.272,x=.127,y=.382*s,z=-1.763*s)
        fish('wild-petal',tangerine,(s*.701,-.153,.141),.258,.527,.176,x=.213,y=.314*s,z=-1.855*s)
    fish('wild-petal',fire,(0,.573,-.135),.519,.608,.249,x=-.398,y=HALF)
    fish('wild-petal',gold,(0,.59,.038),.365,.451,.132,x=-.392,y=HALF)
    drop(orange,.29,2.331,-.578,.432,.604,.34,rx=-.31,rz=-.872)
    part('wild-petal',fire,.499,2.516,-.642,.513,.813,.357,ry=.294,rz=-.47)
    part('wild-petal',tangerine,.493,2.497,-.582,.31,.698,.292,ry=.294,rz=-.497)
    part('wild-petal',fire,.685,2.254,-.654,.423,.712,.334,ry=.295,rz=-1.794)
    part('wild-petal',gold,.661,2.258,-.581,.265,.581,.235,ry=.278,rz=-1.787)
    # A bent air tube beside the left fin has a distinct open mouth.
    stick(teal,(-.419,1.857,.411),(-.77,1.954,.35),.153)
    drop(teal,-.754,1.959,.351,.186)
    stick(surf,(-.759,1.943,.351),(-.827,2.609,.276),.155)
    part('gem-pin',gold,-.769,2.046,.34,.174,.069,rx=-.113,rz=.101)
    part('gem-pin',brass,-.815,2.521,.275,.191,.069,rz=.125)
    part('gem-pin',honey,-.827,2.603,.276,.208,.148,rz=.125)
    part('gem-pin',ink,-.836,2.672,.276,.134,.03,rz=.125)
    fish('gem-pill',honey,(0,.106,.714),.258,.102,.126)
    for s in (-1,1):
        base = Vector((.241*s,.131,.615))
        angle = s*.318

        def lens(shape,c,p,w,h,d):
            pos = base + spin(y=angle) @ Vector(p)
            fish(shape,c,pos,w,h,d,y=angle)
        for c,r,depth,offset in [(teal,.505,.151,.0),(brass,.474,.115,.068),
                                  (honey,.463,.092,.106),(ivory,.373,.061,.145)]:
            shift = base+spin(y=angle) @ Vector((0,0,offset))
            fish('gem-dial',c,shift,r,depth,r,x=HALF,z=-angle)
        lens('gem-drop',ink,(-.023*s,-.026,.17),.234,.25,.091)
        lens('gem-dot',ivory,(-.023*s-.039,.017,.207),.081,.086,.037)
        lens('gem-dot',foam,(-.023*s+.044,-.072,.204),.035,.035,.024)
        fish('gem-drop',blush,(.412*s,-.15,.541),.207,.099,.097,y=.593*s,z=.092*s)
        for x,y,z in [(.502,.283,.277),(.445,.359,.266)]:
            fish('gem-dot',lemon,(x*s,y,z),.062)
    fish('wild-smile',fire,(0,-.184,.717),.319,.189,.086,x=.198)
    fish('wild-smile',wine,(0,-.185,.753),.231,.141,.053,x=.198)
    fish('gem-drop',rose,(0,-.216,.778),.141,.059,.037,x=.198)


def cafe(k):
    """Two tabletop prizes. Start from the common painted plinth."""
    part = k.part
    dot, drop = 'gem-dot','gem-drop'
    dial, box, pill = 'gem-dial','gem-box','gem-pill'
    star = 'gem-star'
    ink, cocoa, crust, sponge = 0x202039, 0x632d29, 0xba622c, 0xffbd62
    cream, ivory = 0xfff0bd, 0xfffced
    gilt, gold, light = 0xd77c25, 0xffbc2c, 0xffeb84
    rose, jam, berry = 0xff597f, 0xd82f52, 0xd80a31
    mint, leaf, cyan = 0x5de8b7, 0x179661, 0x26badf

    def frame(x,y,z,tilt):
        """Tip the entire layer along with its little surface details."""
        turn = Matrix.Rotation(tilt,3,'Z')
        def place(key,color,u,v,w,width,height=None,depth=None,rx=0,ry=0,rz=0):
            m = turn @ Matrix.Rotation(rx,3,'X') @ Matrix.Rotation(ry,3,'Y') @ Matrix.Rotation(rz,3,'Z')
            a,b,c = m.to_euler('ZYX')
            i,j,l = turn @ Vector((u,v,w))
            part(key,color,x+i,y+j,z+l,width,height,depth,rx=a,ry=b,rz=c)
        return place

    def loft(key,sides,rows,point):
        """Follow horizontal sections upward. Store normalized profiles."""
        vertices = [point(row,TAU*i/sides) for row in rows for i in range(sides)]
        lo = [min(row) for row in zip(*vertices)]
        hi = [max(row) for row in zip(*vertices)]
        size = [b-a for a,b in zip(lo,hi)]
        center = [(a+b)*.5 for a,b in zip(lo,hi)]
        points = [tuple((a-b)/c for a,b,c in zip(v,center,size)) for v in vertices]
        points = [(x,-z,y) for x,y,z in points]
        last = len(vertices)-sides
        # Fan each end around its own center so the rippled pool and cream
        # caps do not depend on triangulation of a concave polygon.
        faces = []
        for start in (0,last):
            pole = len(points)
            points.append(tuple(sum(axis)/sides for axis in zip(*points[start:start+sides])))
            for i in range(sides):
                a,b = start+i,start+(i+1)%sides
                faces.append((pole,b,a) if start==0 else (pole,a,b))
        for j in range(0,last,sides):
            for i in range(sides):
                a,b = j+i,j+(i+1)%sides
                faces.append((a,b,b+sides,a+sides))
        mesh = bpy.data.meshes.new(key)
        mesh.from_pydata(points,[],faces)
        k._put(key,bpy.data.objects.new(key,mesh))
        return (*center,*size)

    pedestal(k,'prizecake')
    badge(k,'cafe-smile',[(-.49,.256),(-.409,.407),(-.22,.365),(0,.328),
                           (.227,.376),(.407,.459),(.489,.364),(.431,.029),(.28,-.32),
                           (0,-.5),(-.249,-.408),(-.426,-.177)])
    # The glaze is one continuous skirt, even at its longest drips.
    def glaze(j,a):
        drip = (.5+.5*cos(8*a))*(.646-.232*cos(3*a)+.113*sin(5*a))
        low = -.488*drip
        r,y = ((.403,.244),(.442,low+.071),(.466,low),(.49,low+.062),
               (.5,low*.61+.173),(.496,.356),(.477,.469),(.431,.5))[j]
        return r*sin(a),y,r*cos(a)
    loft('cafe-glaze',64,range(8),glaze)
    def fluting(row,a):
        y,r,bend = row
        radius = r*(.88+.12*cos(6*a+5*y))
        return bend+radius*sin(a),y,radius*cos(a)
    loft('cafe-whip',24,[(-.5,.36,0),(-.404,.49,0),(-.17,.5,0),
                         (.056,.419,.012),(.281,.233,.052),(.452,.09,.136),(.5,.032,.19)],fluting)

    # A squat custard sponge. The eyes follow the curvature of the sides.
    part(dial,crust,0,.567,0,1.546,.146)
    part(dial,sponge,0,.865,0,1.573,.602)
    part(dial,cream,0,.626,0,1.59,.076)
    part('cafe-glaze',rose,0,1.064,0,1.679,.364)
    for s in (-1,1):
        part(drop,ink,.266*s,.875,.735,.169,.219,.101,ry=.344*s)
        part(dot,ivory,.266*s-.017,.919,.777,.054,.063,.042)
        part(drop,0xfb726e,.425*s,.778,.658,.186,.093,.058,ry=.588*s,rz=.084*s)
    part('cafe-smile',cocoa,0,.814,.779,.257,.178,.057)
    part(drop,rose,.007,.773,.807,.143,.072,.028,rz=.086)
    for a in (1.21,2.036,PI,TAU-2.036,TAU-1.21):
        h,w = (.789,.207) if a==PI else (.821,.259)
        part(star,gilt,.775*sin(a),h,.775*cos(a),w,w,.086,ry=a,rz=.19)
        part(star,light,.804*sin(a),h+.008,.804*cos(a),w*.815,w*.815,.066,ry=a,rz=.19)

    # Stagger the layers, keeping the frosting clear of the smile.
    middle = frame(-.105,1.43,-.017,.138)
    middle(dial,cream,0,-.026,0,1.249,.541)
    middle(dial,jam,0,-.064,0,1.265,.074)
    middle('cafe-glaze',cocoa,0,.125,0,1.336,.337,ry=.207)
    top = frame(.079,1.916,.011,-.164)
    top(dial,sponge,0,-.068,0,.831,.499)
    top(dial,rose,0,-.071,0,.844,.061,rz=.097)
    top('cafe-glaze',ivory,0,.091,0,.931,.302,ry=-.31)

    # Alternate the candy slants and echo the rhythm of the scallops.
    for place,r,y,n,phase,colors in (
            (part,.833,1.146,16,0,(ivory,light,mint,light)),
            (middle,.662,.194,12,.207,(ivory,rose,light,mint)),
            (top,.462,.152,8,-.31,(jam,gold,cyan,rose))):
        for i in range(n):
            a = i*TAU/n+phase
            place(box,colors[i%4],r*sin(a),y-.017*cos(8*(a-phase)),r*cos(a),
                  .045,.096,.048,ry=a,rz=.631 if i%2 else -.442)

    # Fill the exposed ledge with a dollop of cream, blueberry and mint.
    part('cafe-whip',ivory,.602,1.336,.107,.256,.25,.258,rz=.129)
    part(drop,0x463578,.546,1.312,.267,.181,.163,.17)
    part(dot,0xa0bffc,.523,1.346,.336,.044)
    part(drop,leaf,.65,1.344,.221,.152,.068,.115,rz=.673)

    # Fluted cream and a deep red cherry on a curled gold stem.
    part('cafe-whip',0xffc6b2,.077,2.246,.02,.623,.312,.622,rz=-.165)
    k.lathe('cafe-cherry',[(.124,-.5),(.241,-.467),(.356,-.37),(.453,-.201),(.5,.007),
                           (.492,.188),(.421,.353),(.299,.467),(.184,.5),(.078,.452)],22)
    part('cafe-cherry',berry,.149,2.426,.044,.555,.469,.516)
    part(drop,0xffbec0,.054,2.511,.267,.105,.061,.035,rx=-.381,ry=-.327,rz=.441)
    def stem(row,a):
        x,y,r,t = row
        return x+r*sin(a)*cos(t),y+r*sin(a)*sin(t),r*cos(a)
    path = [(.151,2.596,.039,0),(.15,2.674,.034,.147),(.123,2.744,.032,.599),
            (.065,2.805,.033,.927),(-.026,2.851,.034,1.207),(-.076,2.865,.033,1.36),
            (-.093,2.868,.02,1.46)]
    part('cafe-stem',gilt,*loft('cafe-stem',10,path,stem))
    part(drop,leaf,-.057,2.711,.046,.424,.152,.198,rz=-.107)
    part(drop,mint,-.068,2.743,.112,.267,.044,.078,rz=-.13)
    part(drop,leaf,.248,2.742,.022,.277,.122,.143,rz=.436)
    part(star,gold,-.446,2.046,-.014,.401,.399,.149,rz=.231,ry=-.279)
    part(star,light,-.45,2.057,.048,.321,.319,.069,rz=.231,ry=-.279)
    part(star,light,-.416,2.057,-.076,.319,.318,.071,rz=.231,ry=-.279)

    pedestal(k,'prizerain')
    navy, orange, yellow, pool = 0x203962, 0xf26e24, 0xffd229, 0x209bd2
    foam, aqua, sole = 0xc6ffee, 0x53e2e8, 0x253059

    # A rippled pool with one long crest and a short one catching the toe.
    def tide(row,a):
        y,r = row
        r *= .93+.046*cos(6*a+.71)+.024*sin(3*a)
        return r*sin(a),y,.95*r*cos(a)
    puddle = loft('cafe-pool',48,[(.478,.746),(.523,.89),(.571,.956),
                                  (.625,.876),(.64,.717)],tide)
    part('cafe-pool',pool,*puddle)
    part('cafe-pool',cyan,puddle[0],.604,puddle[2],1.675,.114,1.668)
    def splash(row,a):
        x,y,rx,rz = row
        # Sweep the crest back in depth as well as curving it to the side.
        offset = -.26*min(1,max(0,(y-.842)/.7))**1.71
        return x+rx*sin(a),y,offset+rz*cos(a)
    surge = loft('cafe-splash',16,[(-.205,.513,.571,.424),(-.213,.581,.638,.471),
                                   (-.225,.674,.575,.437),(-.31,.756,.544,.381),
                                   (-.451,.833,.428,.34),(-.611,.912,.327,.292),
                                   (-.746,1.014,.23,.25),(-.87,1.126,.159,.207),
                                   (-.941,1.211,.119,.172),(-.966,1.282,.104,.147),
                                   (-.961,1.342,.092,.122),(-.94,1.391,.085,.122),
                                   (-.898,1.458,.087,.138),(-.877,1.507,.09,.121),
                                   (-.859,1.55,.079,.088),(-.861,1.579,.049,.052),
                                   (-.873,1.592,.019,.029)],splash)
    part('cafe-splash',0x25b8dc,*surge)
    part('cafe-splash',0x2ad6dc,-.302,.903,.31,1.278,.718,.53,ry=.268,rz=.23)
    part('cafe-splash',aqua,.477,.756,.006,1.181,.514,.799,ry=PI+.242)
    part(drop,foam,-.92,1.517,-.145,.066,.089,.048,ry=-.423,rz=-.18)
    part(dot,foam,-.877,1.093,.366,.063)
    part(dot,foam,.944,.955,.178,.064)

    # The boot is built in its own running pose with the heel lifted.
    # Each section transitions from the round toe to the taller, slimmer cuff.
    boot = frame(0,.953,0,-.238)
    def boot_section(row,a):
        y,x,rx,rz = row
        cuff = min(1,max(0,(y-.52)/.46))
        def rounded(u): return (1 if u>0 else -1)*abs(u)**(.78+.22*cuff)
        return x+rx*rounded(sin(a)),y,rz*rounded(cos(a))*(1+.045*(1-cuff)*sin(a))
    shape = [(-.021,.011,.788,.407),(.044,.025,.815,.435),(.148,.025,.815,.451),
             (.237,.004,.795,.46),(.313,-.038,.747,.45),(.379,-.101,.673,.438),
             (.421,-.189,.591,.419),(.472,-.252,.517,.398),(.567,-.306,.458,.394),
             (.699,-.35,.423,.397),(.903,-.381,.426,.413),(1.176,-.416,.449,.431)]
    boot('cafe-boot',yellow,*loft('cafe-boot',32,shape,boot_section))
    sole_shape = [(-.154,.019,.783,.411),(-.133,.023,.836,.449),
                  (-.096,.025,.853,.471),(-.05,.025,.847,.466),(.009,.018,.792,.412)]
    boot('cafe-sole',sole,*loft('cafe-sole',28,sole_shape,boot_section))
    boot('cafe-sole',orange,.016,.005,0,1.702,.118,.961)
    boot('cafe-sole',light,.016,.046,0,1.687,.043,.932)
    boot(drop,light,.46,.35,.352,.212,.067,.036,rx=-.9,ry=.349,rz=-.29)
    boot(dot,ivory,.57,.315,.322,.053,.053,.04)
    for i in range(7):
        x = -.651+.221*i
        boot(pill,navy,x,-.153,0,.157,.086,.8-.028*(i-3)**2,ry=.116)
    # An open turned cuff with a dark recessed well.
    k.lathe('cafe-cuff',[(.416,-.5),(.478,-.464),(.497,-.335),(.5,.212),(.493,.368),
                         (.472,.471),(.44,.5),(.403,.472),(.384,.363),(.377,-.364)],28)
    boot(dial,orange,-.414,1.082,0,.933,.133,.908)
    boot('cafe-cuff',gold,-.419,1.219,0,1.006,.242,.973)
    boot(dial,navy,-.418,1.178,0,.812,.055,.791)
    boot(pill,orange,-.818,1.322,0,.149,.406,.218,rz=.208)
    for side in (-1,1):
        boot(dot,light,-.841,1.413,side*.095,.082,.079,.054)

    # A wink and a wide grin.
    boot(drop,ink,-.535,.843,.373,.15,.202,.109,ry=-.382)
    boot(dot,ivory,-.561,.885,.41,.054,.065,.039)
    for s in (-1,1):
        boot(pill,ink,-.199,.847+s*.029,.38,.15,.054,.063,ry=.37,rz=.389*s)
        boot(drop,0xff756b,-.364+s*.264,.704,.329+.017*s,.151,.089,.077,ry=.624*s)
    boot('cafe-smile',ink,-.371,.715,.398,.219,.132,.061,rz=.084)
    boot(drop,rose,-.362,.688,.425,.123,.046,.031,rz=.207)

    # Two faces of a thick gilt lightning strike, plus a matching heel charm.
    badge(k,'cafe-bolt',[(.038,.484),(.465,.5),(.487,.466),(.13,.108),(.377,.108),
                         (.39,.068),(-.374,-.5),(-.408,-.479),(-.145,-.062),
                         (-.464,-.079),(-.476,-.036)])
    part('cafe-bolt',gilt,.496,2.152,-.116,.96,1.454,.266,ry=.154)
    for s in (-1,1):
        part('cafe-bolt',light,.516+s*.018,2.177,-.116+s*.12,
             .786,1.223,.096,ry=.154)
    boot(dial,orange,-.354,.748,-.363,.489,.143,.481,rx=-HALF)
    boot(dial,navy,-.354,.748,-.412,.409,.079,.409,rx=-HALF)
    boot('cafe-bolt',light,-.354,.748,-.46,.253,.328,.06,ry=PI,rz=-.091)
    # Pear-shaped beads flare from the wave crests, with tiny wet highlights.
    k.lathe('cafe-spray',[(.044,-.5),(.183,-.381),(.41,-.095),(.5,.14),
                          (.461,.316),(.316,.443),(.131,.5)],12)
    for x,y,z,w,h,a in ((-.629,.773,.514,.219,.426,.728),
                        (.396,.723,.513,.183,.34,-.693),
                        (-.693,.913,-.368,.224,.473,.824)):
        spray = frame(x,y,z,a)
        spray('cafe-spray',aqua,0,0,0,w,h,w)
        spray(dot,foam,-.181*w,.242*h,.382*w,.304*w)


def rhythm(k):
    """Neon Quartet's listening booth and Moonshot's little orrery."""
    part = k.part
    ink, iris, grape, lilac = 0x191739, 0x443380, 0x7350c8, 0xb8a2ff
    amber, gold, gleam = 0xe89222, 0xffc448, 0xffed9b
    coral, blush, foam, pearl = 0xff546a, 0xff8195, 0x67e3cf, 0xfff7db

    def arc(name, section, n, start=0, length=TAU, smooth=True):
        rows = []
        for i in range(n if length==TAU else n+1):
            t = start+i*length/n
            rows.append([(r*cos(t),r*sin(t),z) for r,z in section])
        sweep(k, name,rows,length==TAU,smooth)

    def casting(y0,z0,tilt):
        def make(key,col,x,y,z,w=1,h=None,d=None,rx=0,ry=0,rz=0):
            part(key,col,x,y0+y*cos(tilt)-z*sin(tilt),z0+y*sin(tilt)+z*cos(tilt),
                 w,h,d,rx+tilt,ry,rz)
        return make

    # Four independently moulded, two-colour push buttons match the game.
    badge(k,'rhythm-fish',[(-.5,.325),(-.208,.159),(.025,.32),(.284,.256),(.5,.019),
                           (.324,-.221),(.079,-.317),(-.204,-.174),(-.5,-.312)])
    badge(k,'rhythm-bolt',[(.014,.505),(.385,.505),(.142,.118),(.421,.118),
                           (-.188,-.519),(-.097,-.092),(-.409,-.092)])
    lanes = [(0xff7692,0x922950,'gem-heart'), (0xffd84e,0xa75d29,'gem-star'),
             (0x67e3cf,0x256383,'rhythm-fish'), (0xb8a2ff,0x633db7,'rhythm-bolt')]

    pedestal(k,'prizeneon')
    k.lathe('rhythm-seat',[(.5,-.5),(.5,.203),(.434,.5)],18)
    keys = casting(.808,.18,-.335)
    keys('gem-pill', ink, 0,0,-.059, 1.787,.58,.437)
    keys('gem-pill', gold, 0,0,.109, 1.794,.573,.211)
    keys('gem-pill', iris, 0,0,.172, 1.721,.505,.162)
    waveform = ((.131,.212,.246),(.169,.112,.185),(.291,.215,.13),(.117,.193,.102))
    for i,(light,dark,shape) in enumerate(lanes):
        x = (i-1.5)*.418
        keys('rhythm-seat',dark,x,0,.258, .388,.121,rx=HALF)
        keys('gem-dial',light,x,0,.325, .344,.108,rx=HALF)
        keys(shape,dark,x,0,.382, .215,.215,.046)
        if shape == 'rhythm-fish':
            keys('gem-dot',light,x+.04,.018,.405,.024)
        for j,h in enumerate(waveform[i]):
            keys('gem-box',light,(i*3+j-5.5)*.108,h*.5-.081,-.278, .078,h,.045)
    part('gem-dial',ink,0,.546,.056, 1.523,.145,.556)
    for side in (-1,1):
        part('gem-pill',amber,side*.418,1.107,.063, .197,.339,.331,rz=-side*.441)
        part('gem-pill',gold,side*.418,1.123,.063, .118,.331,.351,rz=-side*.441)

    # A gilded, grooved pressing with fan-shaped reflections, a singing
    # enamel label, and a raised pair of notes on the reverse.
    record = casting(1.878,-.02,-.142)
    k.lathe('rhythm-record',[(.471,-.5),(.5,-.314),(.5,.314),(.471,.5)],48)
    record('rhythm-record',gold,0,0,0, 1.688,.196,rx=HALF)
    record('rhythm-record',amber,0,0,0, 1.707,.107,rx=HALF)
    arc('rhythm-groove',[(.486,-.5),(.5,-.5),(.5,.5),(.486,.5)],44,smooth=False)
    for size in (1.512,1.287,1.073):
        record('rhythm-groove',amber,0,0,0, size,size,.209)
    arc('rhythm-glow',[(.431,-.5),(.79,-.5),(.79,.5),(.431,.5)],5,length=.281,smooth=False)
    arc('rhythm-flash',[(.473,-.5),(.706,-.5),(.706,.5),(.473,.5)],2,length=.095,smooth=False)
    for a in (.479,.479+PI):
        record('rhythm-glow',gleam,0,0,0, 1,1,.221,rz=a)
        record('rhythm-flash',gleam,0,0,0, 1,1,.222,rz=a+.333)
    record('gem-dial',ink,0,0,0, .868,.281,rx=HALF)
    record('gem-dial',iris,0,0,.128, .765,.067,rx=HALF)
    arc('rhythm-smile',[(.048,-.025),(.105,-.025),(.105,.025),(.048,.025)],9,.139,PI-.278)
    for s in (-1,1):
        record('rhythm-smile',gleam,s*.161,.003,.175)
        record('gem-drop',blush,s*.241,-.054,.165, .108,.059,.043)
    record('gem-drop',ink,0,-.105,.166, .203,.18,.081)
    record('gem-drop',coral,0,-.144,.188, .142,.089,.048)
    record('gem-dot',pearl,0,.038,.171, .066,.066,.055)
    for s in (-1,1):
        x = .139*s
        record('gem-drop',foam,x-.044,-.108+s*.035,-.144, .179,.134,.057,rz=.29)
        record('gem-box',foam,x+.019,.047+s*.035,-.153, .048,.29,.047)
    record('gem-box',foam,.019,.17,-.158, .33,.085,.056,rz=.246)

    # A suede headband arches clear of the pressing. The ear cups have
    # brass swivels with tiny star seals visible from the side.
    arc('rhythm-band',[(.9,-.073),(.927,-.106),(.97,-.106),(.997,-.073),
                       (.997,.073),(.97,.106),(.927,.106),(.9,.073)],30,-.026,PI+.052)
    record('rhythm-band',iris,0,0,0)
    record('rhythm-band',lilac,0,0,0, 1.015,1.015,.305)
    for s in (-1,1):
        record('gem-pill',ink,.817*s,0,0, .228,.596,.489)
        record('gem-pill',grape,.94*s,0,0, .211,.504,.442)
        record('gem-pill',lilac,.929*s,0,0, .048,.519,.456)
        record('gem-dial',gold,1.047*s,0,0, .301,.073,rz=HALF)
        record('rhythm-seat',iris,1.076*s,0,0, .235,.034,rz=-s*HALF)
        record('gem-star',gleam,1.093*s,0,0, .163,.163,.03,ry=s*HALF)

    pedestal(k,'prizemoon')
    tangerine, sun, apricot = 0xff802e, 0xffac39, 0xffcb73
    ocean, aqua, sea = 0x224c85, 0x28abc0, 0x86f7e3
    # A leaning, ribbon-like comet trail curves behind the planet. Its
    # base emerges from the plinth like a tiny observatory arm.
    def trail(u,radius,dz=0):
        t = -1.625+3.636*u
        r = radius+.036*u
        return r*cos(t),1.595+(r+.09)*sin(t),-.292+.415*u*u-.6*sin(PI*u)+dz

    def wake(key,tint,radius,width,depth):
        rows = []
        for i in range(35):
            u = i/34
            a = width*(.227+.773*u*u)
            rows.append([trail(u,radius+a*cos(v),depth*sin(v)) for v in (TAU*j/8 for j in range(8))])
        sweep(k, key,rows)
        part(key,tint,0,0,0,1)

    wake('rhythm-comet',aqua,.955,.119,.078)
    wake('rhythm-tail',gold,.817,.062,.058)
    part('gem-star',amber,-.469,2.56,.143, .642,.642,.187,rz=.186)
    part('gem-star',gleam,-.469,2.56,.227, .544,.544,.124,rz=.186)
    for sign in (-1,1):
        part('gem-dot',ink,-.469+sign*.065,2.563,.288, .039,.069,.036)
    part('gem-dot',coral,-.469,2.51,.292, .05,.044,.025)

    # Flecks of light in the wake show the direction of travel.
    badge(k,'rhythm-spark',[(0,.553),(.132,.129),(.46,.0),(.132,-.129),
                            (.0,-.553),(-.132,-.129),(-.46,0),(-.132,.129)])
    for u,size in [(.744,.171),(.846,.109)]:
        part('rhythm-spark',pearl,*trail(u,.955,.08),size,size,.046,ry=.557,rz=.247)
        part('rhythm-spark',pearl,*trail(u,.935,-.077),size*.71,size*.71,.041,ry=.557,rz=.247)
    part('gem-star',gold,-.469,2.56,.051, .52,.52,.075,rz=.186)
    part('rhythm-spark',gleam,-.469,2.56,.005, .169,.169,.052,rz=.186)

    # Latitude bands follow the planet's axial tilt. A gilded double
    # orbit surrounds the same axis, set nearly edge-on to the smile.
    cy, radius, tip, lean = 1.533,.716,.251,.315
    def zone(key,col,a,b,n,r):
        k.lathe(key,[(r*cos(t),r*sin(t)) for t in (a+j*(b-a)/n for j in range(n+1))],32)
        part(key,col,0,cy,0,1,rx=tip,rz=lean)
    zone('rhythm-world',tangerine,-.68,1.054,10,radius)
    zone('rhythm-pole',sun,1.033,1.551,4,radius+.006)
    zone('rhythm-cloud',apricot,.857,.969,2,radius+.008)
    zone('rhythm-dusk',0xe5592b,-1.533,-.651,6,radius+.003)
    zone('rhythm-sky',sun,-.576,-.437,2,radius+.007)

    # Two sweeping clouds and an oval storm on the night side.
    for i,(tint,latitude,start,span,width) in enumerate(
            [(sun,.491,.041,2.704,.076),(apricot,.654,.471,2.618,.035)]):
        key = 'rhythm-wind'+str(i)
        rows = []
        for j in range(25):
            t = start+span*j/24
            a = width*min(1,sqrt(min(j+.1,24.1-j)/1.8))
            edge = radius+.013-.019*(abs(j-12)/12)**16
            rows.append([(r*cos(lat)*cos(t),r*cos(lat)*sin(t),r*sin(lat))
                         for r,lat in [(radius-.021,latitude-a),(edge,latitude-a),
                                       (edge,latitude+a),(radius-.021,latitude+a)]])
        sweep(k, key,rows)
        part(key,tint,0,cy,0,1,rx=tip-HALF,ry=-lean)
    storm = casting(cy,0,.455)
    for z,w,h,d,col in [(-.694,.437,.224,.126,sun),(-.723,.326,.151,.092,0xe5592b),
                        (-.756,.161,.074,.05,apricot)]:
        storm('gem-drop',col,.019,0,z,w,h,d,rz=.334)
    storm('gem-drop',apricot,.286,.102,-.642,.138,.071,.073,ry=-.436,rz=.303)
    storm('gem-dot',gleam,.35,.17,-.602,.057)

    arc('rhythm-orbit',[(.645,-.032),(1.037,-.032),(1.062,-.014),
                        (1.062,.014),(1.037,.032),(.645,.032)],52)
    arc('rhythm-ribbon',[(.817,-.036),(.977,-.036),(.977,.036),(.817,.036)],52,smooth=False)
    off = -.154
    for key,c in [('rhythm-orbit',gold), ('rhythm-ribbon',ocean)]:
        part(key,c,-off*sin(lean),cy+off*cos(lean)*cos(tip),off*cos(lean)*sin(tip),
             1,rx=tip-HALF,ry=-lean)
    for a in (1.35,1.971,2.592,4.496,5.117,5.738):
        x, z, y = .894*cos(a), .894*sin(a), off+.036
        up = x*sin(lean)+y*cos(lean)
        part('rhythm-spark',gleam,x*cos(lean)-y*sin(lean),cy+up*cos(tip)-z*sin(tip),
             up*sin(tip)+z*cos(tip),.135,.128,.018,rx=tip-HALF,ry=-lean,rz=-a)
    for s in (-1,1):
        part('gem-drop',ink,.226*s,cy+.17,.661, .129,.185,.109,rx=-.24,ry=s*.29)
        part('gem-dot',pearl,.226*s-.016,cy+.204,.703, .039)
        part('gem-drop',coral,.356*s,cy+.064,.62, .179,.083,.058,ry=s*.53)
    part('gem-drop',ink,0,cy+.039,.714, .148,.149,.074)
    part('gem-drop',blush,0,cy+.012,.743, .089,.064,.029)

    # Nest of clouds and a small satellite seen over the near ring.
    k.lathe('rhythm-pearl',[(.5*cos(t),.5*sin(t)) for t in ((i-4)*.387 for i in range(9))],18)
    for x,y,z,d in [(-.529,.673,.058,.449),(-.213,.787,-.126,.676),(.155,.729,.14,.639),
                    (.471,.681,-.009,.492),(-.212,.67,.244,.419),(-.032,.636,-.257,.354)]:
        part('rhythm-pearl' if d>.5 else 'gem-drop',pearl,x,y,z,d)
    part('gem-orb',0xabe2f2,0,.554,0, 1.5,.251,1.042)
    part('gem-star',gold,-.206,.708,.439,.274,.274,.095,rz=.281)
    part('rhythm-spark',amber,.164,.652,.443,.145,.145,.056)

    part('rhythm-pearl',aqua,.82,1.703,.45, .321)
    part('gem-drop',sea,.882,1.773,.565,.109)


def footprints(k):
    """Enclose both levels of detail, with the pivot at the center of the base."""
    for key, model in k.models.items():
        lo, hi = [1e6]*3, [-1e6]*3
        for shape, _, x,y,z, w,h,d, rx,ry,rz, _ in model['parts']:
            matrix = (Matrix.Translation((x,y,z)) @ Matrix.Rotation(rx,4,'X') @
                      Matrix.Rotation(ry,4,'Y') @ Matrix.Rotation(rz,4,'Z') @
                      Matrix.Diagonal((w,h,d,1)))
            for meshes in (k.meshes, k.distance):
                if shape not in meshes:
                    continue
                vertices = meshes[shape][0]
                for j in range(0,len(vertices),3):
                    v = matrix @ Vector(vertices[j:j+3])
                    for i in range(3):
                        lo[i] = min(lo[i],v[i])
                        hi[i] = max(hi[i],v[i])
        width, depth = [ceil(200*max(-lo[i],hi[i]))/100 for i in (0,2)]
        height = ceil(100*hi[1])/100
        assert abs(lo[1]) < 1e-5 and max(width,depth) <= 2.25, (key,lo,hi)
        model['spec'][1:4] = [width,depth,height]
        print(key, model['spec'])


def make_kit():
    kit = Kit('prizes')
    profiles(kit)
    coast(kit)
    wild(kit)
    cafe(kit)
    rhythm(kit)
    assert set(kit.models) == set(PRIZES)
    kit.models = {key: kit.models[key] for key in PRIZES}
    footprints(kit)
    return kit


if __name__ == '__main__':
    kit = make_kit()
    kit.save()
    kit.proofs(dim=576, samples=8)
