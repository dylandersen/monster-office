"""Fourteen little keepsakes for Monster Office.

Run in background Blender with --factory-startup -P handheld.py. Add
-- --renders for turnarounds. The local hand grip is the bounds center.
X is right, Y is up and Z faces the camera. Distances are Android units.
"""
import sys
from functools import partial
from math import asin, atan2, cos, sin, sqrt
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atelier import Kit, HALF, PI, TAU, bpy, bmesh

WIDTH = {
    'pad': .73, 'mug': .42, 'bento': .83, 'board': .61, 'slate': .81,
    'camera': .63, 'bloom': .58, 'tunes': .91, 'scoop': .33, 'slice': .51,
    'mic': .24, 'build': .46, 'uke': 1.10, 'sketch': .59,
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


def profiles(k):
    # The small relief pieces keep a light profile even in a close-up.
    k.bevel('pocket-block', .082, 1)
    for name, sides in [('pocket-pin', 8), ('pocket-dial', 18)]:
        k.lathe(name, [(.408,-.5),(.5,-.398),(.5,.398),(.408,.5)], sides)
    k.bevel('pocket-pill', .205, 2)

    # Build rings in a fixed order. Blender's UV operator can change the
    # export's vertex order and pole normals across otherwise identical runs.
    for name, n, m in [('pocket-dot', 8, 4), ('pocket-drop', 12, 6), ('pocket-scoop', 32, 16)]:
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

    def icon(name, points):
        n = len(points)
        vertices = [(x*s,-z,y*s) for z,s in [(-.5,.918),(-.251,1),(.251,1),(.5,.918)] for x,y in points]
        faces = [tuple(reversed(range(n))), tuple(range(3*n,4*n))]
        for j in range(3):
            for i in range(n):
                a = j*n+i
                b = j*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
        mesh = closed_mesh(name, vertices, faces)
        k._put(name,bpy.data.objects.new(name,mesh),False)

    icon('pocket-star',[(sin(i*PI/5)*r,cos(i*PI/5)*r) for i,r in enumerate([.518,.283]*5)])
    icon('pocket-heart',[(16*sin(t)**3/32,(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+2.54)/29.5)
                         for t in (i*TAU/24 for i in range(24))])


def fit(k):
    """Center the visible mesh, avoiding offsets from an asymmetric handle or neck."""
    for name, model in k.models.items():
        parts = model['parts']
        lo, hi = [1e6]*3, [-1e6]*3
        tris = 0
        for shape, color, x, y, z, w, h, d, rx, ry, rz, finish in parts:
            p, _, indices = k.distance.get(shape, k.meshes[shape])
            tris += len(indices)//3
            rotation = Matrix.Rotation(rx,3,'X') @ Matrix.Rotation(ry,3,'Y') @ Matrix.Rotation(rz,3,'Z')
            for a, b, c in zip(p[::3],p[1::3],p[2::3]):
                v = rotation @ Vector((a*w,b*h,c*d))
                for i, delta in enumerate((x,y,z)):
                    lo[i] = min(lo[i],v[i]+delta)
                    hi[i] = max(hi[i],v[i]+delta)
        center = [(u+v)*.5 for u,v in zip(lo,hi)]
        size = WIDTH[name] / (hi[0] - lo[0])
        for ob, part in zip(k.groups[name].objects, parts, strict=True):
            for j in range(3):
                part[2+j] = round((part[2+j]-center[j])*size, 6)
                part[5+j] = round(part[5+j]*size, 6)
            ob.location = part[2], -part[4], part[3]
            ob.scale = part[5], part[7], part[6]
        print(name, len(parts), 'parts,', tris, 'compact tris, W H D',
              [round((b-a)*size,4) for a,b in zip(lo,hi)])


def tech(k):
    """Pocket electronics. All controls face the viewer along positive Z."""
    ink, navy, iris, violet = 0x1d203e, 0x29335d, 0x584db3, 0x8875e8
    cream, white, gold, honey = 0xffecc3, 0xfff8e6, 0xffbc30, 0xff9641
    coral, melon, blush, ruby = 0xfc4856, 0xfc688c, 0xffa7b4, 0xb33564
    jade, teal, mint, sky = 0x115363, 0x1eada1, 0x53edd1, 0x76e1fc
    part, roundbox = k.part, k.round
    block = partial(part, 'pocket-block')

    # Broad dial faces only need a rolled edge on the exposed side.
    k.lathe('tech-dial', [(.5,-.5),(.5,.209),(.435,.5)], 30)
    k.bevel('tech-case', .105, 3)

    casing = partial(part, 'tech-case')

    def surface(y0,z0,tilt):
        # Lay the artwork flat, then incline it with the screen or print.
        def layer(shape,c,x,y,z,w,h,d,spin=0,flip=0):
            part(shape,c, x,y0+y*cos(tilt)-z*sin(tilt),z0+y*sin(tilt)+z*cos(tilt),
                 w,h,d,rx=tilt+spin,ry=flip)
        return layer

    def disc(c, x, y, z, diameter, thickness):
        key = 'tech-dial' if diameter>.19 else 'pocket-dial'
        part(key, c, x,y,z, diameter,thickness,diameter, rx=HALF)

    def pin(c, x, y, z, diameter, thickness):
        part('pocket-pin', c, x,y,z, diameter,thickness,diameter, rx=HALF)

    drop = partial(part, 'pocket-drop')

    def casting(key, outline, radius):
        # Ease just the rim on each end of an extrusion. Its top and bottom
        # stay flat, with a smooth transition all the way around the grips.
        n = len(outline)
        vertices = [(x,-z,y) for z in (-.07,.07) for x,y in outline]
        faces = [tuple(range(n)),tuple(range(n,2*n))]
        for i in range(n):
            j = (i+1)%n
            faces.append((i,j,n+j,n+i))
        mesh = bpy.data.meshes.new(key)
        mesh.from_pydata(vertices, [], faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        rim = [e for e in bm.edges if abs(e.verts[0].co.y-e.verts[1].co.y)<.001]
        bmesh.ops.bevel(bm, geom=rim, offset=radius, segments=2, affect='EDGES')
        for v in bm.verts:
            v.co.y /= .14
        bm.normal_update()
        bm.to_mesh(mesh)
        bm.free()
        for f in mesh.polygons:
            f.use_smooth = abs(f.normal.y)<.999
        k._put(key, bpy.data.objects.new(key,mesh), False)

    # Indigo split-shell controller, with a stripe of sea glass around the
    # seam. The grips flare from the thumb rests in one curved moulding.
    half = [(.142,.208),(.198,.219),(.252,.24),(.314,.243),(.374,.222),
            (.417,.184),(.447,.132),(.466,.054),(.493,-.132),(.5,-.193),
            (.491,-.244),(.47,-.279),(.437,-.303),(.393,-.311),(.353,-.304),
            (.309,-.281),(.272,-.245),(.209,-.165),(.166,-.135),(.113,-.126)]
    casting('tech-grip', half+[(-x,y) for x,y in reversed(half)], .024)
    cross = [(-.034,.112),(.034,.112),(.034,.034),(.112,.034),(.112,-.034),
             (.034,-.034),(.034,-.112),(-.034,-.112),(-.034,-.034),
             (-.112,-.034),(-.112,.034),(-.034,.034)]
    casting('tech-cross', cross, .009)

    k.start('pad')
    part('tech-grip', 0x342d71, 0,0,-.056, .999,.999,.13)
    part('tech-grip', mint, 0,0,.004, 1.005,1.005,.04)
    part('tech-grip', iris, 0,0,.064, 1,1,.112)
    for side in (-1,1):
        x = .273*side
        roundbox(ink, x,.222,-.039, .185,.095,.104, rz=-side*.071)
        disc(ink, x,.054,.122, .304,.039)
        # Two analogue sticks on raised sockets and a ridge on each grip.
        disc(0x392d7e, .144*side,-.065,.128, .135,.039)
        disc(ink, .144*side,-.065,.158, .112,.052)
        disc(violet, .144*side,-.065,.183, .081,.02)
        block(mint, .377*side,-.184,.118, .118,.028,.026, rz=side*.384)
        for j in range(3):
            block(iris, .366*side,-.118+j*.047,-.121, .146,.021,.025, rz=side*.387)
    part('tech-cross', cream, -.273,.054,.155, 1,1,.052)
    for x,y,c in [(.273,.136,mint),(.355,.054,coral),(.273,-.028,gold),(.191,.054,sky)]:
        disc(c, x,y,.152, .096,.053)
    part('pocket-star', gold, 0,.116,.126, .121,.121,.026)
    for s in (-1,1):
        casing(white, .047*s,.021,.124, .064,.024,.024)
    casing(ink, 0,.051,-.117, .35,.187,.031)
    block(iris, 0,.05,-.129, .326,.158,.02)
    part('pocket-star', mint, 0,.049,-.139, .125,.125,.02)

    # A miniature postcard from the harbour, built in rows of flat enamel.
    # One flat-sided cuboid serves every run of like-coloured pixels.
    k.start('slate')
    bpy.ops.mesh.primitive_cube_add(size=1)
    k._put('tech-pixel', bpy.context.object, False)
    scene = (
        'SSSSSSSSSSSSSSSSSSSSSSSSSS',
        'SSSSSSSSSSSSSSNRRRRSSWWSSS',
        'SSSGGGSSSSSSSWNSSSSSWWWWWS',
        'SSGGGGGSSSSSWWNRSSSSSSSSSS',
        'TGGGGGGGTTTWWWNRRTTTTTTTTT',
        'TGGGGGGGTTWWWWNRRRTTTTTTTT',
        'TAAAAAAATWWWWWNRRRRTTTTTMM',
        'MYAAAAAYWWWWWWNRRRRRYMMMMM',
        'MMYYYYYWWWWWWWNRRRRRRMMMMM',
        'BBTTTBWWWWWWWWNRRRRRRBBBBB',
        'WBBBBBHHHHHHHHHHHHHHHTTTBB',
        'BBBTTNNNNNNNNNNNNNNNNNBBBB',
        'BBBDDDNNNNNNNNNNNNNNBWWBBB',
        'DDDTTTTTTDDDDBBBBDDDDDDBBB',
        'DDDDDDDDDDBBBDDDDTTTTDDDDD',
    )
    palette = dict(S=0x45bff1,T=0x81edd8,Y=0xffc796,G=0xffdb50,A=honey,
                   W=white,R=coral,M=0x6461af,B=0x00a5c3,D=0x1966aa,N=ink,H=gold)
    panel = surface(0,0,-.244)
    panel('tech-case', 0xff8e2d, 0,0,0, 1,.676,.114)
    panel('tech-case', gold, 0,0,.03, .989,.654,.089)
    panel('tech-case', ink, 0,0,.071, .932,.602,.048)
    panel('pocket-pin', navy, 0,.273,.095, .032,.012,.032, HALF)
    panel('pocket-pin', sky, 0,.273,.101, .014,.005,.014, HALF)
    width, height = len(scene[0]), len(scene)
    pitch = .033
    for j,row in enumerate(scene):
        assert len(row)==width
        i = 0
        while i<width:
            end = i+1
            while end<width and row[end]==row[i]:
                end += 1
            panel('tech-pixel',palette[row[i]], (i+end-width)*pitch/2, (height-1-2*j)*pitch/2,
                  .095, (end-i)*pitch,pitch,.008)
            i = end
    # Folding stand, matching rubber shoe and camera on the back.
    panel('pocket-block', ink, .37,.248,-.054, .156,.085,.041)
    for x in (.34,.4):
        panel('pocket-pin', sky, x,.248,-.073, .048,.019,.048, HALF)
    panel('tech-case', coral, .341,.332,.012, .124,.051,.066)
    casing(iris, 0,.075,-.077, .436,.088,.121)
    block(violet, 0,-.122,-.232, .39,.487,.056, rx=.665)
    part('pocket-heart', cream, 0,-.121,-.272, .207,.191,.034, rx=.665, ry=PI)
    casing(iris, 0,-.3053,-.38, .459,.066,.079)

    # Instant camera. The lens has a black enamel bezel, brass focus ring,
    # blue-tinted inner glass and a pair of reflected highlights.
    k.start('camera')
    roundbox(jade, 0,0,-.023, 1,.71,.358)
    roundbox(teal, 0,0,.07, .979,.686,.284)
    roundbox(0x65d9bf, 0,.189,.175, .899,.254,.116)
    casing(jade, -.294,.227,.221, .275,.151,.061)
    block(white, -.294,.227,.247, .239,.121,.042)
    for j in range(-2,3):
        block(cream, -.294+.041*j,.227,.268, .017,.095,.015)
    casing(jade, .313,.216,.217, .196,.142,.072)
    block(ink, .313,.216,.249, .148,.104,.039)
    block(sky, .291,.229,.268, .067,.04,.013)
    for j,c in enumerate((coral,gold,white)):
        block(c, .332-.045*j,-.117,.208, .044,.348,.027)
    # Shutter, power lamp and a rubberised grip.
    part('pocket-dial', ink, -.278,.348,.006, .217,.057,.217)
    part('pocket-dial', coral, -.278,.383,.006, .174,.072,.174)
    disc(cream, -.349,.015,.215, .119,.033)
    disc(coral, -.349,.015,.239, .084,.037)
    for j in range(3):
        block(jade, -.346,-.095-.05*j,.212, .142,.024,.031)
    for c,z,w,d in [(jade,.218,.484,.077),(cream,.261,.459,.059),
                    (navy,.304,.397,.095),(gold,.348,.349,.044),(ink,.378,.304,.051),
                    (0x304c7c,.397,.226,.041),(0x13203b,.417,.151,.022)]:
        disc(c, .022,-.022,z, w,d)
    drop(sky, -.028,.024,.425, .082,.06,.036, rz=.53)
    drop(white, .078,-.061,.424, .038,.035,.022)
    # A print of the same sailboat rolls out beneath the lens.
    casing(ink, 0,-.296,.206, .656,.079,.089)
    casting('tech-sail', [(-.5,-.5),(.5,-.5),(.5,.5)], .019)

    photo = surface(-.408,.28,-.354)
    photo('brick', white, 0,0,0, .514,.261,.026)
    photo('tech-pixel', 0x48c6f2, 0,.018,.014, .451,.163,.009)
    photo('pocket-dial', gold, -.104,.034,.02, .106,.009,.106, HALF)
    photo('tech-pixel', teal, 0,-.031,.0215, .446,.062,.011)
    photo('tech-sail', cream, .042,.049,.02, .097,.091,.011)
    photo('tech-sail', coral, .134,.046,.02, .076,.077,.011, flip=PI)
    photo('pocket-block', navy, .082,-.006,.0275, .214,.023,.009)
    casing(ink, 0,-.05,-.195, .708,.411,.036)
    block(jade, 0,-.051,-.211, .655,.359,.02)
    part('pocket-heart', cream, 0,-.052,-.223, .21,.193,.021, ry=PI)
    block(navy, -.259,.227,-.195, .202,.112,.042)
    block(sky, -.259,.227,-.214, .134,.069,.019)

    # Candy-pink tape deck with a sprung carry handle and stereo woofers.
    k.start('tunes')
    roundbox(ruby, 0,0,-.045, .982,.533,.247)
    roundbox(0xf5658c, 0,0,.043, 1,.549,.217)
    for side in (-1,1):
        x = .317*side
        block(ink, x,-.275,0, .163,.061,.193)
        block(ruby, x,.277,-.034, .1,.07,.129)
        casing(navy, x,.363,-.036, .058,.205,.076)
        # The speaker cones stand proud of the cream surrounds.
        for c,z,w,d in [(ruby,.147,.333,.046),(cream,.17,.311,.049),
                        (ink,.191,.27,.052),(0x454274,.215,.213,.045),
                        (ink,.236,.126,.026)]:
            disc(c, x,-.043,z, w,d)
        drop(mint, x,-.043,.248, .087,.087,.046)
        for j in range(3):
            block(0x76285c, x,-.124+.079*j,-.166, .22,.026,.025)
    casing(navy, 0,.462,-.036, .685,.063,.077)
    casing(cream, 0,.462,-.036, .405,.085,.092)
    # Tape well with a pair of reels, a central head opening and a label.
    block(ruby, 0,-.089,.148, .293,.231,.043)
    block(cream, 0,-.089,.174, .264,.207,.035)
    block(honey, 0,-.032,.192, .24,.061,.013)
    block(ink, 0,-.099,.197, .228,.076,.02)
    for side in (-1,1):
        pin(cream, .073*side,-.099,.212, .054,.02)
        pin(navy, .073*side,-.099,.224, .023,.009)
    block(ruby, 0,-.166,.192, .132,.042,.012)
    # Tuner window with a bouncing equaliser and a knob at each end.
    casing(ink, 0,.179,.148, .598,.116,.055)
    for j,h in enumerate((.031,.058,.074,.046,.067,.029,.061,.082,.05,.034,.067)):
        block(mint if j<7 else gold if j<9 else coral, (j-5)*.049,.137+h/2,.175, .029,h,.012)
    for s in (-1,1):
        disc(cream, s*.383,.173,.15, .101,.062)
        block(ruby, s*.383,.173,.182, .018,.056,.011, rz=-.54)
    for i,c in enumerate([coral,cream,cream,mint]):
        block(c, (i-1.5)*.087,.279,.078, .075,.055,.09)
    block(ink, 0,-.063,-.163, .283,.173,.024)
    part('pocket-star', gold, 0,-.06,-.178, .138,.138,.024, ry=PI)


def food(k):
    """Break-time treats. Each whole serving travels as a single rigid prop."""
    milk, cream, butter = 0xfffbed, 0xfff0c2, 0xffdf79
    peach, honey, caramel = 0xffc577, 0xf9a025, 0xba6129
    cocoa, coffee, cherry = 0x5d3027, 0x8a4825, 0xdb293f
    blush, pink, red = 0xffb3ac, 0xff7294, 0xdf4937
    teal, mint, matcha = 0x19706f, 0x7ee4c4, 0x87c94a
    leaf, seaweed = 0x32854d, 0x18373b
    part = k.part
    dial = partial(part, 'pocket-dial')
    drop = partial(part, 'pocket-drop')
    dot = partial(part, 'pocket-dot')
    block = partial(part, 'pocket-block')

    def press(name, outline, rings):
        """Extrude a closed outline with a rolled top and bottom edge."""
        n = len(outline)
        points = [(x*s,y*s,z) for z,s in rings for x,y in outline]
        last = len(points)-n
        faces = [tuple(reversed(range(n))),tuple(range(last,last+n))]
        for j in range(len(rings)-1):
            for i in range(n):
                a,b = i+j*n,(i+1)%n+j*n
                faces.append((a,b,b+n,a+n))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(points,[],faces)
        k._put(name,bpy.data.objects.new(name,mesh))

    # A dipped stoneware cup. The inset rim, coffee and milk all have
    # different heights, so the foam still reads from a shallow angle.
    k.start('mug')
    k.lathe('food-cup',[(.278,-.5),(.326,-.497),(.336,-.474),(.344,-.437),
                        (.405,-.388),(.46,-.276),(.486,-.104),(.50,.436),
                        (.496,.482),(.478,.50),(.446,.50),(.425,.479),
                        (.419,.454),(.417,.374)],32)
    part('food-cup',honey,0,.349,0,.798,.698,.798)
    part('wheel',honey,-.418,.376,0,.521,.558,.473,rx=HALF)
    dial(caramel,0,.034,0,.564,.062)
    dial(cream,0,.658,0,.691,.035)
    dial(coffee,0,.664,0,.636,.029)
    # Milk rosetta: three opposed pairs of leaves and a heart at the crown.
    wing = [(.166,-.451),(.31,-.342),(.431,-.133),(.485,.111),(.5,.337),
            (.477,.473),(.435,.5),(.397,.437),(.367,.301),(.292,.139),(.166,-.008)]
    press('food-rosetta',[(0,-.5),*wing,(0,-.114),*((-x,y) for x,y in reversed(wing))],
          [(-.5,.965),(.149,1),(.5,.979)])
    for j,(z,w,d) in enumerate(((-.062,.462,.128),(.04,.408,.107),(.139,.309,.103))):
        part('food-rosetta',cream,0,.676+j*.001,z,w,.013,d)
    drop(cream,0,.679,.068,.048,.017,.352)
    part('pocket-heart',cream,0,.679,-.136,.29,.233,.013,rx=-HALF)
    for x,z,w in ((.209,.139,.044),(.172,.189,.026),(-.191,-.181,.04)):
        dot(cream,x,.679,z,w,.012,w)
    for side in (-1,1):
        part('pocket-heart',caramel,0,.346,.386*side,.353,.311,.048,ry=0 if side>0 else PI)
        part('pocket-heart',milk,0,.357,.409*side,.308,.269,.046,ry=0 if side>0 else PI)

    # Black lacquer bento with a lifted rim, two nigiri, two maki,
    # pickled ginger and a dab of wasabi. The chopsticks clip onto the lid rail.
    k.start('bento')
    k.box(seaweed,0,.076,0,1,.152,.711)
    k.box(red,0,.111,0,1.019,.079,.727)
    k.box(honey,0,.079,0,1.022,.021,.73)
    k.box(seaweed,0,.154,0,1.023,.044,.733)
    block(0xa9322d,0,.176,0,.966,.021,.665)
    for s in (-1,1):
        block(red,s*.486,.186,0,.043,.052,.706)
        block(red,0,.186,.335*s,.962,.052,.044)
    block(seaweed,.009,.19,0,.038,.057,.656)
    block(seaweed,.247,.19,-.018,.458,.046,.036)
    # Salmon belly with diagonal marbling, draped over rice.
    for z in (.134,-.129):
        k.round(milk,-.234,.245,z,.379,.133,.213)
    k.round(0xfa6642,-.234,.322,.134,.411,.085,.219)
    for i in (-1,0,1):
        block(0xffc49c,-.233+i*.098,.359,.133,.031,.014,.207,ry=-.473)
    for x,y,a in ((-.37,.251,.346),(-.299,.228,-.1),(-.164,.254,-.513),(-.115,.223,.398)):
        dot(cream,x,y,.234,.066,.04,.032,rz=a)
    k.round(0xffbc27,-.236,.337,-.129,.412,.101,.211)
    block(seaweed,-.235,.305,-.129,.09,.184,.22)
    # Tilt the cut faces toward the street so they show at camera height.
    for i,x in enumerate((.142,.351)):
        a = .306
        for color,r,y,h in ((seaweed,.193,0,.169),(milk,.154,.07,.045),
                            (red if i else peach,.091,.093,.02)):
            dial(color,x,.284+y*cos(a),.123+y*sin(a),r,h,r,rx=a)
        dot(matcha,x+.029,.382,.16,.058,.04,.043)
    for j in range(5):
        a = j*TAU/5
        drop(blush if j%2 else 0xff899b,.135+.05*sin(a),.236,-.151+.05*cos(a),
             .086,.123,.115,ry=a,rx=.237)
    drop(cream,.135,.26,-.151,.077,.096,.077)
    for i in (-1,0,1):
        drop(matcha if i else leaf,.337+i*.041,.235,-.149,.112,.163,.145,rz=-i*.602)
    for j in (0,1):
        z = -.256-.065*j
        part('pocket-pin',peach,0,.239,z,.048,1.088,.048,rz=HALF)
        part('pocket-pin',cherry,.439,.239,z,.061,.222,.061,rz=HALF)
        part('pocket-pin',butter,.363,.239,z,.064,.026,.064,rz=HALF)

    # A hand-rolled sugar cone. Raised diamonds share one little casting.
    k.start('scoop')
    points,faces = [],[]
    for row in range(7):
        for j in range(10):
            start = len(points)
            angle = (j+.5*(row%2))*TAU/10
            for da,dy,h in ((0,-.087,.004),(.256,0,.004),(0,.087,.004),
                            (-.256,0,.004),(0,0,.045),(0,0,-.052)):
                a = angle+da
                y = -.304+row*.111+dy
                r = .06+.44*(y+.46)/.9+h
                points.append((r*cos(a)*.98,r*sin(a)*.98,y))
            for n in range(4):
                u,v = start+n,start+(n+1)%4
                faces.extend(((u,v,start+4),(v,u,start+5)))
    mesh = bpy.data.meshes.new('food-waffle')
    mesh.from_pydata(points,[],faces)
    k._put('food-waffle',bpy.data.objects.new('food-waffle',mesh))
    part('cone',caramel,0,.546,0,.846,1.092,.846,rx=PI)
    part('food-waffle',peach,0,.546,0,.863,1.092,.863)
    dial(honey,0,1.055,0,.86,.103)
    part('pocket-scoop',mint,0,1.23,0,.946,.848,.933)
    part('pocket-scoop',pink,.056,1.817,0,.831,.781,.839)
    # Each scalloped edge sits just outside the scoop behind it.
    for j in range(8):
        a = j*TAU/8
        dot(mint,.412*cos(a),1.124+.027*sin(3*a),.4*sin(a),.205,.221,.204)
        dot(cocoa,.443*cos(a+.131),1.337+.062*sin(5*a),.433*sin(a+.131),.087)
        dot(pink,.056+.334*cos(a),1.638+.024*sin(5*a),.331*sin(a),.182,.179,.182)
    for j in range(11):
        a,b = 2.39996*j,.023+j*.106
        block((milk,teal,butter)[j%3],.056+.412*cos(a)*cos(b),1.817+.38*sin(b),
              .411*sin(a)*cos(b),.056,.121,.055,rx=.55*cos(a),rz=.891*sin(2*a))
    drop(cherry,.071,2.205,0,.272,.261,.266)
    part('pocket-pin',leaf,.121,2.343,0,.047,.172,.047,rz=-.451)
    drop(leaf,-.005,2.345,0,.185,.075,.109,rz=-.337)

    # A wedge of layered birthday sponge on a mint and gold saucer.
    # Its curved back is wider than the tip, with a soft bevel on each cut.
    k.start('slice')
    edge = [(-.493,-.021),(-.47,-.04),(.239,-.488),(.263,-.498),
            (.291,-.486),(.356,-.401),(.43,-.285),(.482,-.143)]
    section = [(-.5,0),*edge,(.5,0),*((x,-y) for x,y in reversed(edge))]
    rings = [(-.5,.96),(-.468,.99),(-.375,1),(.375,1),(.468,.99),(.5,.96)]
    press('food-slice',section,rings)
    k.lathe('food-berry',[(.062,-.5),(.193,-.434),(.366,-.206),(.49,.088),
                          (.5,.248),(.411,.429),(.224,.5)],12)
    k.lathe('food-saucer',[(.31,-.5),(.351,-.44),(.394,-.196),(.483,.165),(.498,.34),
                           (.485,.5),(.458,.5),(.39,.158),(.341,.121)],24)
    dial(honey,0,.034,0,.681,.067)
    part('food-saucer',mint,0,.108,0,1.084,.166)
    for c,y,h,w in ((peach,.194,.139,.844),(milk,.283,.052,.856),(cherry,.332,.062,.854),
                    (milk,.381,.043,.856),(peach,.452,.117,.84),(cocoa,.528,.072,.872)):
        part('food-slice',c,0,y,0,w,h,w*.762)
    # Drops of ganache, piped cream, strawberry and a striped candle.
    for s in (-1,1):
        for j in range(4):
            x = -.287+j*.143
            z = (x+.419)*.481
            h = .151 if j%2 else .106
            part('food-berry',cocoa,x,.561-h*.5,z*s,.109,h,.076,ry=-s*.471,rz=PI)
    for z in (-.17,0,.17):
        part('food-berry',milk,.25-z*z*2,.613,z,.185,.148,.183,rz=PI-.159)
    drop(milk,-.194,.584,0,.266,.137,.209)
    part('food-berry',cherry,-.179,.704,0,.226,.264,.224,rz=.161)
    for i in range(5):
        a = i*TAU/5
        dot(leaf,-.198+.045*sin(a),.822,.045*cos(a),.082,.052,.146,ry=a,rx=.185*cos(a),rz=-.185*sin(a))
    for s in (-1,1):
        for j in (-1,0,1):
            dot(butter,-.19+.063*j,.75 if j else .686,.08*s,.025,.037,.033)
    dial(0x3687a8,.066,.758,0,.098,.417)
    for j in range(3):
        dial(milk,.066,.639+j*.114,0,.105,.044)
    part('food-berry',0xff831f,.076,1.051,0,.136,.209,.134,rz=PI-.197)
    part('food-berry',butter,.071,1.024,.039,.089,.143,.082,rz=PI-.197)


def craft(k):
    # A flower wrapping, a studio sketch and the producer's checklist.
    navy, ink, teal, aqua, mint = 0x233358, 0x292745, 0x057578, 0x25ccbc, 0x9aecdd
    milk, cream, honey, gold, brass = 0xfffdf0, 0xffeac1, 0xffd653, 0xf7a021, 0xb95a23
    coral, rouge, blush, lilac = 0xff575e, 0xbd364f, 0xff99a7, 0x8969cd
    leaf, apple, pine = 0x46ac58, 0x9bd94c, 0x126958
    part = k.part
    block = partial(part, 'pocket-block')
    drop = partial(part, 'pocket-drop')
    dot = partial(part, 'pocket-dot')

    def disc(c, x, y, z, width, depth):
        part('pocket-dial', c, x, y, z, width, depth, width, rx=HALF)

    def rod(c, a, b, d):
        a, b = Vector(a), Vector(b)
        v = b-a
        part('pocket-pin', c, *((a+b)*.5), d, v.length, d, rx=atan2(v.z,v.y), rz=asin(-v.x/v.length))

    def profile(name, vertices, faces):
        mesh = closed_mesh(name, [(x,-z,y) for x,y,z in vertices], faces)
        k._put(name, bpy.data.objects.new(name, mesh))

    # A flared paper sleeve with folded side points. Its upper lip drops
    # away under the forward bloom, while the back shields the stems.
    n = 20
    points, faces = [], []
    for j,(r,y) in enumerate([(.077,-.528), (.133,-.375), (.188,-.267), (.365,.106), (.343,.094), (.158,-.253)]):
        for i in range(n):
            a = TAU*i/n
            lip = .179*abs(sin(a))-.202*cos(a) if j in (3,4) else 0
            points.append((r*sin(a), y+lip, r*.79*cos(a)))
            if j:
                u, v = (j-1)*n+i, (j-1)*n+(i+1)%n
                faces.append((u,v,v+n,u+n))
    faces.extend([tuple(reversed(range(n))), tuple(range(5*n,6*n))])
    profile('craft-paper', points, faces)

    # The lighter outer flap crosses the V diagonally. Re-use the same
    # radial stations as the wrapper so the two sheets lie flush.
    points, faces = [], []
    for i in range(12):
        a = TAU*(i-4)/n
        t = .12 + .84 * (i/11)**.89
        top = -.267 + t*(.373 + .179*abs(sin(a))-.202*cos(a))
        rim = .188 + t*.177
        for r, y in [(.179,-.315), (rim+.012,top), (rim-.014,top), (.153,-.315)]:
            points.append((r*sin(a), y, r*.79*cos(a)))
        if i:
            for j in range(4):
                u, v = (i-1)*4+j, (i-1)*4+(j+1)%4
                faces.append((u,v,v+4,u+4))
    faces.extend([(0,1,2,3),(47,46,45,44)])
    profile('craft-fold', points, faces)

    k.start('bloom')
    part('craft-paper', 0xffce88, 0,0,0, 1)
    part('craft-fold', cream, 0,0,0, 1)
    for i in (-1,0,1):
        rod(pine if i else leaf,(i*.052,-.594-.029*i,.014*i),(i*.012,-.38,0),.049)
    for x,y,z,w,h,r,c in [
        (-.33,.046,-.024,.186,.469,1.03,leaf),
        (.318,.051,-.018,.191,.447,-.977,apple),
        (-.244,.44,-.112,.215,.474,.768,apple),
        (.296,.416,-.105,.207,.437,-.726,leaf),
    ]:
        drop(c,x,y,z,w,h,.099,rz=r)
    # The petal plane, centre and back all turn together towards the light.
    def daisy(x,y,z,r,c,heart,angle,tilt,petals=7):
        origin = Vector((x,y,z))
        pitch = -.298
        head = Matrix.Rotation(pitch,3,'X') @ Matrix.Rotation(tilt,3,'Y')
        rod(pine,(x*.19,-.276,.012),origin,.041)
        drop(pine,*(origin+head@Vector((0,0,-.166*r))),1.13*r,1.13*r,.444*r,rx=pitch,ry=tilt)
        for i in range(petals):
            a = angle+i*TAU/petals
            p = origin+head@Vector((.583*r*sin(a),.583*r*cos(a),.0))
            drop(c,*p,.575*r,.918*r,.388*r,rx=pitch,ry=tilt,rz=-a)
        drop(heart,*(origin+head@Vector((0,0,.197*r))),.838*r,.838*r,.506*r,rx=pitch,ry=tilt)

    daisy(.036,.478,-.064,.249,milk,gold,.182,.046)
    daisy(-.255,.271,.073,.229,coral,honey,.237,-.32)
    daisy(.263,.244,.089,.231,honey,0xa73c2e,-.183,.41)
    daisy(-.032,.137,.234,.204,milk,gold,.034,.104,6)
    # Satin ribbon, small gold knot.
    part('pocket-dial',rouge,0,-.341,0,.382,.104,.309)
    for s in (-1,1):
        drop(coral,.108*s,-.321,.142,.208,.114,.099,rz=.317*s)
        block(rouge,.069*s,-.424,.126+.004*s,.076,.215,.047,rz=.498*s)
    dot(honey,0,-.348,.182,.109,.11,.095)

    # Wire loops in the XZ plane. The same profile is the clipboard's
    # hanging eyelet and the little bands that retain the pencil.
    points, faces = [], []
    n, m = 16, 6
    for j in range(n):
        for i in range(m):
            a, b = TAU*j/n, TAU*i/m
            r = .411+.089*cos(b)
            points.append((r*cos(a),.089*sin(b),r*sin(a)))
            u, v = j*m+i, j*m+(i+1)%m
            faces.append((u,v,(v+m)%(n*m),(u+m)%(n*m)))
    profile('craft-coil',points,faces)
    k.lathe('craft-tip',[(.032,-.5),(.497,.447),(.49,.5)],8)

    k.bevel('craft-page',.094,3)
    k.lathe('craft-ink',[(.412,-.5),(.5,-.232),(.5,.106),(.465,.388),(.396,.5)],28)

    page = partial(part, 'craft-page')

    k.start('sketch')
    page(navy,0,0,-.046,.862,1.026,.087)
    page(0xe8b57c,0,.002,.011,.803,.951,.071)
    page(cream,0,.005,.039,.812,.961,.041)
    page(milk,0,.008,.064,.823,.971,.031)
    for x,c in [(-.104,coral),(.063,honey),(.219,aqua)]:
        block(c,x,.482,.021,.109,.153,.027)
    for j in range(5):
        part('craft-coil',gold,-.396,.364-.182*j,0,.189,.189,.262,rz=-.172)
    # Original cyclops doodle. Heavy outlines and flat ink stand up at
    # postcard scale, while the cheeks and fang catch light on close-ups.
    for s in (-1,1):
        drop(navy,.152*s,-.262,.094,.154,.115,.041,rz=.147*s)
        drop(navy,.264*s,-.041+.058*s,.09,.102,.189,.039,rz=-.836*s)
        rod(navy,(.084*s,.138,.091),(.151*s,.301,.091),.041)
        drop(coral,.158*s,.302,.099,.102,.101,.046)
    part('craft-ink',navy,0,-.044,.087,.546,.051,.493,rx=HALF)
    part('craft-ink',aqua,0,-.041,.107,.494,.049,.441,rx=HALF)
    disc(navy,0,.011,.133,.278,.034)
    disc(milk,0,.014,.154,.231,.023)
    disc(ink,.016,.022,.169,.131,.024)
    dot(milk,.041,.047,.185,.046,.049,.027)
    for s in (-1,1):
        drop(blush,.158*s,-.087,.133,.071,.046,.032)
    drop(navy,0,-.168,.137,.155,.081,.032)
    block(milk,.023,-.154,.153,.041,.049,.019)
    for x,y,w in [(-.271,.207,.116),(.276,.261,.132),(.233,-.366,.069)]:
        part('pocket-star',gold,x,y,.087,w,w,.028,rz=x)
    # A sharpened pencil in two leather loops, held clear of the drawing.
    px = .481
    part('pocket-pin',honey,px,-.005,0,.107,.745)
    part('craft-tip',0xeab680,px,-.429,0,.1,.152)
    part('craft-tip',ink,px,-.49,0,.034,.052)
    part('pocket-pin',coral,px,.418,0,.105,.113)
    part('pocket-pin',teal,px,.371,0,.118,.073)
    for y in (-.251,.239):
        part('craft-coil',teal,px,y,0,.159,.294,.156)
    part('pocket-star',honey,0,-.019,-.092,.324,.325,.042)
    block(mint,0,-.347,-.093,.361,.053,.027)

    k.start('board')
    # Maple board, loose leaves and a broad sprung brass clip.
    page(0x864325,0,0,-.052,.927,1.142,.111)
    page(0xd88443,0,.009,-.005,.912,1.108,.084)
    page(0x95522a,0,.002,-.111,.81,1.024,.029)
    page(0xbc7241,0,.003,-.129,.766,.976,.029)
    page(cream,0,-.031,.041,.796,.934,.04,rz=.039)
    page(milk,0,-.025,.065,.804,.945,.037)
    block(teal,0,.314,.089,.635,.068,.027)
    for i,(c,w,small) in enumerate([(teal,.374,.244),(coral,.413,.337),(lilac,.313,.197)]):
        y = .136-i*.233
        page(c,-.231,y,.096,.169,.168,.041)
        if i<2:
            block(milk,-.266,y-.014,.119,.039,.087,.03,rz=.73)
            block(milk,-.208,y+.006,.12,.039,.141,.031,rz=-.654)
        else:
            block(milk,-.231,y,.115,.093,.093,.025)
        block(navy,w*.5-.093,y+.029,.091,w,.055,.028)
        block(c,small*.5-.093,y-.046,.093,small,.032,.024)
    part('craft-coil',brass,0,.596,-.032,.25,.292,.251,rx=HALF)
    part('craft-coil',honey,0,.596,.014,.247,.283,.247,rx=HALF)
    block(brass,0,.482,.053,.563,.168,.183)
    block(gold,0,.477,.12,.522,.137,.095)
    block(honey,0,.422,.164,.477,.052,.067)
    part('pocket-dial',honey,0,.55,.144,.07,.573,rz=HALF)
    for s in (-1,1):
        disc(brass,.181*s,.496,.169,.056,.024)
        disc(honey,.181*s,.496,.187,.031,.021)
        disc(gold,.192*s,.472,-.151,.063,.032)
    part('pocket-heart',cream,0,-.276,-.149,.249,.231,.034)


def studio(k):
    """Broadcast mic, wind-up prototype and a four-string acacia uke."""
    ink, teal, jade, mint = 0x20344b, 0x155363, 0x27afa6, 0x96e7cd
    ivory, white, blush, red = 0xffefc2, 0xfffcf2, 0xff9c83, 0xe55353
    brass, gold, pale = 0xd48a32, 0xffc04c, 0xffdf82
    acacia, mahogany = 0xd97637, 0x75343a
    part = k.part
    block = partial(part, 'pocket-block')
    pin = partial(part, 'pocket-pin')
    dial = partial(part, 'pocket-dial')
    drop = partial(part, 'pocket-drop')
    dot = partial(part, 'pocket-dot')
    pill = partial(part, 'pocket-pill')

    # A champagne grille on a sea-green handle. A split grille wraps
    # around the capsule so the same object reads from behind the stage.
    k.start('mic')
    k.lathe('pocket-stem', [(.349,-.5),(.393,-.443),(.487,.325),(.5,.458),(.475,.5)], 18)
    part('pocket-stem', teal, 0,-.505,0, .453,1.531,.453)
    for c,y,w,h in [(ink,-1.32,.254,.168),(brass,-1.241,.375,.127),(pale,-1.127,.369,.073),
                    (gold,.077,.497,.133),(ink,.195,.492,.168),(brass,.238,.662,.11)]:
        dial(c,0,y,0,w,h)
    pill(jade,0,-.479,.202,.222,.577,.091)
    pill(ink,0,-.423,.227,.145,.331,.071)
    drop(red,0,-.349,.268,.126,.153,.081)
    dot(pale,0,-.669,.247,.062,.062,.041)
    k.round(gold,0,.757,0,.922,1.019,.654)
    k.round(brass,0,.767,0,.988,.85,.519)
    for s in (-1,1):
        k.round(ink,0,.788,.308*s,.733,.789,.119)
        for j in range(-2,3):
            pill(pale,0,.788+j*.141,s*.368,.797-.039*j*j,.064,.092)
        block(gold,0,.788,s*.406,.112,.829,.09)
        dial(ink,.48*s,.75,0,.265,.084,rz=HALF)
        dial(jade,.523*s,.75,0,.167,.065,rz=HALF)
        block(ink,.557*s,.75,0,.021,.092,.035,rx=.431)
        dial(brass,0,.788,s*.451,.213,.06,rx=HALF)
        dial(jade,0,.788,s*.478,.141,.045,rx=HALF)
    for j in range(-2,3):
        block(ink,.116*j,1.263,0,.048,.035,.352-.034*j*j)

    # Pocket wind-up robot. Two little winding loops are readable against
    # the lighter handle, even from a few pixels away.
    k.start('build')
    bpy.ops.mesh.primitive_torus_add(major_radius=.442,minor_radius=.121,
                                    major_segments=20,minor_segments=7)
    k._put('pocket-key', bpy.context.object)
    pill(teal,0,-.142,0,.639,.523,.435)
    k.round(jade,0,-.079,.024,.66,.439,.443)
    pill(ivory,0,-.082,.242,.471,.296,.063)
    part('pocket-heart',red,-.069,-.079,.286,.183,.167,.051,rz=.107)
    for j,c in enumerate((gold,teal)):
        block(c,.116,-.042-j*.081,.277,.097,.039,.041)
    for s in (-1,1):
        x = .179*s
        dial(ink,x,-.444,0,.17,.224)
        pill(ink,x,-.611,.043,.318,.112,.417)
        pill(gold,x,-.518,.043,.292,.143,.389)
        dial(ink,.353*s,-.012,0,.218,.177,rz=HALF)
        pin(teal,.427*s,-.132,0,.123,.317,rz=.318*s)
        dial(gold,.465*s,-.253,0,.218,.145)
        drop(ink,.468*s,-.319,.006,.190,.159,.192)
    dial(brass,0,.183,0,.273,.241)
    k.round(0x266878,0,.468,-.013,.834,.533,.487)
    k.round(mint,0,.494,.023,.857,.547,.467)
    k.round(ink,0,.479,.233,.746,.436,.134)
    for s in (-1,1):
        dial(brass,s*.429,.483,0,.251,.092,rz=HALF)
        dial(gold,s*.475,.483,0,.156,.074,rz=HALF)
        drop(0x68daca,s*.159,.507,.297,.116,.172,.064)
        dot(white,s*.159-.009,.543,.324,.058,.068,.031)
        dot(blush,s*.241,.393,.292,.077,.041,.037)
        block(mint,s*.045,.416,.306,.067,.024,.027,rz=s*.41)
        for j in range(2):
            block(ink,.126*s,.473+j*.081,-.253,.136,.038,.031)
    block(mint,0,.403,.307,.047,.024,.027)
    dial(brass,0,.804,0,.157,.144)
    pin(gold,0,.91,0,.076,.219)
    for s in (-1,1):
        part('pocket-key',gold,s*.108,1.013,0,.236,.21,.238,rx=HALF)
    drop(pale,0,1.01,.02,.086,.097,.096)

    # Curved sides and two rolls of binding around the waisted soundboard.
    k.start('uke')
    n = 48
    vertices, faces = [], []
    for row,(depth,r) in enumerate([(-.5,.949),(-.418,1),(.418,1),(.5,.949)]):
        for j in range(n):
            a = TAU*j/n
            u = cos(a)
            bout = .309 - .074*u + .659*u*u
            vertices.append((.5*r*u,-depth,r*sin(a)*bout))
            if row:
                i, v = row*n+j, row*n+(j+1)%n
                faces.append((i-n,v-n,v,i))
    faces.extend([tuple(reversed(range(n))), tuple(range(3*n,4*n))])
    mesh = closed_mesh('pocket-uke', vertices, faces)
    for face in mesh.polygons:
        face.use_smooth = len(face.vertices)==4
    k._put('pocket-uke',bpy.data.objects.new('pocket-uke',mesh),False)
    for c,z,w,h,d in [(mahogany,0,.556,.337,.131), (ivory,.061,.564,.345,.026),
                      (acacia,.079,.546,.332,.026)]:
        part('pocket-uke',c,-.269,0,z,w,h,d)
    # A rosette with an inlaid dark sound hole facing the audience.
    for c,w,z in [(brass,.172,.088),(ivory,.151,.094),(mahogany,.129,.099),(ink,.112,.105)]:
        dial(c,-.224,0,z,w,.016,rx=HALF)
    pill(mahogany,.163,0,.035,.446,.103,.102)
    block(ink,.154,0,.089,.466,.106,.025)
    k.round(mahogany,.461,0,.043,.181,.129,.091)
    block(acacia,.464,0,.087,.171,.119,.038)
    block(ivory,.376,0,.107,.013,.117,.035)
    for j in range(12):
        x = .376-.713*(1-2**(-(j+1)/12))
        block(brass,x,0,.103,.006,.101,.011)
        if j in (4,6,8):
            pin(ivory,x+.013,0,.101,.015,.015,rx=HALF)
    pill(mahogany,-.386,0,.099,.071,.175,.056)
    block(ivory,-.372,0,.126,.014,.118,.024)
    for s in (-1,1):
        for j in range(2):
            x = .423+j*.082
            pin(brass,x,.067*s,.071,.025,.084)
            drop(ivory,x,.101*s,.071,.054,.043,.033)
            dial(gold,x,.036*s,.104,.029,.025,rx=HALF)
        for j in (0,1):
            y = s*(.013+j*.026)
            block(pale,-.005,y,.125,.789,.0048,.006)
            dot(ivory,-.407,y,.128,.017,.017,.012)
            end = .505-j*.082
            start = .377
            dx,dy = end-start,.036*s-y
            block(pale,(end+start)/2,y+dy*.5,.119,sqrt(dx*dx+dy*dy),.0049,.007,rz=atan2(dy,dx))
    part('pocket-star',ivory,-.341,.083,.091,.054,.054,.014,rz=.196)


def make_kit():
    kit = Kit('handheld')
    profiles(kit)
    tech(kit)
    food(kit)
    craft(kit)
    studio(kit)
    assert set(kit.models) == set(WIDTH)
    fit(kit)
    return kit


if __name__ == '__main__':
    kit = make_kit()
    kit.save()
    kit.proofs(dim=576, samples=7)
