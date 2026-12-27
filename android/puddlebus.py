"""Puddlehop Express. A +X-facing wind-up bus for the route and the toy shelf."""
from math import cos, pi, sin

from mathutils import Matrix

from atelier import HALF, TAU, bmesh, bpy

coral, cherry, shell = 0xff775f, 0xb94946, 0xfff0cb
gold, honey, butter = 0xeaa448, 0xffc552, 0xffdd87
mint, jade, glass, pine = 0x6de2c3, 0x309485, 0x26626d, 0x173d47
rubber, ink, shine, rose = 0x263646, 0x101e35, 0xfffef5, 0xff9d98
violet, lilac, sky, sea = 0x996bdf, 0xc996f6, 0x55c1ef, 0x2688c7
apple, pear, leaf = 0x65be77, 0x9fdb70, 0x269265


def _surface(k, name, rings, flat=False):
    """All rings use game axes. Keep flat panels independent of the rolled edge."""
    points = [(x, -z, y) for ring in rings for x, y, z in ring]
    n = len(rings[0])
    top = len(points) - n
    faces = [(i+j, i+(j+1)%n, i+(j+1)%n+n, i+j+n)
             for i in range(0, top, n) for j in range(n)]
    faces.extend((range(n), range(top, top+n)))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges), name
    bm.to_mesh(mesh)
    bm.free()
    for face in mesh.polygons:
        face.use_smooth = not flat or len(face.vertices) == 4
    k._put(name, bpy.data.objects.new(name, mesh), False)


def _profiles(k):
    def pillow(name, rx, ry, height, steps, corners, inset=False):
        rings = []
        for side in (-1, 1):
            for j in range(1 if inset and side < 0 else steps+1):
                a = 0 if inset and side < 0 else (steps-j if side < 0 else j) * HALF/steps
                z = side * (.5-height*(1-sin(a)))
                ring = []
                for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                    for m in range(corners+1):
                        t = HALF * (i + m/corners)
                        ring.append((sx*(.5-rx)+rx*(.22+.78*cos(a))*cos(t),
                                     sy*(.5-ry)+ry*(.22+.78*cos(a))*sin(t), z))
                rings.append(ring)
        _surface(k, name, rings, True)

    pillow('bus-body', .086, .189, .159, 4, 7)
    pillow('bus-port', .192, .224, .372, 1, 5, True)
    pillow('bus-screen', .147, .264, .436, 2, 7)
    pillow('bus-badge', .161, .343, .411, 1, 3)

    k.lathe('bus-tire', [(.37,-.5),(.44,-.46),(.488,-.335),(.5,-.17),(.5,.17),
                         (.488,.335),(.44,.46),(.37,.5)], 32)
    k.lathe('bus-rim', [(.44,-.5),(.5,-.31),(.5,.24),(.46,.5)], 22)
    # Put more segments around the passengers' silhouettes than across the
    # shallow relief. Isotropic spheres waste most of their faces in the glass.
    for label, sides, steps in [('bus-pip', 8, 4), ('bus-dot', 12, 5), ('bus-pearl', 30, 6)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=sides, ring_count=steps, radius=.5)
        bpy.context.object.data.transform(Matrix.Rotation(HALF, 4, 'X'))
        k._put(label, bpy.context.object)

    # Curl both tips out from the route box. Turn one horn by half a turn.
    _surface(k, 'bus-horn', [[(r*cos(i*TAU/16), y, r*sin(i*TAU/16)+bend) for i in range(16)]
                            for y, r, bend in [(-.5,.35,-.056),(-.397,.485,-.041),
                             (-.26,.5,-.023),(-.077,.456,0),(.098,.365,.063),(.245,.28,.147),
                             (.373,.179,.293),(.459,.089,.381),(.483,.037,.401)]])
    # Hand-shaped heart with a shallow rolled bevel.
    outline = [(16*sin(t)**3/32, (13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+2.54)/29.5)
               for t in (TAU*i/36 for i in range(36))]
    _surface(k, 'bus-heart', [[(x*s, y*s, z) for x,y in outline] for s,z in
                            [(.869,-.5), (1,-.171), (1,.15), (.864,.5)]], True)
    # U-shaped smile. Tip radii give a round cap at each end.
    rings = []
    for j in range(14):
        angle = (max(1, min(j,12)) - 6.5)*.173 + (-.071 if j == 0 else .071 if j == 13 else 0.)
        r = .031 if j in (0,13) else .072
        rings.append([((.51+r*cos(a))*sin(angle), .404-(.51+r*cos(a))*cos(angle), r*sin(a))
                      for a in (i*TAU/6 for i in range(6))])
    _surface(k, 'bus-smile', rings)


def build(k):
    _profiles(k)
    k.start('puddlebus', ['Puddlehop Express', 7.6, 3.8, 4.8, 'clay'])
    put = k.part
    sides = (-1, 1)

    def bead(c, x, y, z, w, h, d, **kw):
        put('bus-dot', c, x, y, z, w, h, d, **kw)

    def pip(c, x, y, z, w, h, d, **kw):
        put('bus-pip', c, x, y, z, w, h, d, **kw)

    def rim(c, x, y, z, width, depth, **kw):
        put('bus-rim', c, x, y, z, width, depth, width, **kw)

    def trim(*args, **kw):
        put('batten', *args, **kw)

    def fascia(profile, c, x, y, z, width, height, depth, **kw):
        put(profile, c, x, y, z, width, height, depth, ry=HALF if x>0 else -HALF, **kw)

    # The same body mold holds both the ivory roof and the enameled shell.
    for c, y, w, h, d in [(rubber, .786, 6.821, .435, 2.928), (coral, 2.227, 7.101, 3.291, 3.126),
                          (gold, 3.686, 7.171, .185, 3.25), (shell, 3.862, 7.249, .369, 3.309)]:
        put('bus-body', c, 0, y, 0, w, d, h, rx=-HALF, finish=c==coral)
    # Two roof lights and low pressed seams, visible in the game's high view.
    for x in (-1.63, .303):
        put('bus-port', gold, x, 4.012, 0, 1.416, 1.369, .167, rx=-HALF)
        put('bus-port', jade, x, 4.082, 0, 1.202, 1.177, .095, rx=-HALF)
        put('bus-port', 0x9fdbce, x, 4.113, 0, 1.013, 1.001, .073, rx=-HALF)
        trim(shell, x-.196, 4.15, .146, .107, .045, .413, ry=.389)
    for side in sides:
        k.round(shell, -.35, 4.016, side*1.073, 5.27, .128, .113)
        # Golden collars and cream, swept monster horns.
        z = side * 1.057
        rim(gold, 2.873, 4.055, z, .636, .181)
        rim(honey, 2.873, 4.154, z, .554, .096)
        put('bus-horn', shell, 2.873, 4.45, z, .47, .741, .469, ry=pi if side < 0 else 0)

    # Route box. A single heart is legible even when the bus is a desk toy.
    fascia('bus-badge', gold, 3.067, 4.309, 0, 1.691, .824, .74)
    fascia('bus-badge', pine, 3.415, 4.366, 0, 1.532, .656, .159)
    fascia('bus-heart', coral, 3.514, 4.349, 0, .577, .498, .114)
    for s in sides:
        rim(honey, 3.498, 4.363, s*.498, .125, .05, rz=HALF)
        # Mint mirrors are mounted on golden angle arms.
        k.line(gold, (3.196,2.681,s*1.342), (3.492,2.932,s*1.754), .102)
        fascia('bus-port', mint, 3.493, 2.942, s*1.762, .336, .558, .293)
        fascia('bus-port', glass, 3.355, 2.957, s*1.762, .239, .425, .086)

    # Wide panoramic windshield, wet eye catchlights, dimple and soft cheeks.
    fascia('bus-screen', cherry, 3.488, 2.683, 0, 3.063, 1.834, .274)
    fascia('bus-screen', shell, 3.562, 2.695, 0, 2.995, 1.736, .237)
    fascia('bus-screen', glass, 3.651, 2.695, 0, 2.829, 1.569, .166)
    for s in sides:
        z = s*.659
        fascia('bus-pearl', ink, 3.728, 2.757, z, .433, .613, .156)
        fascia('bus-dot', shine, 3.793, 2.878, z+.061, .144, .156, .053)
        pip(shine, 3.786, 2.646, z-.066, .047, .071, .069)
        fascia('bus-dot', rose, 3.731, 2.387, s*.958, .351, .149, .058)
        trim(0x70adb1, 3.736, 3.282, s*.851, .036, .059, .444)
    fascia('bus-smile', shell, 3.746, 2.461, 0, .474, .536, .577)
    # Two amber lamps, molded bumper with inset gold trim and miniature grille.
    fascia('bus-badge', shell, 3.491, .908, 0, 3.05, .401, .496)
    fascia('bus-badge', gold, 3.727, .907, 0, 2.612, .124, .076)
    for s in sides:
        z = s*1.038
        rim(cherry, 3.513, 1.431, z, .636, .17, rz=HALF)
        rim(shell, 3.584, 1.431, z, .56, .154, rz=HALF)
        fascia('bus-pearl', honey, 3.657, 1.431, z, .426, .426, .207)
        fascia('bus-dot', shine, 3.734, 1.511, z+.052, .102, .116, .051)
    for j in range(3):
        fascia('bus-badge', pine, 3.548, 1.287+j*.137, 0, .874-.106*j, .072, .108)

    # Rear exit, split glass, parcel shelf, and a tucked-away second route badge.
    fascia('bus-screen', gold, -3.497, 2.26, 0, 2.693, 2.451, .259)
    fascia('bus-screen', shell, -3.567, 2.26, 0, 2.563, 2.369, .269)
    fascia('bus-badge', pine, -3.498, .876, 0, 3.107, .396, .444)
    fascia('bus-badge', honey, -3.701, .869, 0, 1.033, .213, .076)
    trim(gold, -3.703, 2.214, 0, .074, 2.23, .069)
    for s in sides:
        z = s*.603
        fascia('bus-port', glass, -3.701, 2.706, z, 1.039, 1.069, .111)
        for i in range(2):
            trim(0x6ea4a9, -3.754, 2.772, z+i*.188, .038, .54-i*.194, .092, rx=.464)
        for j in range(2):
            rim(cherry, -3.552, 1.408+j*.337, s*1.281, .311, .144, rz=HALF)
            bead(0xff6454 if j else honey, -3.614, 1.408+j*.337, s*1.281, .177, .214, .215)
        trim(gold, -3.705, 1.779, z*.422, .084, .096, .267)
    fascia('bus-heart', cherry, -3.749, 1.402, 0, .386, .329, .093)

    for side in sides:
        # Round tires use a soft sidewall and three layers of concentric hubs.
        for x in (-2.154, 2.154):
            put('bus-tire', rubber, x, .802, side*1.374, 1.604, .681, 1.604, rx=HALF)
            rim(ink, x, .802, side*1.678, 1.181, .151, rx=HALF)
            rim(shell, x, .802, side*1.751, 1.001, .159, rx=HALF)
            rim(gold, x, .802, side*1.814, .589, .122, rx=HALF)
            bead(butter, x, .802, side*1.856, .326, .319, .142)
            for j in range(4):
                a = TAU*(j+.5)/4
                pip(gold, x+.396*cos(a), .802+.396*sin(a), side*1.828, .085, .083, .052)

        trim(shell, 0, 1.72, side*1.557, 6.317, .123, .122)
        trim(gold, 0, 1.792, side*1.567, 6.358, .068, .118)
        # The route dots are inlaid into a luggage panel.
        put('bus-badge', cherry, 0, 1.164, side*1.547, 2.243, .593, .141)
        trim(shell, 0, 1.186, side*1.628, 1.583, .057, .057)
        for j in (-1, 0, 1):
            pip(honey if j else mint, j*.814, 1.187, side*1.658, .211, .211, .089)
        for x in (-2.044, 0, 2.044):
            put('bus-port', shell, x, 2.691, side*1.539, 1.942, 1.632, .177, ry=0 if side>0 else pi)
            put('bus-port', pine, x, 2.69, side*1.611, 1.768, 1.464, .094, ry=0 if side>0 else pi)
            put('bus-port', glass, x, 2.692, side*1.643, 1.636, 1.358, .069, ry=0 if side>0 else pi)
            put('bus-badge', gold, x, 1.974, side*1.67, 1.581, .164, .18)
        _friends(k, side)


def _friends(k, s):
    """A purple ringed planet, a blue waving octopus and a green sprout."""
    def dot(c, x, y, z, w, h=None, d=.072, tilt=0, shape='bus-pip'):
        k.part(shape, c, x, y, z*s, w, h or w, d, ry=0 if s>0 else pi, rz=tilt*s)

    def oval(*a):
        dot(*a, shape='bus-pearl')

    def eye(x, y, z, size):
        dot(ink, x, y, z, size, size*1.18, .071, shape='bus-dot')
        dot(shine, x-.141*size, y+.218*size, z+.031, .348*size)

    def grin(x, y, z):
        k.part('bus-smile', pine, x, y, z*s, .191, .221, .289, ry=0 if s>0 else pi)

    x = -2.044
    oval(violet, x, 2.563, 1.687, 1.028, 1.032, .26)
    k.part('ring', butter, x, 2.444, s*1.703, 1.478, .913, .539, rx=.56*s, rz=.218)
    oval(shell, x, 2.686, 1.801, .555, .548, .123)
    eye(x+.019, 2.677, 1.86, .299)
    dot(lilac, x-.265, 2.956, 1.757, .136)
    dot(lilac, x-.383, 2.816, 1.774, .079)
    for j in (-1, 1):
        dot(lilac, x+j*.343, 2.081, 1.794, .247, .183, .138, .186*j, 'bus-dot')

    dot(sea, 0, 2.39, 1.703, 1.143, .565, .136, shape='bus-pearl')
    oval(sky, -.029, 2.631, 1.676, 1.064, 1.073, .294)
    dot(0x9ddff8, -.252, 2.976, 1.759, .234, .108, .065, .533)
    for j in (-1, 1):
        eye(-.028+j*.183, 2.692, 1.817, .157)
        dot(rose, -.028+j*.319, 2.537, 1.802, .135, .075)
    grin(-.028, 2.535, 1.819)
    for j in range(4):
        dot(sky if j%2 else 0x45ace7, (j-1.5)*.269, 2.182+.032*(j%2),
            1.759, .256, .403, .161, (j-1.5)*.174, 'bus-dot')
    dot(sky, .522, 2.468, 1.722, .258, .573, .17, -.63, 'bus-dot')
    dot(sky, .661, 2.702, 1.735, .192, .333, .166, .077, 'bus-dot')

    x = 2.044
    for j in (-1, 1):
        dot(leaf, x+j*.466, 2.962, 1.695, .341, .664, .175, -.921*j, 'bus-pearl')
        dot(pear, x+j*.466, 2.933, 1.762, .089, .427, .084, -.921*j, 'bus-dot')
    oval(apple, x, 2.514, 1.689, 1.105, 1.023, .274)
    oval(pear, x, 2.283, 1.792, .595, .431, .112)
    for j in (-1, 1):
        eye(x+j*.216, 2.595, 1.821, .148)
        dot(rose, x+j*.341, 2.437, 1.802, .146, .079)
        dot(apple, x+j*.362, 2.052, 1.776, .245, .177, .149, .054*j, 'bus-dot')
    grin(x, 2.442, 1.83)
