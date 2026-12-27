"""Forty little outfits for Monster Office. All distances use the actor's local units.

From android/ run
    blender -b --factory-startup --python-exit-code 1 -P couture.py -- --renders
Optionally append --only hpfox hapilot tietux to render a smaller proof sheet.
Writes art/couture.json, art/couture.blend and optional build/proofs/couture/*.png.
The three mounting spaces are the ear line, the top of the head and the chest.
"""
from contextlib import contextmanager
from math import atan2, asin, cos, sin, copysign, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import atelier
from atelier import Kit, PI, HALF, TAU

k = Kit('couture')
sides = (-1, 1)

# Paint box. Highlights are inlaid shapes so they travel with the actor.
ink, indigo, inkblue, petrol = 0x282035, 0x392D58, 0x293959, 0x175164
pine, ivy, fir, mint, dew = 0x164D46, 0x288460, 0x65B361, 0x6DD5B4, 0xB6F1D1
lime, straw, lemon, amber, brass = 0xC5E76F, 0xFFEA9A, 0xFFD052, 0xF5A73F, 0xC27C36
cream, ivory, milk, blush = 0xFFE2AF, 0xFFF0D1, 0xFFF8E9, 0xFFBEA9
orange, apricot, rust, chili, cherry = 0xEF7342, 0xFFAD68, 0xB44933, 0xDD413F, 0xAE2841
cocoa, chestnut, leather, toffee = 0x503031, 0x823D2C, 0xA55C39, 0xD7894C
plum, berry, rose, pink, shell = 0x642950, 0xC13F70, 0xF26B90, 0xFF9FAF, 0xFFD6D3
grape, violet, iris, lilac = 0x603D90, 0x9161C4, 0xAF8FDF, 0xD2B8F4
ocean, blue, sky, pool, ice = 0x235F91, 0x499ED1, 0x86CFED, 0x32BDBD, 0xBAF2F4


# Build the soft profiles once. The kit shares these meshes across all parts.
# Coordinates supplied to these functions are X right, Y up, Z out of the screen.
def profile(name, verts, faces, bevel=0):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, -z, y) for x, y, z in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bevel,
                        segments=5, profile=.54, clamp_overlap=True, affect='EDGES')
        # Mitered edges can meet at the same point after six-place export.
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00001)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges), name
    assert bm.calc_volume(signed=True) > 0, name
    bm.to_mesh(mesh)
    bm.free()
    k._put(name, bpy.data.objects.new(name, mesh))


def skin(name, loops):
    """Bridge closed cross sections, with two end caps."""
    n = len(loops[0])
    verts = [v for loop in loops for v in loop]
    faces = [tuple(reversed(range(n))), tuple(range(len(verts) - n, len(verts)))]
    for j in range(0, len(verts) - n, n):
        for i in range(n):
            a, b = j + i, j + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    profile(name, verts, faces)


def smooth(rows, steps):
    """Catmull-Rom interpolation of control points and their radii."""
    pts = [rows[0], *rows, rows[-1]]
    for a, b, c, d in zip(pts, pts[1:], pts[2:], pts[3:]):
        for j in range(steps):
            t = j / steps
            yield tuple(v + .5*t*((w-u) + t*((2*u-5*v+4*w-q) + t*(3*(v-w)+q-u)))
                        for u, v, w, q in zip(a, b, c, d))
    yield rows[-1]


def soft(x, power):
    return copysign(abs(x)**power, x)


def loft(name, rows, power=1, n=32, steps=2):
    # Each section gives height, two radii and optional shifts in X and Z.
    rows = [(*r, *([0]*(5-len(r)))) for r in rows]
    loop = [(soft(cos(TAU*i/n), power), soft(sin(TAU*i/n), power)) for i in range(n)]
    skin(name, [[(x + a*w, y, z + b*d) for a, b in loop]
                for y, w, d, x, z in smooth(rows, steps)])


def bend(name, rows, power=1, n=20, steps=3, end=0):
    """Turn each section in the XY plane, e.g. around a fold in fabric."""
    loop = [(soft(cos(TAU*i/n), power), soft(sin(TAU*i/n), power)) for i in range(n)]
    rings = list(smooth(rows, steps))
    if end:
        # Roll the cut ends of the straps back towards their centerlines.
        for j, direction in ((0, -1), (-1, 1)):
            x, y, z, w, d, a = rows[j]
            for t in (.53, 1.02, 1.458):
                ext = direction*end*sin(t)
                ring = (x-ext*sin(a), y+ext*cos(a), z, w*cos(t), d*cos(t), a)
                rings.insert(0 if j==0 else len(rings), ring)
    skin(name, [[(x + w*u*cos(a), y + w*u*sin(a), z + v*d) for u, v in loop]
                for x, y, z, w, d, a in rings])


def cord(name, rows, steps=4, n=12):
    """Round cord, including plump ends, drawn through (x,y,z,radius) knots."""
    path = [(Vector((x, y, z)), r) for x, y, z, r in smooth(rows, steps)]
    axis = Vector((0, 0, 1))
    loops = []
    for j, (p, r) in enumerate(path):
        tangent = (path[min(j+1, len(path)-1)][0] - path[max(j-1, 0)][0]).normalized()
        if abs(axis.dot(tangent)) > .99:
            axis = Vector((0, 1, 0))
        b = tangent.cross(axis).normalized()
        axis = b.cross(tangent).normalized()
        ends = [0]
        if j == 0:
            ends = [-1.4, -1.04, -.69, -.35, 0]
        if j == len(path)-1:
            ends = [0, .35, .69, 1.04, 1.4]
        circle = [axis*cos(i*TAU/n) + b*sin(i*TAU/n) for i in range(n)]
        for a in ends:
            loops.append([p + tangent*(r*sin(a)) + v*(r*cos(a)) for v in circle])
    skin(name, loops)


def cut(name, outline, depth, rounding):
    """A softly pressed, bevelled cutout, with its broad side facing forward."""
    n = len(outline)
    verts = [(x, y, z) for z in (-depth/2, depth/2) for x, y in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    faces += [(j, (j+1) % n, (j+1) % n + n, j+n) for j in range(n)]
    profile(name, verts, faces, rounding)


# A local work plane for the two earcup faces, tilted hat pins and small clasps.
# Three.js uses intrinsic XYZ angles, equivalent to Blender's extrinsic ZYX.
origin, frame, unit = Vector(), Matrix.Identity(3), 1.


@contextmanager
def pose(x, y, z, rx=0, ry=0, rz=0, scale=1):
    global origin, frame, unit
    saved = origin, frame, unit
    origin = origin + frame @ Vector((x, y, z))*unit
    frame = frame @ Euler((rx, ry, rz), 'ZYX').to_matrix()
    unit *= scale
    try:
        yield
    finally:
        origin, frame, unit = saved


def piece(shape, c, x, y, z, w=1, h=None, d=None, rx=0, ry=0, rz=0):
    p = origin + frame @ Vector((x, y, z))*unit
    angles = (frame @ Euler((rx, ry, rz), 'ZYX').to_matrix()).to_euler('ZYX')
    k.part(shape, c, *p, w*unit, (h or w)*unit, (d or w)*unit, *angles)


def ball(c, x, y, z, w, h=None, d=None, **kw):
    piece('bead' if w*unit < .48 else 'egg', c, x, y, z, w, h, d, **kw)


def puff(c, *args, **kw):
    piece('plush', c, *args, **kw)


def drum(c, x, y, z, w, h, d=None, **kw):
    piece('rivet' if w*unit < .31 else 'rod', c, x, y, z, w, h, d, **kw)


def coin(c, x, y, z, w, depth, h=None):
    drum(c, x, y, z, w, depth, h or w, rx=HALF)


def rim(c, x, y, z, w, h=None, depth=None, kind='ring'):
    piece(kind, c, x, y, z, w, depth or w, h or w, rx=HALF)


def link(c, a, b, width, caps=None):
    delta = Vector(b) - Vector(a)
    r = delta.length
    p = (Vector(a) + Vector(b)) * .5
    rx, rz = atan2(delta.z, delta.y), asin(max(-1, min(1, -delta.x/r)))
    drum(c, *p, width, r + width*.08, rx=rx, rz=rz)
    if caps in ('start', 'both'):
        ball(c, *a, width)
    if caps in ('end', 'both'):
        ball(c, *b, width)


def petals(x, y, z, w, colors, center, n=6, turn=0):
    for i in range(n):
        a = TAU*i/n + turn
        piece('couturePetal', colors[i % len(colors)], x + .306*w*sin(a),
              y + .306*w*cos(a), z, .375*w, .45*w, .24*w, rz=-a)
    ball(center, x, y, z + .095*w, .39*w, .39*w, .27*w)


def glint(x, y, z, w, c=milk, **kw):
    piece('coutureGlint', c, x, y, z, w, w, w*.66, **kw)


loft('couturePetal', [(-.5, .035, .052), (-.42, .219, .236, 0, -.04),
                       (-.241, .382, .429, 0, -.059), (.045, .491, .493),
                       (.31, .426, .382, 0, .086), (.459, .238, .201, 0, .104),
                       (.5, .066, .048, 0, .096)], n=18)
cut('coutureGlint', [(0, .55), (.13, .153), (.44, 0), (.13, -.153),
                     (0, -.55), (-.13, -.153), (-.44, 0), (-.13, .153)], .3, .045)
loft('coutureLeaf', [(-.5, .046, .04), (-.43, .213, .185), (-.26, .404, .339),
                     (-.06, .5, .48), (.15, .427, .459), (.36, .227, .26), (.5, .039, .043)])
loft('coutureEar', [(-.5, .36, .305), (-.446, .452, .439), (-.31, .493, .492),
                    (-.095, .431, .461), (.214, .266, .304), (.424, .128, .154),
                    (.49, .061, .069), (.5, .024, .021)], .82)


def leaf(c, *args, **kw):
    piece('coutureLeaf', c, *args, **kw)


def ear(c, *args, **kw):
    piece('coutureEar', c, *args, **kw)


# Listening room. The clamped strip is a full semicircle at radius .84.
# The padded section is .20 by .40 with a pair of contrasting rolled edges.
def arch(name, radius, thick, deep, power, n=20, trim=0):
    section = [(radius + thick*soft(cos(TAU*j/n), power),
                deep*soft(sin(TAU*j/n), power)) for j in range(n)]
    skin(name, [[(r*cos(PI*i/56), r*sin(PI*i/56), z) for r, z in section]
                for i in range(trim, 57-trim)])


arch('coutureBand', .84, .1, .2, .57)
# Tuck the piping into the pads, short of the end faces of the band.
arch('coutureWelt', .845, .02, .018, 1, n=10, trim=4)
k.lathe('coutureCushion', [(.16, -.36), (.224, -.365), (.278, -.457), (.319, -.492),
                           (.37, -.5), (.421, -.462), (.47, -.333), (.497, -.142),
                           (.5, .102), (.48, .29), (.427, .443), (.36, .5)], 48)
k.lathe('coutureBinding', [(.435, -.5), (.475, -.457), (.492, -.362), (.5, -.193),
                           (.497, .151), (.486, .32), (.467, .43), (.433, .5)], 48)
k.lathe('coutureCup', [(.37, -.5), (.431, -.463), (.477, -.312), (.499, -.18),
                       (.5, .042), (.481, .234), (.44, .385), (.367, .471),
                       (.29, .498), (.11, .5)], 48)


def headphones(band, cushion, cup, edge, piping, square=False):
    piece('coutureBand', band, 0, .14, 0)
    for s in sides:
        piece('coutureWelt', piping, 0, .14, s*.193)
        piece('coutureCushion', cushion, .75*s, .14, 0, .81, .38, .81, rz=-s*HALF)
        if square:
            puff(cup, .94*s, .14, 0, .262, .746, .746)
            puff(edge, .969*s, .14, 0, .043, .753, .753)
        else:
            piece('coutureBinding', edge, .87*s, .14, 0, .794, .103, .794, rz=-s*HALF)
            piece('coutureCup', cup, .94*s, .14, 0, .74, .262, .74, rz=-s*HALF)
        # Recessed fabric and a little ring of piping on the inside of each pad.
        drum(band, .612*s, .14, 0, .409, .043, rz=HALF)
        piece('hoop', edge, .595*s, .14, 0, .354, .426, .354, rz=HALF)


def cap(s, twist=0):
    return pose(1.06*s, .14, 0, ry=s*HALF, rz=twist)


def on_band(a, r=.94, z=0):
    return pose(r*sin(a), .14 + r*cos(a), z, rz=-a)


# Foxfire Stereo. Three toe beans on each soft pad and velvet-lined ears.
k.start('hpfox')
headphones(orange, chestnut, rust, cream, straw)
for s in sides:
    with on_band(.675*s, .968):
        ear(cocoa, 0, .132, 0, .422, .611, .325, rz=.102*s)
        ear(orange, 0, .08, .024, .437, .524, .33, rz=.105*s)
        ear(cream, .002*s, .104, .156, .291, .369, .127, rx=-.205, rz=.1*s)
        ear(blush, .003*s, .126, .197, .164, .215, .069, rx=-.257)
    with cap(s):
        coin(orange, 0, 0, .012, .53, .068)
        ball(cream, 0, -.074, .064, .263, .18, .088)
        for i in (-1, 0, 1):
            ball(ivory, i*.127, .101-.052*abs(i), .066, .084, .113, .067, rz=-i*.41)
    for j in range(2):
        with on_band(s*(.136 + .11*j), .842, .197):
            ball(ivory, 0, 0, 0, .053, .099, .049, rz=s*.36)
glint(0, .986, .201, .18, straw)


# Keycap Cadence. The individual caps follow the arc, like a curved keyboard.
k.start('hpkeys')
headphones(petrol, inkblue, cream, mint, pool, square=True)
for i, color in enumerate([orange, ivory, ivory, lemon, ivory, ivory, pool]):
    with on_band((i-3)*.252):
        puff(inkblue, 0, .011, 0, .206, .123, .318)
        puff(color, 0, .103 + .016*(i % 2), 0, .216, .164, .342)
        if i not in (0, 3, 6):
            puff(petrol, 0, .188 + .016*(i % 2), 0, .092, .024, .038)
for s in sides:
    with cap(s):
        puff(inkblue, 0, 0, .012, .567, .49, .083)
        for j in sides:
            link(mint, (-.142, j*.092, .061), (-.047, 0, .061), .051, 'both' if j < 0 else 'start')
        puff(lemon, .092, -.089, .064, .158, .046, .041)
    for j, c in enumerate((chili, amber, ivy)):
        ball(c, .927*s, .008 + .138*j, .376, .076, .083, .049)


# Lily Pond. A sleepy frog sits on the arch above two lotus earcups.
k.start('hplily')
headphones(ivy, dew, pine, lemon, mint)
ball(fir, 0, 1.112, -.006, .743, .386, .461)
ball(lime, 0, 1.058, .126, .565, .237, .24)
for s in sides:
    ball(fir, s*.205, 1.258, .036, .246, .264, .235)
    ball(cream, s*.205, 1.277, .115, .207, .206, .133)
    ball(ink, s*.191, 1.284, .172, .107, .13, .067)
    ball(milk, s*.191-.018, 1.311, .201, .036)
    ball(rose, s*.218, 1.104, .196, .093, .046, .043)
    for j in (-1, 0, 1):
        ball(fir, s*(.356 + .051*j), .947-.02*j, .168, .083, .102, .086)
    with cap(s):
        coin(ivy, 0, 0, .011, .559, .071)
        petals(0, .002, .054, .452, [pink, shell], lemon, 7, .17)
    with on_band(s*1.005, .852, .192):
        ball(dew, 0, 0, 0, .129, .074, .072)
cord('coutureSmile', [(-.081, .022, 0, .014), (0, -.012, 0, .013), (.081, .022, 0, .014)])
piece('coutureSmile', ink, 0, 1.113, .234)


# Cherry Vinyl. Tiny brass tonearms ride two records.
k.start('hpvinyl')
headphones(cherry, cocoa, chili, amber, blush)
cord('coutureStem', [(0, 0, 0, .024), (0, .104, -.012, .02),
                     (-.087, .246, -.025, .019), (-.148, .304, 0, .017)])
for s in sides:
    with cap(s):
        coin(ink, 0, 0, .018, .618, .074)
        for w in (.523, .416):
            rim(0x554460, 0, 0, .053, w, depth=.31, kind='hoop')
        coin(lemon, 0, 0, .057, .26, .035)
        coin(cherry, 0, 0, .078, .094, .026)
        coin(cream, -.19, .178, .074, .094, .044)
        link(cream, (-.19, .178, .085), (-.209, -.055, .085), .034)
        puff(chili, -.178, -.083, .085, .075, .106, .055, rz=.78)
    ball(cherry, s*.133, 1.134 + .035*s, .004, .3, .315, .289)
    ball(pink, s*.133-.05, 1.197+.035*s, .126, .063, .083, .036, rz=-.52)
    piece('coutureStem', ivy, s*.139, 1.23, 0, ry=0 if s==1 else PI)
leaf(ivy, .144, 1.505, -.006, .168, .405, .123, rz=-1.76)
leaf(fir, -.106, 1.503, .001, .121, .305, .096, rz=1.35)


# Wingbeat. Feathered flight fins are visible above the shells from the front.
k.start('hpflight')
headphones(ocean, inkblue, sky, ivory, lemon)
for s in sides:
    for j, (a, y, w, h) in enumerate([(.45, .63, .23, .789), (.77, .547, .202, .665),
                                       (1.11, .462, .185, .534)]):
        x = (1.007 + .102*j)*s
        leaf(cream if j==1 else milk, x, y, -.114 + .089*j, w, h, .193, rz=-s*a)
        leaf(sky if j==1 else ice, x-.038*s, y-.058, -.012 + .089*j, .066, .313,
             .067, rz=-s*a)
    with cap(s, -.278*s):
        coin(inkblue, 0, 0, .016, .557, .059)
        rim(amber, 0, 0, .045, .513, depth=.384)
        for j in range(3):
            a = j*TAU/3
            leaf(ivory, .119*sin(a), .119*cos(a), .069, .111, .201, .063, rz=-a-.31)
        ball(chili, 0, 0, .089, .151, .151, .114)
    with on_band(.658*s):
        puff(cream, 0, -.084, 0, .152, .208, .419)
        puff(chili, 0, -.084, 0, .066, .219, .429)
for s in sides:
    for j in range(2):
        puff(lemon, (.149-.023*j)*s, 1.018-j*.058, .183, .162-.033*j,
             .043, .057, rz=s*.123)
coin(ocean, 0, 1.002, .192, .243, .08)
rim(amber, 0, 1.002, .233, .241)
glint(0, 1.002, .239, .144, milk)


# Honey Buzz. The split antennae have turned wooden tips and a pair of tiny wings.
k.start('hpbee')
headphones(lemon, cocoa, amber, ivory, chestnut)
cord('coutureFeelers', [(0, 0, 0, .044), (.004, .132, -.016, .038),
                         (.089, .305, .005, .033), (.223, .352, .018, .036)])
cut('coutureComb', [(.5*sin(i*TAU/6), .5*cos(i*TAU/6)) for i in range(6)], .32, .081)
for s in sides:
    piece('coutureFeelers', cocoa, .309*s, .984, -.009, ry=PI if s<0 else 0)
    ball(amber, .534*s, 1.332, .008, .224, .224, .216)
    ball(straw, .526*s-.034, 1.376, .093, .054, .073, .035, rz=-.41)
    for a, c in ((.192, chestnut), (.689, cocoa)):
        with on_band(s*a):
            puff(c, 0, -.097, 0, .14, .213, .414)
    leaf(ice, .957*s, .632, -.073, .241, .498, .135, rz=-s*.73)
    leaf(milk, .969*s, .551, .034, .18, .397, .117, rz=-s*1.12)
    with cap(s):
        coin(chestnut, 0, 0, .021, .569, .052)
        for u, v, c in ((-.103, .07, lemon), (.103, .07, straw), (0, -.11, amber)):
            piece('coutureComb', c, u, v, .062, .22)


# Saucer Station. A mint passenger looks out from the observation dome.
k.start('hporbit')
headphones(indigo, grape, violet, pool, iris)
with pose(-.064, 1.121, 0, rz=-.14):
    ball(iris, 0, 0, 0, .842, .237, .599)
    ball(petrol, 0, -.05, 0, .605, .198, .439)
    ball(pool, 0, .08, 0, .581, .481, .48)
    ball(mint, 0, .089, .064, .491, .438, .409)
    ball(milk, -.119, .229, .186, .112, .05, .055, rz=.51)
    for s in sides:
        ball(inkblue, s*.091, .153, .242, .062, .086, .049)
    piece('ring', lilac, 0, .016, 0, .867, .605, .607)
    for j in range(8):
        a = j*TAU/8
        ball(lemon if j%2 else rose, .396*sin(a), .023, .283*cos(a), .078)
for s in sides:
    with cap(s, .46):
        coin(inkblue, 0, 0, .017, .52, .065)
        ball(amber, 0, 0, .074, .319, .319, .165)
        piece('ring', cream, 0, -.015, .089, .539, .353, .348, rx=.39)
        glint(.063, .086, .134, .08, milk)
    for a, c in ((.54, lemon), (.829, pink)):
        with on_band(s*a, .841, .195):
            glint(0, 0, 0, .156, c)
    ball(ice, .916*s, .194, .36, .07, .113, .046, rz=-s*.21)


# Garden Waltz. A scalloped lip turns inside each rose, curling more tightly
# near the bud. Three nestled whorls replace a pile of hidden petal backs.
def rose_fold():
    loops = []
    for r, z, strength in [(.102, -.138, 0), (.28, -.096, .27), (.398, -.015, .62),
                           (.452, .083, .89), (.453, .163, 1), (.435, .203, 1),
                           (.401, .222, .95), (.358, .213, .791), (.301, .172, .531),
                           (.213, .116, .172), (.139, .108, 0)]:
        row = []
        for j in range(50):
            a = j*TAU/50
            phase = 5*a
            t = a + .714*z - .54*r
            radius = r + (.044*cos(phase) - .011*sin(2*phase))*strength
            row.append((radius*cos(t), radius*sin(t), z + .067*sin(phase+.683)*strength))
        loops.append(row)
    skin('coutureRose', loops)


rose_fold()


def rosebud(x, y, z, w, colors):
    with pose(x, y, z, scale=w):
        piece('coutureRose', colors[0], 0, 0, 0)
        piece('coutureRose', colors[1], 0, 0, .116, .726, rz=.809)
        piece('coutureRose', colors[2], 0, 0, .212, .485, rz=1.47)
        ball(colors[1], 0, 0, .297, .18, .223, .177, rz=-.43)


k.start('hprose')
headphones(pine, 0xEDD5B6, ivy, amber, fir)
for a, w, colors in [(-.513, .303, [orange, apricot, cream]),
                     (-.16, .429, [berry, rose, pink]),
                     (.287, .367, [rust, orange, blush]),
                     (.618, .222, [berry, rose, shell])]:
    with on_band(a, .956, .198):
        rosebud(0, 0, 0, w, colors)
for s in sides:
    with cap(s):
        coin(pine, 0, 0, .017, .551, .051)
        rosebud(0, 0, .049, .533, [cherry, rose, blush])
    for j in range(4):
        with on_band(s*(.105+j*.233)):
            leaf(fir if j%2 else ivy, 0, .107, -.024, .167, .391, .127, rz=-s*(.16+.26*j))
    with on_band(s*.866):
        ball(lemon, 0, -.082, .175, .12)
        ball(straw, .081*s, -.084, .167, .081)


# Noodle Break. Glazed soup bowl, jammy egg, scallions and twin chopsticks.
k.start('hpramen')
headphones(chili, 0x733637, ivory, amber, straw)
cord('coutureSwirl', [((.034+.0116*a)*cos(a), (.034+.0116*a)*sin(a), 0, .02)
                       for a in [i*.515 for i in range(23)]], steps=2)
# A scalloped fish cake is a single turned medallion with a fluted rim.
cake = []
for r, z in [(.159, .018), (.224, .02), (.237, .031), (.24, .05),
             (.236, .061), (.222, .068), (.196, .071), (.104, .071)]:
    row = []
    for i in range(80):
        a = TAU*i/80
        rad = r + .011*cos(10*a)
        row.append((rad*sin(a), rad*cos(a), z))
    cake.append(row)
skin('coutureFishCake', cake)
k.lathe('coutureBowl', [(.236, -.5), (.267, -.486), (.269, -.37),
                        (.329, -.315), (.412, -.13), (.467, .105), (.495, .355),
                        (.497, .456), (.481, .5), (.421, .5), (.413, .389)], 48)
piece('coutureBowl', cherry, 0, 1.193, 0, .768, .37, .666)
piece('ring', ivory, 0, 1.345, 0, .805, .479, .697)
drum(apricot, 0, 1.346, 0, .697, .041, .558)
for j in range(3):
    piece('hoop', straw, -.112+.093*j, 1.366, .11, .343, .663, .265, rx=-.413, rz=.113*j)
cord('coutureNoodles', [(-.249, -.013, 0, .015), (-.17, .011, .053, .015),
                        (-.093, .014, .044, .015), (.009, .008, -.022, .015),
                        (.124, .014, .041, .015), (.213, .011, .027, .015),
                        (.25, -.018, .001, .015)], 3, 10)
for j in range(3):
    piece('coutureNoodles', straw, 0, 1.379+.004*j, -.149+.059*j, 1-.12*abs(j-1))
puff(pine, -.16, 1.429, -.095, .197, .248, .038, rx=-.126, rz=.207)
for a in (.611, .929):
    link(toffee, (.014, 1.321, -.07), (.012+.574*sin(a), 1.323+.57*cos(a), -.083), .043, 'end')
ball(ivory, -.144, 1.414, .087, .296, .272, .153, rx=-.26, rz=.47)
ball(amber, -.133, 1.429, .155, .156, .151, .079, rx=-.26)
for j in range(3):
    puff(ivy if j%2 else fir, .034+j*.083, 1.404, .089+.024*j, .077, .118, .078, rz=.472-j*.517)
for j in (-1, 0, 1):
    with pose(0, 1.212, 0, ry=j*.369):
        glint(0, 0, .31, .093 if not j else .061, lemon, rx=-.45)
for s in sides:
    with cap(s):
        coin(cherry, 0, 0, .012, .575, .064)
        piece('coutureFishCake', milk, 0, 0, 0)
        piece('coutureSwirl', rose, 0, 0, .075)
    for a, c in ((.528, amber), (.668, ivory)):
        with on_band(a*s):
            puff(c, 0, -.095, 0, .083, .218, .421)


# Dino Disco. Soft dorsal plates and three speckled eggs on each side.
k.start('hpdino')
headphones(pool, petrol, pine, lime, dew)
for j in range(-2, 3):
    with on_band(j*.414):
        h = .438-.051*abs(j)
        ear(ivy, 0, .105, 0, .427-.029*abs(j), h+.091, .274, rz=-.108)
        ear(lime if j%2 else lemon, -.012, .15, .061, .301, h, .203, rz=-.108)
for s in sides:
    with cap(s):
        coin(ivy, 0, 0, .017, .55, .062)
        for u, v, a in ((-.152, .025, .266), (0, .087, -.069), (.145, -.002, -.396)):
            leaf(straw, u, v, .068, .147, .246, .087, rz=a)
            ball(amber, u, v+.02, .11, .048, .056, .026)
        ball(lime, .004, -.121, .064, .175, .078, .066)
    for j in range(3):
        ball(lime if j==0 else mint, s*(.719+(j%2)*.051), .141+.105*(j-1),
             .379 - .009*(j-1)**2, .084, .067, .058, rz=.395*s)


# Night Shift. Raised, candy-colored VU bars. Repeat the pattern on the shells.
k.start('hpsynth')
headphones(inkblue, indigo, grape, iris, pool, square=True)
spectrum = [pool, mint, lemon, orange, rose, pink, violet, sky, pool]
for j, (h, c) in enumerate(zip([.15, .262, .373, .248, .438, .32, .168, .284, .147], spectrum)):
    with on_band((j-4)*.171):
        puff(c, 0, h*.5-.041, 0, .122, h+.054, .215)
        puff(milk, 0, h-.066, .105, .071, .036, .027)
for s in sides:
    with cap(s):
        puff(ink, 0, 0, .01, .56, .517, .073)
        for j, h in enumerate((.151, .274, .376, .183, .276)):
            puff(spectrum[2*j], (j-2)*.09, 0, .051, .053, h, .046)
    for j in range(3):
        puff([pink, lemon, mint][j], .935*s, .026+.102*j, .376, .157, .047, .039)


# Counting Sheep. Soft scalloped fleece, two folded ears and a pair of coiled horns.
k.start('hpsheep')
headphones(iris, violet, cream, lilac, shell)
cord('coutureHorn', [((.262-.025*a)*sin(a), (.262-.025*a)*cos(a), .007*a, .083-.0054*a)
                      for a in [-.55 + i*.431 for i in range(20)]], steps=3, n=16)
for i in range(-4, 5):
    with on_band(.224*i, .915):
        ball(ivory if i%2 else milk, 0, .016*cos(i), -.009, .312, .328+.061*cos(i), .445)
        ball(cream, 0, -.043, .136, .207, .165, .173)
for s in sides:
    with cap(s):
        coin(leather, 0, 0, .022, .575, .066)
        piece('coutureHorn', toffee, 0, -.026, .07)
    with pose(s*.856, .889, .065, rz=-s*1.032):
        leaf(apricot, 0, 0, 0, .234, .551, .174)
        leaf(pink, .003, .017, .068, .143, .419, .092)
    ball(ivory, s*.815, .449, .191, .239, .264, .267)
    ball(milk, s*.774, .336, .302, .179, .193, .199)
with pose(-.674, .836, .165, rz=.58):
    for s in sides:
        puff(rose, s*.086, 0, 0, .147, .134, .094, rz=-s*.164)
    ball(blush, 0, 0, .027, .103, .109, .089)



# Hat counter. The little hats all start on the Y=0 plane.
# Sky Scout. Shearling, saddle-stitched panels, a bridge and two blown-glass lenses.
k.start('hapilot')
loft('coutureHelmet', [(0, .718, .518), (.042, .795, .58), (.176, .845, .606),
                       (.343, .84, .606), (.551, .761, .58), (.712, .636, .504),
                       (.844, .446, .387), (.918, .218, .203), (.935, .045, .045)], n=56)
piece('coutureHelmet', leather, 0, 0, -.046)
piece('ring', cream, 0, .111, -.036, 1.792, 1.424, 1.316)
piece('ring', cocoa, 0, .399, -.036, 1.749, 1.707, 1.29)
panel = [(.343, .84, .606), (.551, .761, .58), (.712, .636, .504), (.844, .446, .387)]
stitch = [(.249, y, .004 + d*sqrt(1-(.249/w)**2), .016) for y, w, d in panel]
cord('coutureTopstitch', stitch + [(.249, .904, .151, .016), (.249, .916, 0, .016),
                                  (.249, .904, -.151, .016)] +
     [(x, y, -z, r) for x, y, z, r in reversed(stitch)], steps=5)
for s in sides:
    with pose(s*.343, .501, .512, rx=-.199, ry=s*.239):
        coin(cocoa, 0, 0, -.031, .693, .171, .614)
        rim(amber, 0, 0, .055, .66, .593, .823)
        coin(petrol, 0, 0, .061, .536, .066, .469)
        ball(pool, 0, 0, .095, .468, .409, .146)
        ball(ice, -.091, .058, .158, .071, .199, .036, rz=-.627)
        ball(milk, .022, .114, .151, .061)
    with pose(.859*s, .24, -.044, ry=s*HALF):
        puff(chestnut, 0, 0, 0, .484, .472, .152)
        puff(toffee, 0, .149, .044, .57, .202, .139)
        coin(amber, 0, .139, .121, .164, .069)
        coin(chestnut, 0, .138, .161, .062, .025)
        for i in (-1, 0, 1):
            puff(cream, .116*i, -.129, .075, .06, .024, .025)
    piece('coutureTopstitch', toffee, 0, 0, -.046, ry=0 if s>0 else PI)
puff(brass, 0, .516, .651, .241, .116, .103)
puff(chestnut, 0, .51, .69, .128, .122, .069)
puff(toffee, 0, .406, -.652, .366, .202, .081)
for i in sides:
    ball(amber, .109*i, .408, -.684, .082)


# Jasmine Kettle. A tapered spout and curled ear handle flank a thrown pot.
k.start('hatea')
k.lathe('couturePot', [(.227, -.5), (.283, -.492), (.305, -.455), (.299, -.405),
                       (.39, -.351), (.461, -.229), (.495, -.094), (.5, .01),
                       (.488, .118), (.45, .245), (.382, .344), (.323, .397),
                       (.314, .438), (.334, .461), (.337, .485), (.327, .5)], 64)
piece('couturePot', 0x8FD9C3, 0, .476, 0, 1.393, .953, 1.363)
drum(pine, 0, .04, 0, .877, .109, .856)
piece('ring', pine, 0, .066, 0, .947, .641, .932)
piece('ring', amber, 0, .906, 0, .941, .499, .912)
ball(pine, 0, .96, 0, .913, .323, .886)
piece('ring', mint, 0, .944, 0, 1.014, .65, .99)
drum(amber, 0, 1.123, 0, .222, .079)
ball(lemon, 0, 1.221, 0, .283, .19, .283)
cord('coutureTeaHandle', [(-.41, .774, -.016, .099), (-.696, .927, -.027, .097),
                          (-.917, .869, -.029, .077), (-.953, .631, -.028, .066),
                          (-.831, .412, -.015, .065), (-.613, .3, -.002, .092)], 5, 18)
piece('coutureTeaHandle', pine, 0, 0, 0)
loft('coutureSpout', [(.323, .069, .056, .552), (.409, .193, .189, .608),
                     (.56, .174, .19, .717), (.728, .105, .108, .827),
                     (.867, .101, .107, .876), (.943, .127, .127, .911),
                     (.965, .135, .14, .919)], n=36, steps=3)
piece('coutureSpout', mint, 0, 0, 0)
with pose(.926, .966, 0, rz=-.197):
    drum(pine, 0, 0, 0, .282, .054)
    drum(inkblue, 0, .024, 0, .212, .018)
    piece('ring', amber, 0, .033, 0, .295, .469, .295)
with pose(0, .48, .666, rx=-.1):
    petals(0, 0, -.003, .421, [ivory, milk], amber, 5)
for s in sides:
    with pose(s*.336, .514, .573, ry=.494*s):
        leaf(ivy, 0, .034, 0, .105, .269, .092, rz=-s*.967)
        leaf(pine, -.02*s, -.078, 0, .079, .217, .067, rz=s*1.365)
    ball(amber, s*.232, .704, .563, .064)
with pose(0, .49, -.664, ry=PI):
    petals(0, 0, 0, .352, [ivory], amber, 5, -.23)


# Tiny Terminal. Chamfered case, curved phosphor, vent slots and raised key rows.
k.start('haterminal')
puff(inkblue, 0, .062, -.039, 1.604, .122, 1.122)
puff(toffee, 0, .166, -.036, 1.887, .229, 1.389)
puff(cream, 0, .211, -.037, 1.87, .214, 1.382)
puff(cream, 0, .782, -.234, 1.486, 1.102, .989)
puff(0xDBA877, 0, .77, -.623, 1.189, .788, .256)
puff(toffee, -.075, .787, .226, 1.201, .926, .216)
puff(inkblue, -.075, .795, .278, 1.127, .834, .196)
puff(pine, -.075, .799, .326, .977, .689, .149)
puff(0x206B61, -.075, .807, .356, .9, .624, .106)
for s in sides:
    puff(dew, -.075+s*.172, .843, .414, .09, .159, .052)
    puff(mint, -.075+s*.26, .743, .411, .09, .038, .036)
    with pose(.722*s, .81, -.288, ry=s*HALF):
        for j in range(5):
            # Follow the rounded shoulder of the case at the uppermost slot.
            puff(leather, 0, .083*j, .008 if j == 4 else .015, .369, .049, .032,
                 rx=-.25 if j == 4 else 0)
        puff(apricot, 0, -.277, .019, .458, .234, .043)
        puff(chestnut, -.071, -.276, .043, .209, .076, .032)
        coin(ivy, .115, -.278, .045, .088, .036)
piece('coutureSmile', dew, -.071, .741, .416, 1.21)
puff(ice, -.347, 1.042, .407, .143, .034, .027, rz=.047)
coin(chili, .587, .597, .261, .151, .068)
for j in range(3):
    puff(leather, .584, .879+j*.074, .237, .113, .037, .052)
puff(chestnut, .084, .159, .646, .681, .041, .051)
ball(ivy, .601, .166, .656, .088, .059, .045)
for j in range(2):
    for i in range(-4, 5):
        if j and abs(i)<2:
            continue
        c = (chili if i==-4 else pool if i==4 else ivory) if not j else 0xF5D4A4
        puff(c, .174*i, .333, .422+j*.137, .152, .079, .114)
puff(amber, 0, .335, .559, .489, .081, .114)
for i in range(-3, 4):
    puff(cocoa, i*.129, .811, -.754, .054, .375, .041)
puff(inkblue, .263, .537, -.749, .261, .078, .037)


# Ski Lodge. Ribbed merino cuff, little stranded chevrons and a shaggy pom.
def knit(name, rows, ribs, amplitude):
    loops = []
    for y, w, d, weight in smooth(rows, 2):
        section = []
        for j in range(ribs*5):
            a = TAU*j/(5*ribs)
            t = 1 + weight*amplitude*cos(ribs*a)
            section.append((t*w*sin(a), y, t*d*cos(a)))
        loops.append(section)
    skin(name, loops)


loft('couturePurl', [(-.5, .059, .059), (-.456, .23, .224),
                     (-.37, .375, .338, .024), (-.207, .481, .431, .051),
                     (0, .508, .506, .041), (.192, .469, .456, .027),
                     (.339, .378, .409), (.45, .246, .245, -.023),
                     (.5, .052, .05, -.037)], n=16, steps=1)
k.start('habeanie')
knit('coutureCuff', [(0, .831, .612, 0), (.035, .905, .679, .44),
                     (.104, .932, .701, .95), (.261, .934, .702, 1),
                     (.333, .893, .666, .66), (.355, .797, .585, 0)], 34, .017)
knit('coutureKnit', [(.225, .807, .598, 0), (.379, .824, .631, 1),
                     (.634, .777, .61, 1), (.831, .667, .54, .88),
                     (1.029, .474, .423, .67), (1.133, .244, .241, .5),
                     (1.158, .082, .077, 0)], 16, .009)
piece('coutureCuff', cherry, 0, 0, 0)
piece('coutureKnit', chili, 0, 0, 0)
piece('ring', cream, 0, .435, 0, 1.694, .537, 1.309)
piece('ring', cream, 0, .772, 0, 1.459, .446, 1.173)
for j in range(16):
    a = TAU*j/16
    with pose(.788*sin(a), .604, .617*cos(a), rx=-.15*cos(a), ry=a):
        for s in sides:
            piece('couturePurl', ivory, .047*s, 0, 0, .074, .181, .067, rz=-s*.578)
    piece('couturePurl', lemon, .778*sin(a+.196), .591, .611*cos(a+.196), .069, .082, .069)
puff(toffee, -.442, .186, .61, .297, .218, .093, ry=-.433)
with pose(-.465, .186, .652, ry=-.433):
    glint(0, 0, 0, .15, ivory)
ball(cream, -.032, 1.308, -.02, .504, .471, .511)
for j in range(10):
    a = TAU*j/10
    ball(ivory if j%3 else straw, -.032+.164*cos(a), 1.319+.043*sin(j*4),
         -.02+.164*sin(a), .226, .247, .223)
for j in range(4):
    ball(milk, -.032+.103*cos(j*HALF), 1.472, -.02+.102*sin(j*HALF), .223)


# Plein Air. Asymmetric wool and a pin made from a paint palette and two brushes.
k.start('haberet')
loft('coutureBeret', [(0, .636, .489), (.061, .721, .549), (.184, .839, .617, -.055),
                      (.291, .961, .675, -.091), (.395, 1.007, .703, -.103),
                      (.514, .966, .695, -.123), (.657, .791, .628, -.158),
                      (.754, .505, .447, -.212), (.806, .209, .237, -.251),
                      (.822, .061, .058, -.284)], .95, 56, 3)
piece('coutureBeret', chili, .095, 0, 0)
drum(ink, .086, .046, 0, 1.537, .174, 1.207)
piece('ring', cherry, .055, .126, 0, 1.688, .62, 1.243)
drum(cherry, -.194, .851, .014, .103, .229, rz=.159)
ball(cherry, -.213, .957, .014, .101, .085, .106)
with pose(.464, .435, .579, ry=.406, rz=-.155):
    for i, (a, c) in enumerate([(.296, pool), (-.324, rose)]):
        with pose(.128*i, .098, 0, rz=a):
            drum(chestnut, 0, .166, 0, .071, .603)
            drum(lemon, 0, .438, 0, .096, .155)
            leaf(c, 0, .608, 0, .127, .231, .111)
    ball(cream, 0, .023, .091, .639, .439, .119, rz=.203)
    ball(toffee, -.105, -.005, .153, .116, .1, .022)
    for j, (x, y, c) in enumerate([(-.209, .094, cherry), (-.089, .16, orange),
                                    (.054, .169, lemon), (.184, .125, ivy),
                                    (.226, .002, blue), (.132, -.086, violet)]):
        ball(c, x, y, .142, .104, .096, .056, rz=.224*j)


# Velvet Rabbit. The lining bends with the folded ear. A carrot pins the wrap.
k.start('hahare')
loft('coutureWrap', [(0, .687, .512), (.048, .862, .65), (.152, .936, .7),
                     (.253, .909, .675), (.372, .721, .578), (.444, .469, .367),
                     (.464, .122, .084)], n=48)
piece('coutureWrap', violet, 0, 0, 0)
piece('ring', lilac, 0, .23, 0, 1.937, 1.237, 1.446, rz=-.064)
piece('ring', iris, 0, .137, 0, 1.943, 1.22, 1.45, rz=.056)
loft('coutureLongEar', [(0, .133, .123), (.201, .173, .151, -.044),
                        (.586, .237, .163, -.128), (.917, .241, .142, -.176),
                        (1.141, .176, .126, -.158), (1.253, .079, .073, -.124),
                        (1.267, .024, .026, -.112)], steps=3)
piece('coutureLongEar', lilac, -.312, .275, .005)
piece('coutureLongEar', pink, -.372, .412, .096, .634, .709, .578, rz=.049)
loft('coutureBentEar', [(0, .151, .117), (.237, .191, .148, .034),
                         (.534, .232, .155, .113, .016), (.765, .244, .191, .177, .05),
                         (.886, .226, .155, .225, .081), (.974, .157, .123, .252, .111),
                         (1.007, .068, .067, .269, .135)], steps=3)
piece('coutureBentEar', lilac, .303, .275, -.043)
piece('coutureBentEar', pink, .304, .391, .055, .627, .808, .62, rz=-.078)
with pose(.639, 1.024, .227, rx=.484, rz=.701):
    ball(lilac, 0, 0, 0, .448, .709, .309)
    ball(shell, 0, -.073, .113, .244, .426, .119)
with pose(.094, .264, .685, rx=-.197, rz=-.903):
    ear(orange, 0, 0, .015, .248, .446, .151, rz=PI)
    for j in (-1, 0, 1):
        leaf(ivy if not j else fir, j*.074, .238-.021*abs(j), .017, .099,
             .211, .075, rz=-j*.64)
    for j in range(2):
        puff(straw, .038*(-1)**j, .082-j*.105, .079, .095, .027, .03)


# Desert Bloom. Thrown terracotta, warm stones and a fluted barrel cactus.
k.start('hacactus')
k.lathe('couturePlanter', [(.322, -.5), (.363, -.484), (.381, -.424),
                           (.443, .097), (.48, .159), (.5, .213), (.499, .404),
                           (.48, .484), (.465, .5), (.379, .486), (.373, .374)], 52)
piece('couturePlanter', 0xCE6646, 0, .272, 0, 1.824, .544, 1.412)
piece('ring', apricot, 0, .479, 0, 1.852, .681, 1.439)
drum(chestnut, 0, .491, 0, 1.489, .056, 1.131)
knit('coutureCactus', [(.409, .186, .176, .122), (.623, .267, .25, .827),
                       (1.082, .291, .288, 1), (1.318, .258, .242, .944),
                       (1.444, .162, .148, .804), (1.476, .038, .033, 0)], 10, .063)
piece('coutureCactus', 0x47A56B, -.039, 0, -.054)
cord('coutureArm', [(0, 0, 0, .119), (.178, .008, 0, .118), (.301, .085, 0, .134),
                    (.334, .234, -.008, .146), (.336, .42, -.016, .143)], 5, 20)
piece('coutureArm', ivy, .153, .694, -.045, 1.042)
piece('coutureArm', 0x69B351, -.221, .817, .026, .944, .778, .951, ry=PI)
for j in range(12):
    a = TAU*j/12
    ball([toffee, cream, apricot][j%3], .55*sin(a), .525, .394*cos(a),
         .172+.041*sin(9*j), .124, .151)
    with pose(.728*sin(a), .208, .572*cos(a), ry=a):
        puff(cream if j%2 else lemon, 0, 0, 0, .131, .131, .074, rz=PI/4)
for j in range(8):
    a = TAU*j/8
    for y in (.873, 1.153):
        piece('couturePurl', straw, -.039+.289*sin(a), y+.073*(j%2), -.054+.285*cos(a), .053, .093, .054)
with pose(-.171, 1.423, .091, rx=-.42, ry=-.396):
    petals(0, 0, 0, .412, [rose, pink], lemon, 6, .188)
with pose(.522, 1.222, .05, rx=-.635):
    petals(0, 0, 0, .236, [orange, amber], chili, 5)


# Butter Crescent. The pastry tapers into two rolled tips above a folded napkin.
k.start('hacroissant')
loft('coutureNapkin', [(0, .706, .535), (.054, .808, .613), (.146, .879, .663),
                       (.222, .848, .637), (.289, .696, .542), (.314, .095, .072)],
     power=.739, n=40)
piece('coutureNapkin', ocean, 0, 0, 0)
loft('coutureBraid', [(.106, .839, .632), (.126, .881, .668), (.153, .89, .674),
                      (.176, .878, .671), (.189, .814, .611)], power=.739, n=40)
piece('coutureBraid', ivory, 0, 0, 0)
cord('coutureButter', [(-.815, .416, .257, .081), (-.81, .466, .186, .129),
                       (-.691, .561, .042, .201), (-.396, .616, -.079, .293),
                       (0, .662, -.121, .373), (.396, .616, -.079, .293),
                       (.691, .561, .042, .201), (.81, .466, .186, .129),
                       (.815, .416, .257, .081)], 5, 24)
piece('coutureButter', 0xBA5A24, 0, 0, 0)
loft('couturePastry', [(-.5, .232, .273), (-.412, .401, .416), (-.274, .471, .483),
                       (.027, .496, .5), (.274, .483, .463), (.411, .447, .429),
                       (.484, .389, .37), (.5, .311, .301)], .93, n=32)
for s in sides:
    for x, y, z, w, h, d, yaw, pitch, c in [
        (.332, .644, -.076, .767, .454, .817, .302, .109, 0xF09940),
        (.604, .594, .012, .613, .345, .655, .553, .217, 0xF6A64D),
        (.786, .504, .154, .408, .287, .453, 1.016, .409, 0xE48C38)]:
        with pose(s*x, y, z, ry=-s*yaw, rz=-s*(HALF+pitch)):
            piece('couturePastry', c, 0, 0, 0, w, h, d)
    ear(0xF7A849, .835*s, .428, .292, .272, .373, .309, ry=-1.53*s, rz=-1.951*s)
    ball(straw, s*.474, .779, .222, .079, .145, .082, rz=-s*.228)
piece('couturePastry', 0xFFB351, 0, .675, -.066, .842, .538, .916, rz=HALF-.118)
for i in range(3):
    ball(cream, -.14+.134*i, .843+.039*(i%2), .331-.017*abs(i-1), .081, .049, .078, rz=-.45+.42*i)
with pose(.375, .267, .587, ry=.288, rz=-.88):
    link(brass, (0, -.246, 0), (0, .287, 0), .032)
    for j in range(3):
        for s in sides:
            leaf(lemon, .059*s, -.109+.117*j, .012, .094, .167, .069, rz=-s*.62)
    leaf(straw, 0, .269, .01, .099, .177, .079)


# Moonlit Moth. Two layers of curved wing scales and pearly eyespots.
k.start('hamoth')
piece('coutureWrap', indigo, 0, 0, 0, 1, .802, 1)
piece('ring', amber, 0, .157, 0, 1.959, .536, 1.461)
piece('ring', violet, 0, .231, 0, 1.882, .649, 1.374)
cut('coutureWing', [(-.399, -.237), (-.296, .031), (-.125, .236), (.068, .388),
                    (.334, .512), (.458, .491), (.456, .312), (.388, .055),
                    (.245, -.177), (.033, -.271), (-.237, -.337)], .149, .046)
cut('coutureTrain', [(-.291, .132), (-.078, .247), (.262, .23), (.411, .091),
                     (.419, -.125), (.292, -.196), (.314, -.437), (.224, -.585),
                     (.109, -.571), (.135, -.338), (-.049, -.259), (-.226, -.153)], .141, .035)
for s in sides:
    with pose(0, .816, .372, ry=.278*s):
        with pose(.428*s, -.13, -.02, ry=PI if s<0 else 0):
            piece('coutureTrain', grape, 0, 0, 0, 1)
            piece('coutureTrain', violet, 0, 0, s*.042, .837, .861, .881)
            leaf(lilac, .112, -.179, s*.104, .161, .287, .067, rz=.529)
        with pose(.417*s, .169, .086, ry=PI if s<0 else 0):
            piece('coutureWing', petrol, 0, 0, 0, 1.109, 1.128, 1)
            piece('coutureWing', pool, -.012, -.016, s*.047, .941, .904, .919)
            leaf(mint, -.082, -.067, s*.109, .143, .539, .085, rz=-1.015)
            leaf(ice, .138, .239, s*.097, .084, .318, .071, rz=-.947)
            coin(inkblue, .164, .027, s*.118, .222, .046)
            rim(lemon, .164, .027, s*.144, .209)
            ball(milk, .135, .05, s*.158, .061, .074, .04)
        with pose(.473*s, .209, -.006, ry=PI):
            leaf(ivy, 0, 0, 0, .197, .511, .116, rz=s*.956)
            coin(0x197A82, -.127*s, -.063, .013, .189, .066)
            coin(straw, -.127*s, -.063, .045, .1, .034)
        with pose(.465*s, -.18, -.088, ry=PI):
            leaf(violet, 0, 0, 0, .131, .267, .081, rz=-s*.539)
    piece('coutureFeelers', amber, .041*s, 1.065, .531, .81, ry=PI if s<0 else 0)
    ball(lemon, .224*s, 1.349, .541, .084)
    with pose(.447*s, .201, .601, ry=s*.434):
        glint(0, 0, 0, .131, straw)
puff(grape, 0, .401, .407, .211, .454, .139)
coin(amber, 0, .384, .514, .257, .085)
ball(mint, 0, .384, .558, .195, .195, .115)
glint(-.026, .41, .61, .071)
ball(inkblue, 0, .826, .501, .213, .638, .174)
for j in range(3):
    ball(amber, 0, .664+.096*j, .584, .141+.021*j, .082, .066)
ball(lemon, 0, 1.033, .511, .215, .216, .193)


# Duck Weather. The rain and wizard hats share a curled, elliptical brim.
def brim(name, wave):
    loops = []
    for r, y in [(.308, .03), (.598, .024), (.869, .006), (.974, .029),
                 (.997, .057), (1, .089), (.988, .12), (.947, .137),
                 (.79, .186), (.662, .277), (.536, .32), (.411, .349)]:
        row = []
        for i in range(64):
            a = TAU*i/64
            edge = (.54*cos(2*a-.88) + .46*sin(3*a-.071))*wave*r**3
            row.append((r*sin(a), y+edge, r*cos(a)))
        loops.append(row)
    skin(name, loops)


k.start('harain')
brim('coutureRainBrim', .048)
drum(amber, 0, .055, 0, 1.407, .11, 1.063)
piece('coutureRainBrim', 0xFFA92F, 0, .033, 0, 1.026, 1, .763)
loft('coutureOilskin', [(.138, .73, .534), (.358, .714, .545), (.654, .66, .52),
                        (.826, .592, .467), (.899, .454, .369), (.923, .171, .149)],
     n=48, steps=3)
piece('coutureOilskin', lemon, 0, 0, 0)
drum(ocean, 0, .374, 0, 1.479, .19, 1.129)
piece('ring', pool, 0, .462, 0, 1.505, .411, 1.16)
with pose(-.141, .961, .024, ry=-.39):
    ball(amber, 0, .068, 0, .562, .391, .731)
    ball(straw, 0, .276, .126, .467, .453, .429)
    puff(orange, 0, .217, .329, .329, .076, .205)
    puff(apricot, 0, .249, .333, .346, .062, .212)
    leaf(amber, 0, .139, -.282, .211, .367, .145, rx=-.91)
    for s in sides:
        ball(ink, .146*s, .314, .284, .056, .077, .048)
        leaf(lemon, .248*s, .089, -.058, .134, .374, .21, rx=-1.214)
for x, y, z, w in [(-.468, .597, .383, .101), (.317, .688, .452, .145),
                   (.493, .584, .365, .089), (-.599, .614, -.265, .115),
                   (.296, .673, -.456, .129)]:
    ear(pool, x, y, z, w, w*1.28, .084, ry=atan2(x, z))
    ball(ice, x-.021, y+.016, z+copysign(.029, z), .037)
with pose(.405, .373, .45, ry=.53):
    coin(ivory, 0, 0, 0, .206, .081)
    ear(blue, 0, 0, .046, .097, .143, .049)


# Potion Class. The tip curls over a soft crease, with a corked vial on the belt.
k.start('hawizard')
brim('coutureFelt', .126)
drum(indigo, 0, .083, 0, 1.389, .166, 1.042)
piece('coutureFelt', 0x443161, 0, .078, 0, 1.043, 1, .749)
bend('coutureWizard', [(0, .233, 0, .751, .511, 0), (.021, .319, 0, .709, .52, 0),
                       (.063, .529, 0, .603, .462, 0), (.11, .799, 0, .491, .391, 0),
                       (.168, .959, 0, .394, .321, -.046), (.149, 1.026, 0, .406, .316, -.064),
                       (.135, 1.111, -.008, .335, .286, .045),
                       (.021, 1.305, -.041, .262, .24, .505),
                       (-.131, 1.438, -.074, .211, .177, 1.083),
                       (-.302, 1.488, -.097, .146, .149, 1.553),
                       (-.464, 1.458, -.109, .103, .112, 1.947),
                       (-.574, 1.384, -.118, .061, .069, 2.243),
                       (-.636, 1.316, -.127, .016, .016, 2.348)], n=44, steps=3)
piece('coutureWizard', grape, 0, 0, 0)
ball(amber, -.623, 1.328, -.124, .115)
link(lemon, (-.623, 1.293, -.124), (-.623, 1.198, -.124), .027)
glint(-.623, 1.128, -.124, .203, lemon)
loft('coutureSash', [(.324, .678, .473, .026), (.341, .728, .538, .027),
                     (.379, .713, .533, .033), (.546, .631, .486, .065),
                     (.589, .603, .466, .074), (.593, .567, .414, .063)], n=48)
piece('coutureSash', 0x952F5B, 0, 0, 0)
with pose(.026, .462, .511, rx=-.231):
    puff(amber, 0, 0, 0, .352, .29, .079)
    puff(plum, 0, 0, .041, .245, .181, .043)
    puff(lemon, .119, 0, .068, .139, .041, .041)
for x, y, z, w, a in [(-.212, .817, .292, .201, -.56), (.319, .718, .371, .121, .39),
                      (.13, 1.228, .235, .144, .08),
                      (-.191, .744, -.327, .155, -2.65), (.108, 1.137, -.291, .18, 3.03)]:
    glint(x, y, z, w, straw, ry=a, rx=-.57 if x<0 and z>0 else -.296*cos(a), rz=.124)
with pose(.56, .913, -.074, rz=.265):
    glint(0, 0, 0, .153, straw, ry=1.825)
for x, y, z in [(-.396, .687, .217), (.032, .949, .302), (.171, .824, .372),
                (.34, 1.143, -.233), (-.019, 1.052, -.283)]:
    ball(lemon, x, y, z, .058)
with pose(.589, .434, .346, ry=.549, rz=-.338):
    k.lathe('coutureVial', [(.112, -.187), (.133, -.18), (.162, -.146),
                            (.174, -.076), (.17, -.025), (.16, .003),
                            (.156, .013), (.131, .017)], 40)
    piece('vase', ice, 0, 0, 0, .326, .391, .263)
    piece('coutureVial', pool, 0, 0, 0, 1, 1, .828)
    drum(leather, 0, .206, 0, .133, .144)
    piece('ring', amber, 0, .155, 0, .227, .419, .216)
    ball(milk, -.061, .004, .126, .046, .089, .045, rz=-.198)


# Campfire Club. A tiny campsite set on a moss-green cap.
k.start('hacamper')
piece('coutureNapkin', pine, 0, 0, 0, 1.067, .897, 1.042)
drum(fir, 0, .228, 0, 1.926, .109, 1.421)
piece('ring', ivy, 0, .205, 0, 1.977, .784, 1.475)
cut('coutureTent', [(-.531, -.397), (0, .47), (.531, -.397)], .88, .072)
with pose(-.139, .621, -.152, ry=.092):
    piece('coutureTent', orange, 0, 0, 0)
    piece('coutureTent', rust, 0, -.081, .077, .797, .786, .842)
    piece('coutureTent', inkblue, 0, -.122, .176, .626, .699, .641)
    for s in sides:
        link(straw, (.482*s, -.348, .406), (.011*s, .409, .406), .056, 'both')
        link(amber, (.343*s, -.341, .429), (.046*s, .144, .45), .064, 'both')
        link(chestnut, (.492*s, -.327, -.403), (.492*s, -.327, .403), .076)
        ball(ivory, .249*s, -.164, .466, .089, .063, .053)
    ball(petrol, 0, -.247, .421, .245, .22, .135)
    for s in sides:
        ball(lemon, .051*s, -.231, .479, .045, .063, .034)
        for z in (-.276, .259):
            link(apricot, (.471*s, -.327, z), (.024*s, .402, z), .038)
    drum(chestnut, 0, .4, 0, .069, .981, rx=HALF)
    drum(toffee, 0, .526, .218, .052, .36)
    ball(lemon, 0, .694, .218, .087)
    puff(chili, .114, .602, .219, .244, .148, .063)
    puff(cream, .069, .608, .247, .047, .144, .023)
    with pose(0, 0, -.439, ry=PI):
        puff(rust, 0, -.104, 0, .373, .25, .066)
        puff(amber, 0, -.104, .034, .315, .207, .041)
        puff(chestnut, 0, -.104, .063, .031, .215, .033)
        puff(chestnut, 0, -.104, .064, .326, .032, .034)
for x, z, w in [(.543, -.238, .916), (.685, .025, .632), (-.688, -.174, .596)]:
    with pose(x, .265, z, scale=w):
        drum(leather, 0, .212, 0, .119, .493)
        for j, c in enumerate((pine, ivy, 0x51AD68)):
            ear(c, 0, .467+.207*j, 0, .578-.077*j, .573, .569-.077*j)
with pose(.359, .314, .422):
    for s in sides:
        drum(chestnut, 0, .036, 0, .093, .437, ry=s*.638, rz=HALF)
    ear(chili, 0, .191, -.006, .238, .339, .222, rz=-.236)
    ear(amber, -.037, .187, .066, .172, .302, .158, rz=.353)
    ear(straw, -.015, .136, .128, .109, .148, .097, rz=-.153)
for j in range(6):
    ball([mint, ivy, 0x9EC463][j%3], -.683+.121*j, .277, .395+.106*sin(j*.61),
         .135+.048*cos(j), .097+.045*cos(j), .149)


# The haberdashery. All front pieces face +Z. Broad bands recede toward the
# shoulders, leaving space at the center for a clasp, knot or pocket.
def drape(name, points, halfwidth, depth, power=.49, steps=4):
    rows = []
    for j, (x, y, z) in enumerate(points):
        x1, y1, _ = points[max(0, j-1)]
        x2, y2, _ = points[min(len(points)-1, j+1)]
        rows.append((x, y, z, halfwidth, depth, atan2(-(x2-x1), y2-y1)))
    bend(name, rows, power, n=16, steps=steps, end=min(.064, depth*.74))


drape('coutureCollar', [(-.84, .195, -.086), (-.595, .107, -.014), (-.307, .032, .032),
                        (0, 0, .043), (.307, .032, .032), (.595, .107, -.014),
                        (.84, .195, -.086)], .137, .083)
drape('coutureHarness', [(-.871, .39, -.064), (-.676, .245, .004), (-.527, .057, .029),
                         (-.36, -.089, .041), (0, -.157, .045), (.36, -.089, .041),
                         (.527, .057, .029), (.676, .245, .004), (.871, .39, -.064)], .069, .05)
drape('coutureSling', [(-.813, .442, -.095), (-.622, .307, -.04), (-.339, .14, .025),
                       (.069, -.076, .056), (.488, -.202, .008), (.87, -.286, -.059)], .105, .054)
cut('coutureLapels', [(.024, .138), (.581, .408), (.879, .237), (.561, -.263),
                      (.164, -.156)], .116, .048)
bend('coutureRibbon', [(0, 0, 0, .074, .051, -HALF), (.138, 0, 0, .138, .085, -HALF),
                       (.357, 0, 0, .244, .106, -HALF), (.546, 0, 0, .31, .117, -HALF),
                       (.635, 0, 0, .278, .113, -HALF), (.674, 0, 0, .18, .098, -HALF),
                       (.686, 0, 0, .071, .052, -HALF)], .633, 28)


def twin(shape, c, x, y, z, w=1, h=None, d=None, yaw=0):
    for s in sides:
        piece(shape, c, x*s, y, z, w, h, d, ry=yaw*s if s>0 else PI-yaw)


def pin(c, x, y, z, w):
    coin(brass, x, y, z, w, w*.35)
    ball(c, x, y, z+w*.16, w*.868, w*.868, w*.37)


# Curtain Call. Pleated silk bow with a pearly shirt stud.
k.start('tietux')
twin('coutureLapels', inkblue, 0, -.018, .027, 1.035, 1.097, .985, yaw=.106)
twin('coutureLapels', ivory, 0, .031, .061, .937, .991, .811, yaw=.106)
puff(inkblue, 0, -.161, .06, .389, .566, .154)
puff(ivory, 0, -.159, .096, .273, .531, .137)
pin(lemon, 0, -.327, .164, .103)
twin('coutureRibbon', cherry, 0, .052, .175, 1.039, 1, .941, yaw=.078)
for s in sides:
    for t in sides:
        ball(chili, s*.37, .053+t*.082, .237, .429, .127, .085, rz=s*t*.304)
    ball(0x832039, s*.347, .055, .242, .369, .053, .075)
puff(0x8B1F40, 0, .047, .258, .357, .378, .233)
puff(chili, 0, .053, .307, .271, .348, .173)
glint(-.046, .134, .387, .096, blush)


# Snow Day. Two overlapping wool turns, a tucked end, stripes and cut fringes.
k.start('tiescarf')
drape('coutureWool', [(-.841, .238, -.097), (-.586, .163, .011), (-.234, .093, .072),
                      (.161, .072, .084), (.537, .134, .051), (.849, .248, -.088)],
      .176, .142, .778)
piece('coutureWool', cherry, 0, -.068, -.012)
piece('coutureWool', chili, 0, .088, .014, .983, .864, .914, rz=.054)
with pose(.478, -.079, .153, rz=.464):
    puff(cherry, 0, 0, 0, .321, .706, .151)
    for y in (-.137, -.266):
        puff(amber, 0, y, 0, .333, .068, .161)
    for i in range(-2, 3):
        puff(chili, .059*i, -.377+.021*cos(i*3), .011, .054, .164, .093, rz=i*.084)
with pose(.268, -.082, .222, rz=-.163):
    puff(chili, 0, 0, 0, .397, .724, .191)
    for y, c in ((-.221, cream), (-.301, lemon)):
        puff(c, 0, y, .004, .406, .076, .201)
    for i in range(-2, 3):
        puff(cherry, .074*i, -.39+.014*cos(i*3), .014, .066, .167, .095, rz=i*.031)
puff(0xCF3536, .263, .128, .223, .438, .412, .305, rz=-.211)
for i in range(4):
    with pose(-.618+i*.163, .219-i*.019, .144+i*.021, ry=-.24):
        for s in sides:
            ball(cream, s*.031, 0, 0, .054, .117, .058, rz=-s*.575)
with pose(.264, .136, .373, rz=-.211):
    coin(cherry, 0, 0, -.008, .234, .045)
    glint(0, 0, .021, .179, lemon)


# Field Notes. A brass-edged folding camera with leather half case and flash.
k.start('tiecamera')
piece('coutureHarness', chestnut, 0, -.011, 0)
for s in sides:
    with pose(s*.643, .197, .019, ry=.19*s, rz=-.689*s):
        puff(amber, 0, 0, 0, .217, .167, .137)
        puff(chestnut, 0, 0, .052, .132, .077, .049)
    rim(brass, s*.544, .096, .072, .186, .216, .315)
puff(cocoa, 0, -.075, .084, 1.11, .697, .233)
puff(cream, 0, -.009, .132, 1.137, .599, .199)
puff(petrol, 0, -.118, .19, 1.105, .352, .152)
puff(leather, 0, -.338, .161, 1.127, .141, .214)
puff(inkblue, -.05, .297, .118, .404, .197, .211)
puff(cream, -.05, .304, .144, .341, .189, .206)
puff(ocean, -.05, .311, .244, .211, .082, .049)
puff(ice, -.09, .32, .266, .068, .038, .022)
drum(chili, -.396, .299, .13, .169, .112)
for w, z, c in [(.622, .236, inkblue), (.569, .281, amber), (.482, .317, ink),
                (.371, .346, ocean), (.271, .365, petrol)]:
    coin(c, -.048, -.066, z, w, .074)
rim(pool, -.048, -.066, .386, .335, depth=.294)
ball(ice, -.121, .008, .401, .077, .133, .035, rz=-.607)
ball(milk, .039, -.112, .399, .052)
puff(chestnut, .362, .152, .241, .268, .151, .084)
puff(milk, .362, .154, .285, .204, .089, .036)
for i in range(3):
    puff(ivy, -.469+.054*i, .138, .235, .024, .103, .04)
pin(lemon, .395, -.126, .265, .091)


# Fix-It Kit. Blue overalls with a little workshop in the patch pocket.
k.start('tietools')
cut('coutureBib', [(-.706, -.476), (-.661, .017), (-.457, .316), (.457, .316),
                   (.661, .017), (.706, -.476)], .174, .066)
piece('coutureBib', 0x285F80, 0, 0, .032)
for s in sides:
    with pose(s*.555, .279, -.003, ry=s*.143, rz=-s*.594):
        puff(blue, 0, 0, 0, .235, .557, .127)
        puff(cream, 0, -.139, .045, .236, .201, .114)
        puff(ocean, 0, -.143, .097, .179, .161, .061)
        pin(lemon, 0, -.139, .134, .12)
    for i in range(3):
        puff(sky, .567*s, -.19+.098*i, .126, .029, .056, .028)
with pose(-.246, .015, .157, rz=.347):
    puff(lemon, 0, -.054, 0, .116, .557, .079)
    puff(apricot, 0, .218, 0, .116, .115, .085)
    ear(cream, 0, .314, 0, .11, .158, .088)
    ear(inkblue, 0, .387, 0, .072, .104, .059)
cut('coutureSpanner', [(-.067, -.331), (-.064, .031), (-.148, .136), (-.15, .245),
                       (-.066, .329), (-.066, .173), (.066, .173), (.066, .329),
                       (.15, .245), (.148, .136), (.064, .031), (.067, -.331)], .077, .028)
with pose(.153, .043, .161, rz=-.303):
    piece('coutureSpanner', 0x94B4C6, 0, 0, 0)
    puff(ice, 0, -.042, .041, .047, .19, .018)
puff(blue, 0, -.219, .192, .856, .446, .166)
puff(sky, 0, -.034, .232, .886, .094, .131)
for i in range(-3, 4):
    puff(ice, .099*i, -.368, .273, .054, .019, .024)
puff(toffee, .251, -.208, .276, .216, .189, .059)
glint(.251, -.208, .307, .134, ivory)


# Koi Bow. Two little fish meet nose to nose around a pearl.
k.start('tiekoi')
piece('coutureCollar', petrol, 0, -.051, -.018, .761, .699, .851)
for s, c, accent in [(-1, orange, chili), (1, sky, ocean)]:
    with pose(.446*s, .013, .114, ry=.105*s):
        for j in sides:
            leaf(accent, .369*s, .143*j, -.024, .183, .484, .122, rz=-s*j*.668)
            leaf(c, .377*s, .175*j, .028, .074, .262, .053, rz=-s*j*.669)
        leaf(accent, -.007*s, .192, -.016, .189, .373, .131, rz=-s*1.246)
        ball(c, 0, 0, 0, .682, .466, .291, rz=.07*s)
        ball(ivory, -.112*s, -.034, .033, .409, .386, .254)
        ball(accent, -.055*s, .124, .127, .191, .132, .067, rz=-.484*s)
        ball(ink, -.185*s, .017, .154, .082, .098, .051)
        ball(milk, -.19*s-.015, .032, .176, .032)
        ball(rose if s<0 else pink, -.144*s, -.061, .156, .086, .04, .031)
        leaf(accent, .136*s, -.073, .121, .134, .236, .074, rz=-s*1.996)
        for j in (0, 1):
            ball(cream, s*(.122+j*.086), .082-.036*j, .124-.019*j, .058, .063, .039)
rim(amber, 0, .004, .159, .327, depth=.494)
ball(ivory, 0, .004, .178, .286, .286, .23)
ball(milk, -.049, .047, .28, .074, .069, .035)


# Acorn Satchel. A leather sling, turned flap, saddle stitches and leaf fob.
k.start('tiesatchel')
piece('coutureSling', chestnut, 0, 0, 0)
with pose(-.523, .256, -.002, ry=-.257, rz=-.529):
    puff(amber, 0, 0, 0, .218, .285, .114)
    puff(leather, 0, 0, .041, .137, .202, .079)
    puff(straw, 0, -.052, .074, .169, .036, .036)
with pose(.214, -.071, .069, rz=-.113):
    puff(chestnut, 0, 0, .01, 1.126, .784, .229)
    puff(leather, 0, -.032, .057, 1.074, .673, .236)
    puff(toffee, 0, .121, .118, 1.146, .466, .208)
    for s in sides:
        for x, z in ((.208, .22), (.434, .216), (.506, .196)):
            puff(cream, s*x, -.035, z, .053, .023, .031)
        puff(cocoa, s*.329, -.141, .218, .139, .326, .08)
        pin(lemon, .329*s, -.17, .256, .094)
    puff(chestnut, 0, .096, .212, .273, .404, .111)
    puff(amber, 0, .017, .268, .308, .238, .108)
    puff(cocoa, 0, .019, .316, .19, .127, .067)
    puff(straw, 0, .065, .351, .043, .116, .046)
    rim(amber, -.586, .124, .066, .153, .195, .324)
    with pose(-.608, -.129, .126, rz=-.221):
        link(ivy, (0, .103, 0), (.038, .211, -.051), .044)
        leaf(ivy, -.106, .124, .024, .109, .227, .081, rz=1.121)
        ball(toffee, 0, -.077, .027, .214, .254, .154)
        ear(leather, 0, -.177, .027, .084, .099, .082, rz=PI)
        ball(cocoa, 0, .001, .039, .263, .145, .174)
        for i in (-1, 0, 1):
            ball(leather, .062*i, .011, .115-.011*abs(i), .03, .033, .027)
        ball(cream, -.053, -.081, .09, .041, .064, .029, rz=.24)


# Daffodil Lace. Little scallops roll up to the shoulders, with pearls in the lace.
k.start('tiepetal')
piece('coutureCollar', ivy, 0, .044, 0, 1.029, 1, .936)
for s in sides:
    for j in range(4):
        x = s*(.247+j*.176)
        y = .033 + .054*j
        z = .125 - .028*j
        with pose(x, y, z, ry=s*.162*j, rz=s*(.24+j*.057)):
            ball(ivory if j%2 else milk, 0, -.046, 0, .274, .376, .163)
            if j > 0:
                ball(amber, 0, -.124, .074, .062)
            if j > 1:
                ball(cream, 0, .087, .063, .104, .094, .051)
    for y, a, c in [(.133, .873, fir), (-.077, 1.859, ivy)]:
        leaf(c, s*.336, y, .146, .192, .541, .116, rz=-s*a)
for j in range(6):
    a = TAU*j/6
    leaf(lemon if j%2 else straw, .199*sin(a), .199*cos(a), .201, .289, .447, .137, rz=-a)
piece('funnel', apricot, 0, 0, .259, .306, .163, .306, rx=HALF)
coin(orange, 0, 0, .342, .233, .046)
rim(amber, 0, 0, .34, .35, depth=.497)
for j in range(3):
    ball(straw, .06*sin(j*TAU/3), .06*cos(j*TAU/3), .374, .066, .066, .088)


# Pocket Arcade. A coiled cord plugs into a soft, two-tone controller.
k.start('tiepad')
piece('coutureCollar', inkblue, 0, .048, 0, 1.032, 1, .904)
cord('coutureLead', [(-.728, .219, .019, .041), (-.669, .397, .016, .041),
                      (-.448, .435, .039, .039), (-.204, .354, .064, .039),
                      (-.012, .402, .058, .037), (.085, .339, .07, .037),
                      (.079, .192, .077, .04)])
piece('coutureLead', ink, 0, 0, 0)
drum(toffee, .079, .267, .079, .142, .151)
cut('coutureGamepad', [(-.733, -.291), (-.613, .204), (-.419, .296), (.419, .296),
                       (.613, .204), (.733, -.291), (.548, -.422), (.296, -.196),
                       (-.296, -.196), (-.548, -.422)], .249, .114)
piece('coutureGamepad', grape, 0, -.054, .064)
piece('coutureGamepad', lilac, 0, -.024, .119, .971, .944, .876)
coin(iris, -.398, .022, .216, .436, .075)
puff(inkblue, -.398, .022, .254, .344, .109, .087)
puff(inkblue, -.398, .022, .257, .109, .344, .091)
coin(petrol, -.398, .022, .301, .069, .032)
for j, c in enumerate((lemon, rose, mint, sky)):
    a = HALF*j+.217
    x, y = .39+.133*sin(a), .022+.131*cos(a)
    coin(inkblue, x, y, .217, .161, .05)
    coin(c, x, y, .255, .129, .071)
for s in sides:
    puff(grape, .076*s, -.104, .231, .106, .049, .044, rz=.336)
glint(0, .078, .234, .114, ivory)



# Boba Run. A tea carrier, dotted with tapioca and a slice of mandarin.
k.start('tieboba')
piece('coutureSling', berry, 0, 0, 0)
piece('coutureSling', pink, 0, 0, .034, 1, .955, .826)
with pose(-.525, .258, -.016, ry=-.194, rz=-.486):
    puff(berry, 0, 0, .067, .191, .262, .129)
    glint(0, 0, .133, .154, straw)
with pose(.212, -.089, .112, rz=-.146):
    piece('funnel', toffee, 0, -.011, 0, .699, .711, .376)
    piece('funnel', 0xF7BB81, 0, .011, .009, .688, .657, .385)
    for i, (x, y) in enumerate([(-.165, -.25), (-.062, -.254), (.047, -.25),
                                (.151, -.241), (-.123, -.153), (.105, -.139), (.008, -.086)]):
        z = .166*sqrt(1-(x/.286)**2)
        ball(cocoa, x, y, z, .102, .101, .069)
        if i%2:
            ball(toffee, x-.016, y+.01, z+.028, .024)
    puff(cream, -.211, .011, .134, .049, .224, .053, rz=.101)
    drum(ivy, .064, .426, -.019, .102, .389, rz=-.209)
    for i in range(2):
        drum(mint, .077+i*.023, .486+.102*i, -.019, .108, .053, rz=-.209)
    drum(pine, 0, .281, 0, .737, .103, .43)
    ball(mint, 0, .328, 0, .748, .186, .419)
    piece('ring', dew, 0, .327, 0, .792, .555, .444)
    puff(berry, .303, -.012, .035, .062, .621, .114, rz=-.108)
    puff(berry, -.303, -.012, .035, .062, .621, .114, rz=.108)
    coin(orange, .128, .088, .185, .236, .079)
    coin(straw, .128, .088, .223, .183, .034)
    for i in range(5):
        a = i*TAU/5
        ball(amber, .128+.051*sin(a), .088+.051*cos(a), .242, .045, .074, .028, rz=-a)
    leaf(ivy, .219, .197, .19, .072, .158, .064, rz=-1.053)


# Seafarer. Piped sailor collar, folded tie ends and an enamel anchor slide.
k.start('tieanchor')
cut('coutureSailor', [(.014, .042), (.799, .442), (.926, .063),
                      (.336, -.34), (.068, -.222)], .148, .062)
twin('coutureSailor', inkblue, 0, 0, .018, yaw=.129)
for s in sides:
    for j in range(2):
        link(cream if j==0 else sky, (s*(.309+.034*j), -.209+.093*j, .066),
             (s*(.883-.024*j), .155+.087*j, -.004), .04, 'both')
    with pose(s*.188, -.237, .093, rz=s*.544):
        puff(cherry, 0, 0, 0, .189, .521, .138)
        puff(chili, 0, 0, .038, .145, .503, .117)
        puff(straw, 0, -.17, .09, .141, .049, .036)
    leaf(chili, s*.262, .097, .094, .131, .584, .116, rz=-s*1.106)
coin(amber, 0, .025, .178, .551, .131)
coin(petrol, 0, .025, .244, .483, .087)
rim(lemon, 0, .022, .284, .486, depth=.378)
rim(ivory, 0, .139, .294, .134, depth=.174, kind='wheel')
puff(ivory, 0, -.009, .304, .045, .211, .043)
puff(ivory, 0, .059, .306, .19, .038, .041)
cord('coutureAnchor', [(-.142, -.038, 0, .023), (-.099, -.102, 0, .022),
                        (0, -.122, 0, .023), (.099, -.102, 0, .022), (.142, -.038, 0, .023)])
piece('coutureAnchor', ivory, 0, .017, .305)
for s in sides:
    ear(ivory, s*.136, -.019, .306, .089, .099, .045, rz=-s*.33)


# After Dark. Plum-lined scalloped wings and a pair of sugar fangs.
k.start('tiebat')
cut('coutureBat', [(.029, .129), (.319, .341), (.647, .421), (.978, .382),
                   (.873, .206), (.839, .036), (.879, -.181), (.702, -.113),
                   (.59, -.124), (.443, -.279), (.324, -.221), (.204, -.257),
                   (.111, -.393), (.029, -.152)], .169, .058)
twin('coutureBat', indigo, 0, .008, .053, yaw=.126)
twin('coutureBat', grape, 0, -.008, .12, .89, .74, .727, yaw=.126)
for s in sides:
    with pose(0, .001, .168, ry=s*.125):
        link(lilac, (.202*s, .096, 0), (.538*s, .214, 0), .049, 'end')
        link(violet, (.414*s, .165, 0), (.652*s, -.073, 0), .047, 'end')
        link(violet, (.331*s, .142, 0), (.372*s, -.149, 0), .047, 'end')
        glint(s*.699, .144, .008, .126, straw, rz=.195*s)
    ear(indigo, .188*s, .192, .168, .204, .386, .173, rz=-s*.39)
    ear(rose, .197*s, .198, .233, .136, .234, .079, rz=-s*.386)
ball(indigo, 0, -.041, .184, .601, .509, .316)
for s in sides:
    ball(lemon, s*.104, .004, .334, .068, .092, .036)
    ball(rose, s*.176, -.067, .302, .089, .044, .032)
    ear(milk, .061*s, -.143, .322, .071, .114, .053, rz=PI)
piece('coutureSmile', pink, 0, -.097, .339, .996)


# Trail Club. A forest neckerchief, with a little sunrise on the woggle.
k.start('tiescout')
cut('coutureKerchief', [(-.937, .31), (-.772, .441), (-.021, .269), (.792, .437),
                        (.909, .27), (.65, .038), (.014, -.547), (-.672, .015)],
    .179, .073)
piece('coutureKerchief', pine, 0, 0, .01)
piece('coutureKerchief', ivy, 0, .022, .059, .934, .928, .819)
for s in sides:
    link(lemon, (.025*s, -.431, .121), (.721*s, .179, .131), .042, 'both')
    link(mint, (.029*s, -.346, .125), (.641*s, .191, .131), .024, 'start')
piece('coutureCollar', 0x448E51, 0, .158, .089, 1.022, .823, .89)
with pose(-.577, .207, .135, rz=-.274):
    for s in sides:
        leaf(orange if s>0 else chili, s*.084, -.179, .028, .226, .478, .112,
             rz=s*.453)
    puff(amber, 0, .018, .047, .276, .251, .18, rz=.126)
    puff(leather, 0, .038, .101, .171, .203, .119, rz=.126)
    glint(0, .036, .161, .115, straw)
with pose(.081, .087, 0, scale=.906):
    coin(leather, 0, .034, .211, .652, .158)
    coin(straw, 0, .034, .279, .571, .085)
    rim(amber, 0, .034, .316, .571, depth=.437)
    coin(orange, .069, .128, .331, .139, .061)
    cut('couturePeak', [(-.21, -.108), (-.057, .143), (.107, -.108)], .069, .021)
    piece('couturePeak', ivy, 0, .006, .342)
    piece('couturePeak', pine, .137, -.022, .374, .741)
    ear(ivory, -.054, .095, .383, .087, .091, .047)
    puff(ocean, 0, -.11, .382, .327, .061, .069)


# Key to My Heart. Velvet band, heart-shaped lock, and a key on a jump ring.
k.start('tieheart')
piece('coutureCollar', plum, 0, -.094, 0, 1.036, 1.256, 1.069)
piece('coutureCollar', rose, 0, -.091, .062, .994, .936, .823)
cut('coutureHeart', [(0, -.398), (-.369, -.039), (-.398, .117), (-.323, .265),
                     (-.194, .321), (-.085, .298), (0, .206), (.085, .298),
                     (.194, .321), (.323, .265), (.398, .117), (.369, -.039)],
    .191, .078)
rim(brass, 0, .211, .109, .467, .541, .506, kind='wheel')
rim(lemon, 0, .218, .148, .438, .5, .478)
piece('coutureHeart', amber, 0, -.042, .163)
piece('coutureHeart', cherry, 0, -.049, .235, .861, .837, .716)
piece('coutureHeart', rose, 0, -.041, .26, .754, .727, .764)
coin(plum, 0, -.017, .336, .117, .042)
ear(plum, 0, -.096, .338, .107, .149, .041)
glint(-.172, .074, .336, .123, ivory)
for s in sides:
    for j in range(2):
        ball(cream, s*(.526+.178*j), .023+.06*j, .112-.036*j, .096, .096, .074)
with pose(.551, -.061, .124, rz=.339):
    rim(amber, 0, -.012, 0, .178, .162, .284)
    rim(lemon, 0, -.138, .03, .182, .182, .203, kind='wheel')
    puff(lemon, 0, -.302, .031, .064, .209, .067)
    for j in range(2):
        puff(lemon, .058, -.383+j*.078, .033, .127, .047, .053)


# Book Club. A raised spine, turned pages, a page marker and round reading specs.
k.start('tiebook')
piece('coutureCollar', leather, 0, -.025, -.043, .963, .787, .484)
cord('coutureBridge', [(-.081, 0, 0, .022), (-.053, .036, 0, .022),
                       (0, .052, 0, .023), (.053, .036, 0, .022), (.081, 0, 0, .022)])
for s in sides:
    with pose(.339*s, .015, .046, ry=.201*s, rz=.136*s):
        puff(pine, 0, 0, 0, .757, .777, .132)
        puff(toffee, 0, .004, .068, .661, .696, .083)
        puff(cream, 0, .013, .112, .654, .673, .107)
        puff(ivory, 0, .019, .147, .643, .646, .093)
        for j in range(4):
            puff(0xE8B97D, -.036*s*(j%2), .226-.109*j, .195,
                 .426 if j%2 else .509, .044, .018)
        puff(leather, .318*s, -.017, .182, .111, .061, .175)
        ball(amber, .338*s, -.017, .261, .069)
    ball(ice, s*.287, -.05, .28, .395, .396, .064)
    rim(chestnut, s*.287, -.05, .281, .476)
    rim(amber, s*.287, -.05, .299, .438, depth=.356)
    ball(milk, s*.287-.077, .029, .309, .052, .142, .027, rz=-.614)
    link(brass, (.48*s, .031, .288), (.673*s, .061, .192), .055, 'both')
drum(ivy, 0, -.031, .024, .113, .788)
piece('coutureBridge', brass, 0, -.001, .282)
cut('coutureBookmark', [(-.072, .166), (.072, .166), (.072, -.177),
                        (.001, -.118), (-.072, -.177)], .063, .018)
piece('coutureBookmark', chili, .443, -.339, .147, rz=.102)


# Launch Team. A little enamel rocket trails a pair of flames across a star field.
k.start('tierocket')
piece('coutureCollar', inkblue, 0, -.039, -.013, 1.087, 1.23, .979)
with pose(.064, .02, .179, rz=-1.039):
    for s in sides:
        leaf(chili, s*.203, -.206, -.028, .169, .44, .103, rz=s*.436)
        ball(amber, s*.212, -.303, .01, .077, .139, .073, rz=s*.436)
    drum(ink, 0, -.322, -.005, .349, .196, .203)
    drum(amber, 0, -.38, 0, .378, .101, .251)
    ear(orange, 0, -.531, -.011, .293, .435, .17, rz=PI)
    ear(lemon, 0, -.506, .038, .179, .373, .126, rz=PI-.105)
    loft('coutureHull', [(-.324, .133, .101), (-.273, .182, .126),
                         (-.171, .219, .143), (.034, .233, .166),
                         (.198, .219, .154), (.258, .206, .142),
                         (.276, .192, .127)])
    loft('coutureNose', [(.231, .196, .134), (.242, .215, .151),
                         (.274, .206, .146), (.392, .156, .109),
                         (.524, .061, .051), (.55, .019, .018)])
    piece('coutureHull', ivory, 0, 0, 0)
    piece('coutureNose', chili, 0, 0, 0)
    ball(pink, -.066, .377, .103, .046, .135, .039, rz=-.32)
    coin(ocean, 0, .071, .135, .309, .078)
    rim(amber, 0, .071, .177, .282, depth=.446)
    ball(pool, 0, .071, .178, .214, .214, .087)
    ball(ice, -.043, .116, .217, .042, .086, .029, rz=-.615)
for x, y, z, w, c in [(-.793, .161, .024, .148, lemon), (-.575, .106, .068, .094, cream),
                      (.685, .034, .051, .126, lemon), (.816, .209, .011, .113, ivory)]:
    glint(x, y, z, w, c, rx=-.08, ry=x*.29)


# Jam Session. Separate bellows, brass corner straps, bass buttons and keybed.
k.start('tiepiano')
piece('coutureHarness', cocoa, 0, .022, 0, .974, 1.094, .97)
for s in sides:
    with pose(.697*s, .318, .031, ry=.278*s, rz=-.722*s):
        puff(brass, 0, 0, 0, .212, .145, .101)
        puff(toffee, 0, 0, .039, .113, .086, .064)
for j in range(-3, 4):
    with pose(j*.107, -.061-.006*j*j, .09, rz=-.043*j):
        puff(0x802644, 0, 0, 0, .127, .626, .241)
        puff(chili, 0, 0, .116, .064, .624, .099)
        for s in sides:
            puff(cream, 0, .269*s, .155, .063, .063, .055)
for s in sides:
    puff(cherry, s*.536, -.06, .114, .389, .803, .291)
    for t in sides:
        puff(amber, s*.387, -.061+.294*t, .232, .071, .183, .11)
puff(inkblue, .556, -.058, .248, .284, .731, .093)
for i in range(8):
    puff(ivory, .553, .237-.084*i, .293, .242, .079, .063)
    if i in (0, 1, 3, 4, 5):
        puff(ink, .491, .196-.084*i, .333, .144, .046, .052)
puff(0x8B273C, -.551, -.057, .247, .271, .681, .067)
for j in range(5):
    for s in sides:
        pin(lemon if j%2 else ivory, -.55+.052*s, .176-.119*j+.024*s, .287, .076)


# Measure the transformed vertices of the actual runtime profiles.
def bounds(model):
    points = []
    for shape, color, x, y, z, w, h, d, rx, ry, rz, _ in model['parts']:
        xyz = iter(k.distance.get(shape, k.meshes[shape])[0])
        basis = Euler((rx, ry, rz), 'ZYX').to_matrix() @ Matrix.Diagonal((w, h, d))
        offset = Vector((x, y, z))
        points.extend(offset + basis @ Vector(v) for v in zip(xyz, xyz, xyz))
    lo = Vector(min(p[i] for p in points) for i in range(3))
    hi = Vector(max(p[i] for p in points) for i in range(3))
    return lo, hi


# Uniform scaling keeps the paint, bevels and silhouettes intact, including
# on tilted and asymmetric hats. Seat the lowest point on the actor's crown.
def mount_hat(name, model, lo, hi):
    size = hi - lo
    factor = max(1.802/size.x, min(2.098/size.x, 1.4/size.z))
    center = Vector(((lo.x + hi.x)/2, lo.y, (lo.z + hi.z)/2))
    assert .7 <= factor*size.y <= 1.85 and abs(factor*size.z - 1.4) < .02
    for record in model['parts']:
        pos = (Vector(record[2:5]) - center)*factor
        record[2:8] = [round(v, 5) for v in (*pos, *(Vector(record[5:8])*factor))]
    for ob in k.groups[name].objects:
        ob.location = (ob.location - Vector((center.x, -center.z, center.y)))*factor
        ob.scale *= factor


for name, model in k.models.items():
    assert len(set(map(tuple, model['parts']))) == len(model['parts']), name
    lo, hi = bounds(model)
    if name.startswith('ha'):
        mount_hat(name, model, lo, hi)
    elif name.startswith('hp'):
        # The embellishments must not hang below the .81-diameter ear pads.
        assert abs(lo.y - (.14 - .81/2)) < .001, name
    else:
        size = hi - lo
        assert name.startswith('tie') and 1.4 <= size.x <= 2.1 and .6 <= size.y <= 1.1, name
        assert lo.z < 0 and .1 <= hi.z <= .45, name


# Blender emits the UV sphere faces in varying order even with one thread.
# Keep the same tessellation, with stable indices and exact radial normals for
# the two distance meshes. The dense Blender sources stay as built by the kit.
def order_sphere(shape):
    points, _, indices = k.distance[shape]
    triples = list(zip(points[::3], points[1::3], points[2::3]))
    order = sorted(range(len(triples)), key=triples.__getitem__)
    lookup = {old: new for new, old in enumerate(order)}
    triangles = []
    for i in range(0, len(indices), 3):
        a, b, c = (lookup[j] for j in indices[i:i+3])
        triangles.append(min((a, b, c), (b, c, a), (c, a, b)))
    positions = [c or 0. for j in order for c in triples[j]]
    normals = [round(c, 6) for j in order for c in Vector(triples[j]).normalized()]
    k.distance[shape] = [positions, normals, [i for tri in sorted(triangles) for i in tri]]


order_sphere('egg')
order_sphere('bead')

# Kit.save also writes the shared closeup library. Stage it privately so a
# wardrobe rebuild can only replace the two wardrobe outputs.
root = atelier.ROOT
art = root / 'art'
art.mkdir(exist_ok=True)
with TemporaryDirectory(dir=art, prefix='couture-') as stage:
    try:
        atelier.ROOT = Path(stage)
        k.save()
    finally:
        atelier.ROOT = root
    for filename in ('couture.json', 'couture.blend'):
        (Path(stage) / 'art' / filename).replace(art / filename)

print('Saved', len(k.models), 'wearables to', art / 'couture.json')
k.proofs(dim=336, samples=6)
