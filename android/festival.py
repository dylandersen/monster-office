"""Lantern House • game studio and the night shift.

blender -b --factory-startup --python-exit-code 1 -P android/festival.py -- --check --renders
Use --check to test both mesh resolutions, including contacts and floor support.
Pass --only followed by model keys to restrict the proof renders. The export
always contains the entire set. Game axes are X right, Y up and Z forward.
"""
import json
import sys
from contextlib import contextmanager
from math import asin, atan2, ceil, cos, sin, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import atelier
from atelier import Kit, HALF, PI, TAU

k = Kit('festival')
box, soft, ball, rod, part = k.box, k.round, k.ball, k.rod, k.part
line, ring = k.line, k.ring
paint = dict(finish=True)
sides = (-1, 1)

# The glaze on the cabinet can change. Buttons, iconography, hardware, and
# illuminated parts keep their intrinsic pigments even with a dark finish.
ink, void, night, slate, fog = 0x24253f, 0x151c32, 0x343456, 0x505575, 0x8a98ad
pine, marine, teal, pool, mint = 0x18494d, 0x235976, 0x228986, 0x46c6bf, 0x99ebce
aqua, foam, milk, cream, butter = 0x63dce7, 0xcaf9ed, 0xfff6e1, 0xffe6bd, 0xffe888
honey, mango, brass, bronze = 0xffc348, 0xfb923e, 0xcf863d, 0x96502e
coral, ruby, wine, petal, candy = 0xf45c50, 0xc13249, 0x723448, 0xff9fa9, 0xf36491
plum, grape, violet, lilac = 0x573d70, 0x7957b3, 0x9b7aee, 0xd4b5ff
sky, denim, ice = 0x62b9ec, 0x365584, 0xbad7e1
walnut, cocoa, oak, maple = 0x91543b, 0x583948, 0xd28c57, 0xefb775
forest, jade, fern, bud, lime = 0x206047, 0x339263, 0x68b054, 0xadd85c, 0xddeb87


def mesh(key, points, faces):
    """Close and orient a hand-drawn profile using the Kit's mesh registry."""
    data = bpy.data.meshes.new(key)
    data.from_pydata([(x, -z, y) for x, y, z in points], [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume() > 1e-7, key
    bm.to_mesh(data)
    bm.free()
    k._put(key, bpy.data.objects.new(key, data))


def loft(key, sections):
    n = len(sections[0])
    end = (len(sections) - 1) * n
    faces = [tuple(reversed(range(n))), tuple(range(end, end + n))]
    for j in range(0, end, n):
        for i in range(n):
            a, b = j + i, j + (i + 1) % n
            faces.append((a, b, b+n, a+n))
    mesh(key, [p for row in sections for p in row], faces)


def mould(key, points, depth, bevel, steps=5):
    """Round a solid relief along its perimeter, preserving a flat face.

    Profiles are specified at their actual size in an upright XY plane.
    Each rim is a quarter circle swept along an inward offset of the path.
    """
    path = [Vector(p) for p in points]
    area = sum(a.x*b.y - a.y*b.x for a, b in zip(path, path[1:]+path[:1]))
    if area < 0:
        path.reverse()
    normals = []
    for i, p in enumerate(path):
        before = (p-path[i-1]).normalized()
        after = (path[(i+1) % len(path)]-p).normalized()
        t = (before + after) / (1 + before.dot(after))
        normals.append(Vector((-t.y, t.x)))
    # At a tight curve even a small inset can invert a short perimeter edge.
    # Limit the lip before the first neighboring normals would cross.
    for i, p in enumerate(path):
        edge = p - path[i-1]
        shrink = edge.dot(normals[i-1]-normals[i])
        if shrink > 0:
            bevel = min(bevel, .79*edge.length_squared/shrink)
    sections = []
    assert 0 < bevel < depth/2
    for side in sides:
        for j in range(steps+1):
            a = (steps-j if side < 0 else j) * HALF/steps
            inset = bevel * (1-cos(a))
            z = side * (depth/2 - bevel*(1-sin(a)))
            sections.append([(*(p+inset*n), z) for p, n in zip(path, normals)])
    loft(key, sections)


def bezier(points, count=10):
    """Sample contiguous cubic segments, sharing their endpoints."""
    out = []
    for i in range(0, len(points)-1, 3):
        a, b, c, d = map(Vector, points[i:i+4])
        for j in range(count):
            t = j/count
            out.append(tuple(a*(1-t)**3 + 3*b*t*(1-t)**2 + 3*c*t*t*(1-t) + d*t**3))
    return out + [points[-1]]


def cord(key, path, width, segments=12):
    """A bent cable, lip, smile or stem with a transported circular section."""
    sections = []
    path = list(map(Vector, path))
    u = (path[1]-path[0]).orthogonal().normalized()
    for i, p in enumerate(path):
        direction = (path[min(i+1, len(path)-1)] - path[max(0, i-1)]).normalized()
        v = direction.cross(u).normalized()
        u = v.cross(direction).normalized()
        r = (width if isinstance(width, (int, float)) else width[i]) / 2
        sections.append([tuple(p + r*(u*cos(j*TAU/segments) + v*sin(j*TAU/segments)))
                         for j in range(segments)])
    loft(key, sections)


def cut(key, c, x, y, z, size=1, **kw):
    return part(key, c, x, y, z, size, size, size, **kw)


def disc(c, x, y, z, diameter, depth=.08, **kw):
    return rod(c, x, y, z, diameter, depth, rx=HALF, **kw)


def rim(c, x, y, z, diameter, depth=None, kind='ring', **kw):
    return part(kind, c, x, y, z, diameter, depth or diameter*.68, diameter, rx=HALF, **kw)


def bolt(x, y, z, size=.105, c=cream):
    disc(c, x, y, z, size, .044)
    soft(slate, x, y, z+.021, size*.64, size*.15, .017, rz=.63)


def plinth(w, d, h, c=ink, x=0, z=0):
    box(void, x, h*.3, z, w*.94, h*.6, d*.93)
    box(c, x, h*.69, z, w, h*.62, d)


def feet(x, z, height, w=.25, c=walnut, dx=0, dz=0):
    for i in sides:
        for j in sides:
            u, v = dx+x*i, dz+z*j
            rod(ink, u, .045, v, w*1.08, .09)
            rod(c, u, height*.5+.035, v, w, height-.07)
            rod(brass, u, .106, v, w*1.025, .062)


def dpad(x, y, z, size, face=ink):
    disc(face, x, y, z, size*.39, size*.25)
    for q in range(4):
        a = q*HALF
        xx, yy = sin(a), cos(a)
        soft(face, x+xx*.302*size, y+yy*.302*size, z, .333*size, .436*size, size*.235, rz=-a)
        soft(fog, x+xx*.364*size, y+yy*.364*size, z+.117*size, .144*size, .04*size, size*.029, rz=-a)


def buttons(x, y, z, size):
    for i, col in enumerate((honey, coral, pool, violet)):
        a = i*HALF
        xx, yy = x+sin(a)*size*.36, y+cos(a)*size*.36
        disc(night, xx, yy, z, size*.46, size*.11)
        disc(col, xx, yy, z+size*.079, size*.36, size*.143)
        ball(milk, xx-.047*size, yy+.059*size, z+size*.151, size*.071, size*.044, size*.018)


def sprout_face(x, y, z, u=1):
    """A happy two-toothed lantern sprite, glazed in relief."""
    for s in sides:
        ball(ink, x+s*u*.255, y+.041*u, z, .154*u, .233*u, .112*u)
        ball(milk, x+(s*.255-.023)*u, y+.096*u, z+.05*u, .045*u)
        ball(petal, x+s*.389*u, y-.066*u, z-.006*u, .144*u, .072*u, .061*u)
    ball(ink, x, y-.083*u, z, .273*u, .192*u, .091*u)
    ball(candy, x, y-.134*u, z+.032*u, .16*u, .073*u, .037*u)
    for s in sides:
        part('cone', milk, x+s*.069*u, y-.04*u, z+.039*u, .067*u, .086*u, .041*u, rx=PI)


def spark(c, x, y, z, size, **kw):
    return cut('glint', c, x, y, z, size, **kw)


def star(c, x, y, z, size, **kw):
    return cut('lucky', c, x, y, z, size, **kw)


def rounded_outline(points, trim, steps=5):
    out = []
    for j, pt in enumerate(points):
        b = Vector(pt)
        v, w = Vector(points[j-1])-b, Vector(points[(j+1) % len(points)])-b
        a, c = b+v.normalized()*trim, b+w.normalized()*trim
        for i in range(steps+1):
            t = i/steps
            out.append(tuple(a*(1-t)**2 + b*2*t*(1-t) + c*t*t))
    return out


for key, n, inner, tip in [('lucky', 5, .262, .104), ('glint', 4, .199, .087)]:
    vertices = [(sin(i*PI/n)*(.53 if i%2 == 0 else inner),
                 cos(i*PI/n)*(.53 if i%2 == 0 else inner)) for i in range(2*n)]
    mould(key, rounded_outline(vertices, tip), .169, .018 if n == 5 else .009)


# Original five-row block lettering. Each run is a single raised enamel tile.
alphabet = {
    'A':('0110','1001','1111','1001','1001'), 'B':('1110','1001','1110','1001','1110'),
    'C':('0111','1000','1000','1000','0111'), 'D':('1110','1001','1001','1001','1110'),
    'E':('1111','1000','1110','1000','1111'), 'F':('1111','1000','1110','1000','1000'),
    'G':('0111','1000','1011','1001','0111'), 'H':('1001','1001','1111','1001','1001'),
    'I':('111','010','010','010','111'), 'J':('0111','0010','0010','1010','0100'),
    'K':('1001','1010','1100','1010','1001'), 'L':('1000','1000','1000','1000','1111'),
    'M':('10001','11011','10101','10001','10001'), 'N':('10001','11001','10101','10011','10001'),
    'O':('0110','1001','1001','1001','0110'), 'P':('1110','1001','1110','1000','1000'),
    'Q':('0110','1001','1001','1011','0111'), 'R':('1110','1001','1110','1010','1001'),
    'S':('0111','1000','0110','0001','1110'), 'T':('11111','00100','00100','00100','00100'),
    'U':('1001','1001','1001','1001','0110'), 'V':('10001','10001','10001','01010','00100'),
    'W':('10001','10001','10101','11011','10001'), 'X':('10001','01010','00100','01010','10001'),
    'Y':('10001','10001','01010','00100','00100'), 'Z':('1111','0001','0110','1000','1111'),
    '0':('111','101','101','101','111'), '1':('010','110','010','010','111'),
    '2':('111','001','111','100','111'), '3':('111','001','111','001','111'),
    '4':('101','101','111','001','001'), '5':('111','100','111','001','111'),
    '6':('111','100','111','101','111'), '7':('111','001','010','010','010'),
    '8':('111','101','111','101','111'), '9':('111','101','111','001','111')
}


def pixels(pattern, colors, x, y, z, w, h, depth=.037, **kw):
    sx, sy = w/len(pattern[0]), h/len(pattern)
    for j, row in enumerate(pattern):
        i = 0
        while i < len(row):
            v = row[i]
            start = i
            while i < len(row) and row[i] == v:
                i += 1
            if v in colors:
                box(colors[v], x-w/2+(start+i)*sx/2, y+h/2-(j+.5)*sy, z,
                    sx*(i-start-.037), sy*.966, depth, **kw)


def title(word, c, x, y, z, w, h, depth=.044):
    pattern = ['0'.join(alphabet[ch][j] for ch in word) for j in range(5)]
    pixels(pattern, {'1':c}, x, y, z, w, h, depth)


# A recurring lantern sprite on the game screens and cartridge cover.
sprite = ('001000100', '001101100', '011111110', '110111011', '110111011',
          '111222111', '101111101', '001000100')


def mascot(x, y, z, w, c=honey, trim=coral, depth=.037):
    pixels(sprite, {'1':c, '2':trim}, x, y, z, w, w*8/9, depth)


def grille(x, y, z, width, n, pitch, c=void):
    for j in range(n):
        soft(c, x, y+(j-(n-1)/2)*pitch, z, width, pitch*.52, .038)


def halo(x, y, z, diameter, accent, speaker=False):
    disc(ink, x, y, z, diameter, .149)
    rim(accent, x, y, z+.075, diameter*.93, diameter*.46)
    disc(slate, x, y, z+.079, diameter*.71, .086)
    if speaker:
        rim(void, x, y, z+.114, diameter*.711, diameter*.44, 'wheel')
        ball(night, x, y, z+.129, diameter*.42, diameter*.42, diameter*.19)
    else:
        for i in range(6):
            a = i*TAU/6
            soft(fog, x+sin(a)*diameter*.189, y+cos(a)*diameter*.189, z+.128,
                 diameter*.12, diameter*.29, .046, rz=.42-a)
        disc(ink, x, y, z+.149, diameter*.26, .077)


def rotation(x, y, z):
    return Matrix.Rotation(x, 3, 'X') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(z, 3, 'Z')


@contextmanager
def frame(x, y, z, scale=1, rx=0, ry=0, rz=0):
    """Attach an assembly in local coordinates and bake it into Kit parts."""
    current = k.current
    records = k.models[current]['parts']
    start = len(records)
    yield
    assert k.current == current
    r = rotation(rx, ry, rz)
    group = list(k.groups[current].objects)
    assert len(group) == len(records)
    for i in range(start, len(records)):
        p = records[i]
        pos = Vector((x, y, z)) + r @ (Vector(p[2:5])*scale)
        angles = (r @ rotation(*p[8:11])).to_euler('ZYX')
        size = [a*scale for a in p[5:8]]
        p[2:11] = [round(a, 5) for a in (*pos, *size, *angles)]
        ob = group[i]
        ob.location = pos.x, -pos.z, pos.y
        ob.scale = size[0], size[2], size[1]
        ob.rotation_quaternion = (
            Matrix.Rotation(angles.x, 3, 'X') @ Matrix.Rotation(angles.y, 3, 'Z')
            @ Matrix.Rotation(-angles.z, 3, 'Y')).to_quaternion()


def planet(x, y, z, u, c=mango):
    ball(c, x, y, z, u, u, .264*u)
    with frame(x, y, z+.064*u, u, rz=.38):
        part('hoop', butter, 0, 0, 0, 1.556, 1.018, .494, rx=1.04)
        ball(cream, -.154, .245, .052, .206, .095, .064)
        ball(cream, .026, .242, .05, .082, .062, .062)


# 01. The 'Nova' cabinet. S-shaped side cheeks support a deep visor and
# cantilevered control shelf. A physical enamel orbit wraps each side panel.
cheek = [(-1.156, .167), (.84, .167), (.84, .71), (.976, 1.01),
         (1.253, 1.141), (1.253, 1.413), (.783, 1.544), (.47, 3.313),
         (.979, 3.63), (1.026, 4.18), (.902, 4.36), (-1.156, 4.36)]
mould('nova-cheek', rounded_outline([(-z, y) for z, y in cheek], .101), .182, .021)
k.start('novacab', ['Nova arcade', 3.13, 2.82, 4.38, 'petrol'])
plinth(2.59, 1.989, .223, night, z=-.165)
box(marine, 0, .774, -.18, 2.46, 1.152, 1.825, **paint)
box(night, 0, 2.318, -.694, 2.41, 3.933, 1.031)
box(pool, 0, .271, -.136, 2.576, .087, 1.922)
for s in sides:
    cut('nova-cheek', teal, s*1.231, 0, 0, ry=HALF, **paint)
    with frame(s*1.32, 2.39, -.323, ry=s*HALF):
        disc(pine, 0, 0, 0, 1.391, .063)
        rim(mint, 0, 0, .041, 1.314, .497, 'hoop')
        planet(0, .008, .072, .836, coral)
        for a, b, w in [(-.432, .418, .25), (.403, -.343, .19), (.222, .733, .289),
                        (-.336, -.832, .184), (-.115, 1.227, .122)]:
            spark(butter, a, b, .012 if abs(b) > .68 else .034, w)
        for j, c in enumerate((pool, butter, coral)):
            soft(c, 0, -1.513+j*.117, .019, 1.477, .081, .047, rz=.262)
        for v in (-1.948, 1.709):
            for u in sides:
                bolt(u*.636, v, .012)
# Coin return, lock, speaker vents and standing rail.
soft(ink, 0, .766, .744, .787, .752, .137)
box(slate, 0, .783, .826, .668, .618, .049)
for s in sides:
    x = s*.157
    soft(ruby, x, .882, .868, .239, .301, .091)
    soft(honey, x, .898, .921, .165, .203, .046)
    soft(ink, x, .906, .946, .043, .149, .022)
    soft(void, x, .611, .866, .213, .122, .048)
    grille(.804*s, .749, .735, .473, 5, .092)
    rod(ink, s*.918, .42, .841, .123, .249, rx=HALF)
rod(brass, 0, .421, .945, .108, 1.973, rz=HALF)
# Glass, bezel and pixel game art on the same raked plane.
with frame(0, 2.478, .489, rx=-.168):
    soft(night, 0, 0, -.439, 2.418, 2.181, 1.273)
    box(ink, 0, 0, .154, 2.367, 1.999, .222)
    soft(pool, 0, .017, .264, 2.141, 1.738, .077)
    soft(void, 0, .019, .296, 2.056, 1.661, .072)
    soft(denim, 0, .033, .329, 1.888, 1.484, .056)
    soft(night, 0, .033, .347, 1.847, 1.456, .043)
    mascot(-.163, .024, .378, .809)
    for xx, yy, r in [(-.645,.301,.153),(.601,-.188,.262),(.254,.379,.126),(-.726,-.123,.089)]:
        spark(foam, xx, yy, .373, r)
    planet(.568, .24, .381, .368, candy)
    for i in range(3):
        ball(coral, -.668+.159*i, .598, .373, .112, .086, .041)
    title('120', butter, .515, .584, .377, .49, .153, .026)
    for j in range(7):
        box((aqua, pool)[j%2], (j-3)*.219, -.504, .376, .196, .076, .042)
    box(lilac, 0, -.579, .376, 1.219, .044, .034)
    for s in sides:
        bolt(1.101*s, .895, .273, .091)
        bolt(1.101*s, -.867, .273, .091)
# Control deck. Ribbed joystick boot, ball top, three convex fire buttons.
box(pine, 0, 1.264, .568, 2.491, .368, 1.549)
soft(cream, 0, 1.456, .792, 2.546, .168, 1.231)
soft(honey, 0, 1.318, 1.334, 2.488, .101, .084)
soft(teal, 0, 1.537, 1.058, 2.135, .034, .526)
for y, d, h, c in [(1.571,.41,.086,ink), (1.627,.313,.058,slate), (1.712,.121,.247,cream)]:
    rod(c, -.557, y, 1.065, d, h)
ball(coral, -.557, 1.913, 1.065, .402)
ball(milk, -.632, 2.006, 1.217, .094, .068, .051)
for i, c in enumerate((honey, coral, candy)):
    x, z = .115+i*.327, 1.146-.104*sin(i*1.36)
    rod(ink, x, 1.569, z, .309, .066)
    rod(c, x, 1.632, z, .247, .101)
    ball(c, x, 1.674, z, .239, .042, .24)
# Marquee, under-light, and rear service hatch.
box(marine, 0, 3.904, -.157, 2.392, .883, 1.938, **paint)
soft(ink, 0, 3.948, .817, 2.453, .83, .464)
soft(mango, 0, 3.94, 1.022, 2.403, .718, .111)
soft(wine, 0, 3.94, 1.072, 2.267, .582, .067)
title('NOVA', butter, 0, 3.947, 1.114, 1.644, .372)
for s in sides:
    spark(milk, s*.971, 3.963, 1.119, .241)
soft(honey, 0, 3.552, .857, 1.996, .104, .214)
box(pool, 0, 4.317, -.096, 2.632, .125, 2.103)
box(pine, 0, 2.136, -1.202, 2.287, 3.779, .081)
box(marine, 0, 1.716, -1.245, 1.882, 2.436, .066, **paint)
grille(0, 3.456, -1.249, 1.538, 6, .102)
grille(0, 1.038, -1.283, 1.341, 5, .087)
soft(ink, 0, 2.537, -1.286, .613, .144, .071)
for s in sides:
    for j in (.617, 2.81):
        disc(brass, s*.818, j, -1.291, .103, .057)


# 02. Lantern House check-in desk. Resin cartridge handles, soft-touch pad,
# two little fangs on a mint display, a brass call bell and check-in terminal.
k.start('welcome', ['Pocket reception', 8, 3, 2.76, 'clay'])
plinth(7.46, 2.397, .159, pine, z=-.044)
box(night, 0, .811, -.092, 7.487, 1.401, 2.421)
for j, c in enumerate((coral, mango)):
    s = sides[j]
    soft(c, s*2.871, .847, -.071, 2.031, 1.523, 2.632, **paint)
    soft(c, s*2.898, .889, 1.037, 1.867, 1.397, .464, **paint)
    box(ink, s*1.984, .851, 1.129, .135, 1.433, .22)
    soft(cream, s*2.883, .857, 1.25, 1.405, 1.185, .12)
    soft(ink, s*3.868, .783, -.187, .111, .703, 1.331)
    for n in range(5):
        soft(slate, s*3.926, .773, -.694+n*.259, .064, .522, .106, rx=.233)
    for a in sides:
        bolt(2.883*s+a*.684, .338, 1.264, .094)
    soft(ink, s*2.88, .809, -1.355, 1.26, .862, .157)
    for row in range(3):
        soft(night, s*2.88, .552+row*.256, -1.433, 1.112, .219, .058)
        soft(brass, s*2.88, .577+row*.256, -1.447, .424, .059, .082)
dpad(-2.883, .851, 1.35, .941)
buttons(2.883, .855, 1.33, .896)
soft(ink, 0, .844, .862, 3.943, 1.482, .772)
soft(teal, 0, .873, 1.233, 3.515, 1.222, .134)
soft(mint, 0, .874, 1.296, 3.329, 1.11, .077)
sprout_face(0, .9, 1.337, 1.862)
for s in sides:
    soft(milk, s*1.256, 1.096, 1.335, .196, .051, .034, rz=.727)
    soft(milk, s*1.351, 1.02, 1.335, .103, .045, .032, rz=.727)
    soft(slate, s*.214, .226, 1.241, .298, .062, .046)
# Continuous counter slab with a contrasting bullnose.
box(pine, 0, 1.55, -.004, 7.923, .135, 2.849)
box(maple, 0, 1.628, 0, 8, .128, 3)
box(cream, 0, 1.689, 0, 7.963, .086, 2.959)
soft(pine, 0, 1.73, .211, 3.883, .052, 1.826)
soft(jade, 0, 1.75, .209, 3.721, .024, 1.686)
for s in sides:
    box(slate, s*.878, .834, -1.305, 1.679, 1.154, .123)
    soft(brass, s*.37, 1.137, -1.375, .323, .08, .096)
    for row in range(4):
        soft(night, s*.899, .456+row*.074, -1.37, 1.112, .044, .039)
for y, r, h, col in [(1.775,.958,.097,ink), (1.853,.844,.106,brass), (2.097,.163,.243,bronze),
                     (2.256,.288,.096,honey)]:
    rod(col, 2.828, y, .279, r, h)
ball(honey, 2.828, 1.929, .279, .762, .528, .762)
ring(brass, 2.828, 1.883, .279, .814, .464)
# Staff monitor faces into the work space. Keyboard and stacked pass cards.
with frame(-2.567, 1.723, -.168, .88, ry=.293):
    soft(ink, 0, .061, 0, .948, .121, .682)
    soft(night, 0, .406, .013, .288, .654, .213, rx=.167)
    soft(ink, 0, .711, .03, 1.438, .924, .192, rx=.151)
    soft(denim, 0, .724, -.057, 1.286, .775, .086, rx=.151)
    star(honey, 0, .726, .134, .475, rx=.151)
    for i in range(3):
        soft((pool, petal, cream)[i], .089*i-.22, .516+i*.171, -.146+i*.026,
             .631+.167*i, .073, .04, rx=.151)
    soft(ink, 0, .04, -.766, 1.201, .109, .442)
    for i in range(7):
        for j in range(2):
            soft(fog, (i-3)*.151, .104, -.855+j*.153, .116, .042, .114)
for i, c in enumerate((honey, cream, coral, milk)):
    soft(c, -.938, 1.783+i*.046, .373, .867, .054, .582, ry=.056*i-.153)
soft(pool, -1.146, 1.955, .413, .278, .024, .296)
soft(marine, -.781, 1.955, .401, .32, .024, .053)


# 03. Two alternating teams. Each rod goes through two bushings, carries its
# own team and terminates in a grip at one end and a short stopper at the other.
k.start('foosball', ['Lantern league', 5.14, 4.25, 1.83, 'pine'])
feet(2.081, 1.031, .924, .288, marine)
for s in sides:
    rod(brass, 2.081*s, .352, 0, .107, 2.093, rx=HALF)
    box(pine, 0, .605, s*1.013, 4.417, .319, .187, **paint)
    box(maple, 0, .542, s*1.115, 4.295, .057, .063)
box(walnut, 0, .814, 0, 4.963, .292, 2.517)
box(fern, 0, .964, 0, 4.561, .059, 2.393)
for j in range(5):
    box(0x76bc63, (j-2)*.89, .99, 0, .446, .027, 2.328)
box(milk, 0, 1.003, 0, .044, .022, 2.248)
part('hoop', milk, 0, 1.009, 0, .791, .284, .791)
rod(cream, 0, 1.019, 0, .142, .024)
for s in sides:
    box(milk, 0, 1.005, 1.059*s, 4.36, .02, .047)
    box(milk, s*1.654, 1.007, 0, .043, .024, 1.326)
    for t in sides:
        box(milk, s*1.943, 1.008, t*.647, .603, .022, .043)
    box(pine, 0, 1.082, 1.211*s, 4.939, .691, .221, **paint)
    box(maple, 0, 1.435, 1.211*s, 4.969, .116, .252)
    box(brass, 0, .793, 1.329*s, 4.791, .061, .036)
    with frame(0, 1.009, 1.332*s, ry=PI if s < 0 else 0):
        for j in sides:
            for n in range(3):
                soft(pool, j*(1.337+n*.301), 0, 0, .11, .217, .049, rz=-.559)
        soft(ink, 0, 0, 0, .51, .285, .08)
        soft(void, 0, .011, .043, .366, .158, .023)
        soft(brass, 0, -.091, .061, .438, .054, .124)
    # Raised score beads on a brass rail above each goal.
    box(pine, s*2.368, 1.099, 0, .342, .656, 2.359, **paint)
    box(maple, s*2.37, 1.451, 0, .352, .123, 2.484)
    soft(void, s*2.189, 1.165, 0, .064, .326, 1.026)
    soft(ink, s*2.533, 1.102, 0, .067, .29, .998)
    for t in sides:
        rod(brass, s*2.378, 1.61, t*.809, .091, .232)
        ball(honey, s*2.378, 1.718, t*.809, .116)
        rod(cream, s*2.154, 1.158, t*.504, .054, .312)
    rod(cream, s*2.154, 1.303, 0, .057, 1.053, rx=HALF)
    rod(ink, s*2.378, 1.718, 0, .063, 1.591, rx=HALF)
    for j in range(5):
        zz = -.664+j*.216+(.449 if j >= (2 if s > 0 else 3) else 0)
        rod(coral if s < 0 else aqua, s*2.378, 1.718, zz, .218, .167, rx=HALF)
    for t in sides:
        soft(brass, s*2.325, 1.115, 1.319*t, .213, .603, .074)
        disc(cream, s*2.325, 1.302, 1.363*t, .076, .036)
for i, (x, team, lineup) in enumerate([(-1.911, 1, [0]), (-1.273, 1, [-.456,.456]),
                                      (-.618, -1, [-.731,0,.731]), (.618, 1, [-.731,0,.731]),
                                      (1.273, -1, [-.456,.456]), (1.911, -1, [0])]):
    col, accent = (coral, mango) if team == 1 else (sky, pool)
    y = 1.321
    rod(ice, x, y, team*.256, .066, 3.399, rx=HALF)
    for s in sides:
        rod(ink, x, y, s*1.335, .209, .153, rx=HALF)
        rod(brass, x, y, s*1.418, .142, .058, rx=HALF)
    rod(night, x, y, -team*1.521, .147, .201, rx=HALF)
    rod(col, x, y, team*1.824, .222, .593, rx=HALF)
    for j in range(3):
        rod(ink if j == 0 else accent, x, y, team*(1.592+j*.213), .236, .05, rx=HALF)
    for z in lineup:
        with frame(x, y, z, rz=.209*team*cos(i*2.13)):
            soft(col, 0, 0, 0, .206, .315, .262)
            soft(cream, 0, -.094, 0, .218, .049, .272)
            soft(night, .024*team, -.208, 0, .142, .148, .183)
            soft(col, .053*team, -.262, 0, .207, .076, .216)
            ball(cream, 0, .197, 0, .196, .203, .208)
            ball(accent, 0, .263, 0, .211, .116, .221)
            ball(ink, .08*team, .197, .046, .043)
ball(milk, .114, 1.11, -.326, .219)
for a in range(3):
    ball(ink, .114+.079*sin(a*TAU/3), 1.175, -.326+.079*cos(a*TAU/3), .052)


# 04. A plugged-in wall sign with its own narrow mounting rail and shoe.
# This curved controller profile is reused on the play-test bench and TV.
half_pad = bezier([(0, .919), (.874, .919), (1.116, 1.113), (1.641, 1.029),
                   (2.311, .937), (2.481, .318), (2.648, -.763),
                   (2.827, -1.872), (2.13, -1.995), (1.541, -1.264),
                   (1.113, -.715), (.885, -.752), (0, -.752)])
mould('pebble-pad', half_pad+[(-x, y) for x, y in half_pad[-2:0:-1]], .506, .121, 6)


def analog(x, y, z, diam):
    disc(ink, x, y, z, diam, .133)
    disc(slate, x, y, z+.098, diam*.584, .142)
    disc(ink, x, y, z+.173, diam*.81, .127)
    rim(fog, x, y, z+.237, diam*.712, diam*.532, 'hoop')


def gamepad(c, large=False):
    cut('pebble-pad', night, 0, 0, -.124, 1.047)
    cut('pebble-pad', c, 0, 0, .049, finish=large)
    for s in sides:
        soft(ink, s*1.504, .978, -.041, 1.022, .329, .49, rz=-s*.09)
        soft(coral if s == 1 else pool, s*1.521, 1.092, -.041, .814, .172, .35, rz=-s*.09)
        soft(cream, s*1.559, .144, .298, 1.417, 1.399, .138)
        if large:
            analog(s*.875, -.444, .335, .651)
            for j in range(3):
                soft(night, s*2.129, -.764-j*.17, .298, .422, .073, .058, rz=s*.309)
        else:
            disc(night, s*.873, -.403, .349, .62, .174)
            disc(slate, s*.873, -.403, .466, .47, .107)
        soft(ink, s*.302, -.125, .341, .335, .109, .098, rz=.21)
    dpad(-1.561, .141, .439, 1.076)
    buttons(1.561, .141, .407, 1.011)
    if large:
        soft(ink, 0, .503, .334, 1.698, .682, .136)
        title('PLAY', butter, 0, .506, .416, 1.366, .346, .054)
        disc(pine, 0, -.451, .327, .323, .119)
        star(mint, 0, -.451, .394, .254)
    else:
        star(honey, 0, .413, .332, .718)


k.start('padsign', ['Play marquee', 5.87, 1.34, 6.01, 'lilac'])
plinth(4.656, 1.331, .225, plum)
box(candy, 0, .218, 0, 4.589, .067, 1.268)
for s in sides:
    rod(ink, 1.561*s, 1.673, -.311, .122, 2.91)
    rod(brass, 1.561*s, .477, -.311, .19, .526)
    rod(mango, 1.561*s, .728, -.311, .193, .083)
    rod(ink, 1.561*s, 2.784, -.354, .353, .204, rx=HALF)
box(ink, 0, 2.971, -.375, 3.401, .332, .155)
soft(slate, 0, 3.372, -.388, 1.375, .952, .138)
grille(0, 3.512, -.46, .935, 4, .089)
with frame(0, 3.231, -.018):
    cut('pebble-pad', honey, 0, 0, -.103, 1.096)
    gamepad(violet, True)
# Cable snakes out of the shell and ends in a five-point lamp.
cord('pad-lead', bezier([(0, 4.219, -.038), (0, 5.02, -.038), (.923, 4.771, -.038),
                        (.951, 5.448, -.038)]), .121, 16)
cut('pad-lead', ink, 0, 0, 0)
rod(slate, 0, 4.274, -.038, .253, .295)
for j in range(3):
    rod(honey, 0, 4.212+j*.088, -.038, .26, .046)
star(mango, .951, 5.494, -.039, 1.083, rz=-.175)
star(butter, .951, 5.494, .029, .899, rz=-.175)


# 05. Duet stage. Two wired mics stand in front of a console, with room on
# either side of the stage apron for the singers. The frame is a scalloped
# brass arch with a raised central crest, like a small seaside bandstand.
def note(c, x, y, z, u):
    with frame(x, y, z, u, rz=-.113):
        for s in sides:
            ball(c, s*.289-.105, -.302+.057*s, 0, .375, .25, .142, rz=.371)
            soft(c, s*.289+.024, .029+.057*s, -.02, .099, .729, .113)
        soft(c, .022, .363, -.014, .674, .19, .113, rz=.205)


def mic(x, y, z, flip, accent):
    with frame(x, y, z, ry=flip*.241):
        rod(ink, 0, .054, 0, .561, .109)
        rod(brass, 0, .117, 0, .378, .072)
        rod(slate, 0, .679, 0, .088, 1.168)
        rod(brass, 0, 1.253, 0, .118, .141)
        rod(ink, 0, 1.379, 0, .071, .231)
        disc(ink, 0, 1.454, 0, .215, .21)
        disc(accent, 0, 1.454, .106, .1, .051)
        with frame(0, 1.471, 0, rz=-flip*.957):
            rod(night, 0, 0, 0, .155, .644)
            rod(accent, 0, .197, 0, .168, .097)
            rod(ink, 0, -.251, 0, .185, .107)
            ball(fog, 0, .43, 0, .331, .394, .331)
            for j in (-1, 0, 1):
                ring(ice if j == 0 else slate, 0, .43+j*.069, 0, .352-abs(j)*.026, .26)
        cut('mic-in' if flip == 1 else 'mic-out', ink, 0, 0, 0)


mic_path = bezier([(-.242, 1.292, 0), (-.57, .92, -.024), (-.035, .789, -.016),
                         (0, .611, 0), (.027, .331, .015), (.049, .201, .171),
                         (.327, .027, .139), (.689, .027, .071), (.596, .027, -.412),
                         (.631, .027, -.939)])
for key, s in [('mic-in', 1), ('mic-out', -1)]:
    cord(key, [(s*x, y, z) for x, y, z in mic_path], .059, 12)
arch = bezier([(0, 2.252), (.956, 2.252), (.91, 1.784), (1.334, 1.77),
               (1.629, 1.749), (1.644, 1.571), (1.644, 1.276)])
arch += [(1.644, -1.796), (0, -1.796)]
mould('bandstand', arch+[(-x, y) for x, y in arch[-2:0:-1]], .534, .068)
k.start('karaoke', ['Starlight karaoke', 6.71, 3.39, 4.88, 'rose'])
plinth(6.671, 3.306, .221, wine)
box(brass, 0, .216, 0, 6.71, .105, 3.342)
box(plum, 0, .308, 0, 6.652, .111, 3.279)
for j in range(15):
    disc(butter if j%2 == 0 else petal, (j-7)*.421, .209, 1.666, .104, .046)
box(night, 0, 1.987, -.915, 3.311, 3.394, 1.142)
cut('bandstand', mango, 0, 2.129, -.479)
cut('bandstand', candy, 0, 2.121, -.39, .942, **paint)
soft(wine, 0, 2.349, -.143, 2.821, 2.411, .317)
soft(ink, 0, 2.497, .018, 2.641, 1.998, .149)
soft(grape, 0, 2.515, .079, 2.511, 1.87, .087)
soft(night, 0, 2.515, .119, 2.394, 1.758, .064)
for i in range(13):
    height = .171+.386*sin(i*2.11)**2
    soft((pool, aqua, mint, butter, petal, candy, violet)[abs(i-6)], (i-6)*.158,
         1.848+height*.5, .155, .107, height, .052)
note(butter, -.069, 2.797, .181, 1.023)
for x, y, u, c in [(-.822, 2.712, .354, pool), (.739, 3.045, .281, candy),
                   (.737, 2.624, .196, lilac), (-.553, 3.128, .169, milk)]:
    spark(c, x, y, .155, u)
soft(night, 0, 3.83, -.134, 2.123, .588, .262)
title('SING', butter, 0, 3.843, .005, 1.582, .342, .066)
star(mango, 0, 4.402, -.368, .991)
star(butter, 0, 4.402, -.285, .807)
for s in sides:
    star(milk, s*.823, 4.031, -.174, .321, rz=-s*.253)
    for j in range(6):
        ball(cream if j%2 else butter, 1.508*s, 1.374+.397*j, -.158, .136)
    for j in range(2):
        halo(s*2.381, 1.188+j*1.123, -.032, 1.147 if j == 0 else .84,
             (candy, pool)[j], True)
    soft(grape, s*2.381, 1.626, -.752, 1.484, 2.622, 1.429, **paint)
    soft(ink, s*2.381, 1.646, -.145, 1.317, 2.399, .286)
    for j in (1, 2):
        for t in sides:
            disc(cream, s*2.381+.472*t, .603+(j-1)*2.074, -.013, .078, .066)
    # Articulated stage spots in U-shaped brackets.
    rod(ink, s*2.381, 2.997, -.738, .742, .166)
    for t in sides:
        soft(brass, s*2.381+t*.423, 3.277, -.738, .123, .648, .178)
        rod(honey, s*2.381+t*.466, 3.49, -.738, .199, .14, rz=HALF)
    with frame(s*2.381, 3.49, -.738, rx=-.439, ry=-s*.267):
        disc(night, 0, 0, 0, .805, .696)
        rim(brass, 0, 0, .317, .86)
        disc(petal if s < 0 else aqua, 0, 0, .388, .663, .133)
        disc(milk, 0, 0, .454, .484, .061)
        disc(slate, 0, 0, -.344, .59, .124)
    with frame(2.381*s, 1.612, -1.459, ry=PI):
        grille(0, .588, -.003, .857, 5, .116)
        soft(ink, 0, -.465, -.014, .807, .662, .141)
        for t in sides:
            disc(brass, t*.181, -.481, .076, .235, .117)
            disc(void, t*.181, -.481, .134, .133, .047)
    mic(1.546*s, .36, 1.104, -s, coral if s < 0 else teal)
box(plum, 0, .877, -.286, 2.738, 1.118, 1.036)
with frame(0, 1.349, .293, rx=-.613):
    soft(wine, 0, 0, 0, 2.783, .719, .363)
    box(night, 0, 0, .172, 2.577, .536, .076)
    for s in sides:
        disc(brass, s*1.053, 0, .241, .388, .143)
        disc(honey, s*1.053, 0, .317, .316, .094)
        soft(ink, s*1.057, .097, .37, .036, .093, .021)
    for j in range(7):
        soft(void, (j-3)*.223, 0, .213, .067, .412, .048)
        soft((pool, milk, candy)[j%3], (j-3)*.223, .109*sin(j*1.951), .249, .164, .097, .077)
for j in range(5):
    soft(brass, 0, .492+j*.094, .239, 1.899, .057, .073)
box(slate, 0, 1.987, -1.483, 2.719, 2.988, .117)
grille(0, 2.797, -1.547, 2.186, 6, .137)
soft(night, 0, 1.342, -1.543, 1.712, .91, .103)
for s in sides:
    for t in sides:
        disc(fog, s*1.179, 1.983+t*1.32, -1.557, .13, .045)
    disc(brass, s*.467, 1.351, -1.604, .427, .113)
    disc(void, s*.467, 1.351, -1.662, .254, .062)


# 06. Folded citrus leaves have a real underside and a midrib. Each whorl
# grows from a branch tip. A potter's foot, scalloped glaze and rolled rim
# are part of the clay vessel, so the tree reads even from across the room.
def blade(key, lobes=0):
    rows = []
    steps = 26 if lobes else 17
    for j in range(steps+1):
        t = j/steps
        r = .018+.484*sin(PI*t)**.73*(1.103-.211*t)
        row = []
        for n in range(16):
            a = n*TAU/16
            x = cos(a)*r
            if lobes:
                x *= .9+.134*cos(t*TAU*lobes+.246*cos(a))
            ridge = abs(x)*.183
            arc = -.181*sin(PI*t)+.109*t*t
            row.append((x, t, arc+ridge+sin(a)*(.014+r*.061)))
        rows.append(row)
    loft(key, rows)


blade('citrus-leaf')
blade('ruffle', 5)
cord('midrib', [(0, t/20, -.181*sin(PI*t/20)+.109*(t/20)**2-.036) for t in range(20)],
     [.034-i*.00126 for i in range(20)], 8)
k.lathe('kiln-pot', [(.317,-.5), (.342,-.493), (.354,-.471), (.358,-.429),
                     (.379,-.403), (.41,-.34), (.431,-.198), (.451,.159),
                     (.454,.276), (.47,.304), (.489,.312), (.5,.349),
                     (.5,.421), (.494,.461), (.48,.487), (.451,.5),
                     (.433,.487), (.423,.453), (.421,.393), (.412,.349)])
k.lathe('saucer', [(.403,-.5), (.46,-.484), (.483,-.36), (.5,.203), (.489,.421),
                   (.454,.5), (.42,.409), (.396,.018)])
k.lathe('flare', [(.28,-.5), (.287,-.466), (.324,-.407), (.352,-.306),
                  (.481,.284), (.496,.368), (.492,.452), (.465,.5), (.423,.471),
                  (.422,.415), (.421,.344)])


def leaf(x, y, z, yaw, droop, h, width, c, rib=False, kind='citrus-leaf'):
    with frame(x, y, z, ry=yaw):
        part(kind, c, 0, 0, 0, width, h, h, rx=droop)
        if rib:
            part('midrib', lime, 0, 0, 0, width, h, h, rx=droop)


def pottery(x, z, diam, height, c, style='kiln-pot', y=0, finish=True):
    with frame(x, y, z):
        # Quantize the half-height first so the serialized base hits y=0.
        half = round(.057*height, 5)
        part('saucer', pine, 0, half, 0, .922*diam, 2*half)
        ring(brass, 0, .094*height, 0, .915*diam, .447*height)
        part(style, c, 0, .529*height, 0, diam, .942*height, finish=finish)
        ring(cream, 0, .919*height, 0, 1.009*diam, .851*height)
        rod(cocoa, 0, .87*height, 0, diam*.843, height*.079)
        for j in range(13):
            a = j*TAU/13
            r = (.205+.121*sin(5*j)**2)*diam
            ball((walnut, oak, cocoa, maple)[j%4], sin(a)*r, .908*height, cos(a)*r,
                 .107*diam, (.058+.037*sin(j)**2)*height, .124*diam, ry=a)


def citrus(x, y, z, radius, yaw):
    with frame(x, y, z, radius, ry=yaw):
        line(walnut, (0, .349, 0), (.041, .767, -.027), .094)
        ball(mango, 0, 0, 0, 1, .939, .986)
        ball(honey, -.158, .181, .426, .196, .141, .086, rz=.37)
        ball(brass, 0, .446, 0, .227, .127, .228)
        leaf(0, .458, 0, -1.097, 1.417, .63, .324, fern)


k.start('citrustree', ['Clementine tree', 4.92, 4.57, 5.68, 'petrol'])
pottery(0, 0, 2.432, 1.393, teal)
ring(honey, 0, .469, 0, 2.169, .66)
ring(cream, 0, .537, 0, 2.181, .413)
for j in range(15):
    a = j*TAU/15
    with frame(1.075*sin(a), .824, 1.075*cos(a), ry=a):
        ball(pool, 0, 0, 0, .366, .455, .097)
        ball(cream, 0, .083, .04, .134, .131, .061)
        ball(honey, 0, -.095, .039, .093, .091, .064)
# A continuous, tapered trunk and six spreading branches.
spine = bezier([(0, 1.075, 0), (.227, 1.656, -.051), (-.366, 2.092, -.026),
                (-.188, 2.749, .028), (.023, 3.347, .104), (.389, 3.879, -.112),
                (.028, 4.708, -.057)], 14)
cord('clementine', spine, [.496-.0116*i for i in range(len(spine))], 28)
cut('clementine', walnut, 0, 0, 0)
for j in range(5):
    a = j*TAU/5
    with frame(0, 1.343, 0, ry=a):
        ball(walnut, 0, -.022, .315, .236, .218, .793, rx=.257)
        for i in sides:
            leaf(i*.061, -.103, .526, i*.679, 1.08, .448, .252, (jade, fern)[i > 0])
branches = [((-1.304, 3.416, .394), (-1.129, 2.757, .103), 11),
            ((.991, 3.338, .876), (.664, 2.681, .444), 12),
            ((-.259, 3.438, -1.062), (-.346, 2.669, -.684), 13),
            ((1.389, 4.161, -.559), (1.159, 3.558, -.486), 17),
            ((-.94, 4.493, -.496), (-.719, 3.848, -.343), 19),
            ((-.193, 4.188, 1.039), (.224, 3.716, .876), 18),
            ((.028, 4.708, -.057), None, None)]
for j, (tip, elbow, index) in enumerate(branches):
    tip = Vector(tip)
    if elbow:
        a = Vector(spine[index])
        b = Vector(elbow)
        samples = bezier([tuple(a), tuple(a*.71+b*.29), tuple(b), tuple(tip)])
        cord('twig'+str(j), samples, [.238-.014*i for i in range(len(samples))], 16)
        cut('twig'+str(j), walnut, 0, 0, 0)
    # A staggered lower skirt and an upright tuft form a layered crown.
    for i in range(13):
        yaw = i*2.398+j*1.7
        lower = i < 8
        reach = (1.135 if lower else .973)+.18*sin(j*3.51+i*1.478)
        tilt = (1.469 if lower else .698)+.312*sin(i*1.931+j)
        palette = (forest, jade, fern, 0x4f9e50) if lower else (fern, bud, 0x78be51, jade)
        c = palette[(i+3*j) % 4]
        leaf(*tip, yaw, tilt, reach, reach*(.46+.15*cos(i*2.731)**2), c, i in (2, 4, 8, 10))
    for i in range(2 if j != 6 else 1):
        yaw = (j*.93 + i*2.87 + .727)
        end = tip+Vector((.765*sin(yaw), .048+.106*i, .765*cos(yaw)))
        line(walnut, tip, end, .083)
        leaf(*end, yaw+.792, 1.142, .479, .244, jade)
        citrus(*(end-Vector((0,.298,0))), .478+.083*sin(j*3+i), yaw)


# 07. Comet pinball. The painted deck, rubbers, lamps, flippers, plunger and
# return trough share one pitch. The backbox and the four levelling feet do not.
k.start('pinball', ['Comet pinball', 2.8, 4.85, 4.01, 'lilac'])
for s in sides:
    for t in sides:
        h = .962-.196*t
        x, z = s*1.066, 1.451*t
        rod(ink, x, .054, z, .307, .108)
        rod(brass, x, .143, z, .206, .097)
        box(night, x, h/2+.14, z, .18, h, .179)
        box(violet, x, h*.5+.21, z, .192, h*.583, .188, **paint)
        soft(brass, x, h+.113, z, .266, .234, .255)
    rod(slate, s*1.067, .481, 0, .076, 2.881, rx=HALF)
with frame(0, 1.209, .041, rx=.153):
    box(grape, 0, 0, 0, 2.523, .657, 3.891, **paint)
    box(plum, 0, -.171, 0, 2.551, .116, 3.916)
    box(honey, 0, .266, 0, 2.587, .164, 3.947)
    box(night, 0, .352, -.076, 2.352, .081, 3.574)
    for s in sides:
        box(grape, 1.203*s, .411, -.037, .152, .284, 3.722, **paint)
        box(cream, 1.213*s, .566, -.025, .143, .062, 3.786)
        for j in range(8):
            rod((pool, butter, candy)[j%3], s*1.209, .597, -1.42+j*.391, .077, .046)
        rod(ink, s*1.269, .102, 1.454, .236, .101, rz=HALF)
        rod(coral, s*1.341, .102, 1.454, .184, .099, rz=HALF)
        with frame(s*1.258, .04, -.336, ry=s*HALF):
            for j in range(3):
                soft((coral, butter, pool)[j], -.284*s, -.122+j*.102, .024, 1.321, .069, .066, rz=.093*s)
            star(honey, .598*s, .011, .028, .414, rz=-.246*s)
    # Comet bumper field, kickbacks and captive metal ball.
    for x, z, c in [(-.626,-.786,pool),(.415,-.816,candy),(-.064,-.209,honey)]:
        rod(ink, x, .454, z, .536, .124)
        rod(c, x, .535, z, .462, .121)
        ring(milk, x, .567, z, .459, .287)
        star(milk, x, .61, z, .285, rx=-HALF)
    for s in sides:
        x = -.126 + s*.824
        soft(teal, x, .424, .349, .174, .084, .849, ry=-s*.29)
        soft(mint, x, .467, .349, .093, .067, .745, ry=-s*.29)
        for j in range(3):
            rod((honey, mango, coral)[j], x-s*(.37+j*.093), .417, .024+j*.196, .117, .076)
        box(candy, x-s*.078, .474, .893, .112, .165, .423, ry=-s*.569)
        soft(mango, -.123+s*.424, .479, 1.134, .661, .155, .15, ry=s*.483)
        rod(ruby, -.123+s*.683, .5, 1.012, .169, .219)
        rod(cream, -.123+s*.683, .608, 1.012, .123, .059)
        line(ice, (-.13+.819*s, .457, -1.061), (-.13+.544*s, .457, -1.341), .083)
    for j in range(5):
        rod((coral, honey, pool, lilac, candy)[j], -.116+(j-2)*.235, .437, -1.232, .122, .108)
    ball(ice, .141, .506, .646, .237)
    ball(milk, .111, .589, .704, .079)
    box(brass, .884, .455, .247, .066, .175, 2.891)
    rod(ice, 1.009, .496, 1.212, .071, 1.021, rx=HALF)
    for j in range(6):
        disc(fog, 1.009, .496, 1.14+j*.081, .158, .038)
    soft(wine, -.126, .439, 1.568, 1.986, .138, .291)
    star(honey, -.126, .518, 1.576, .211, rx=-HALF)
    for s in sides:
        soft(petal, -.126+s*.531, .513, 1.576, .681, .034, .058)
    box(ink, 0, .434, 1.852, 2.562, .272, .317)
    soft(honey, 0, .548, 1.901, 2.531, .141, .132)
    soft(ink, -.256, -.02, 1.971, .761, .534, .159)
    for j in sides:
        soft(ruby, -.256+j*.153, .009, 2.058, .197, .309, .063)
        soft(butter, -.256+j*.153, .033, 2.087, .053, .21, .029)
    disc(honey, -.96, .052, 1.964, .258, .133)
    disc(brass, .953, .027, 1.967, .233, .178)
    disc(ice, .953, .027, 2.148, .095, .323)
    ball(coral, .953, .027, 2.306, .269, .262, .194)
soft(grape, 0, 2.598, -1.734, 2.791, 2.113, .775, **paint)
soft(honey, 0, 2.624, -1.415, 2.678, 1.932, .229)
soft(denim, 0, 2.628, -1.296, 2.571, 1.809, .105)
title('COMET', butter, 0, 3.157, -1.226, 2.091, .317, .059)
soft(ink, 0, 2.053, -1.224, 1.475, .46, .113)
title('0420', coral, 0, 2.062, -1.151, 1.178, .268, .049)
for j in range(3):
    soft((candy, mango, honey)[j], -.219+j*.021, 2.47+j*.133, -1.228,
         1.391-j*.099, .107, .063, rz=.209)
star(honey, .465, 2.631, -1.196, .721, rz=-.278)
star(butter, .465, 2.631, -1.129, .537, rz=-.278)
for s in sides:
    halo(s*.977, 2.113, -1.225, .382, pool, True)
    spark(milk, s*.979, 2.748, -1.238, .259)
    box(night, s*.948, 1.624, -1.807, .26, .682, .591)
    disc(brass, s*1.071, 2.053, -2.13, .098, .072)
box(night, 0, 2.62, -2.114, 2.195, 1.443, .096)
grille(0, 2.709, -2.168, 1.666, 6, .12)
soft(slate, 0, 2.106, -2.166, .774, .158, .073)
# The beacon is visible from behind other cabinets.
for s in sides:
    rod(ink, s*.863, 3.681, -1.71, .415, .139)
    ball(pool if s == 1 else coral, s*.863, 3.796, -1.71, .334, .411, .334)


def cartridge(x, y, z, c, u=1):
    with frame(x, y, z, u):
        soft(c, 0, .38, 0, .757, .765, .199)
        box(ink, 0, .087, 0, .661, .164, .222)
        box(cream, 0, .465, .098, .617, .411, .029)
        star(c, 0, .465, .116, .303)
        for j in range(4):
            box(honey, (j-1.5)*.123, .069, .109, .056, .091, .019)


def pixel_island(x, y, z, u=1):
    """A relief landscape for the cartridge console, photographed mid-jump."""
    with frame(x, y, z, u):
        soft(sky, 0, 0, 0, 2.874, 1.819, .114)
        disc(butter, .761, .355, .057, .481, .051)
        for xx, yy, r in [(-.799,.392,.343),(.402,.579,.271),(.857,.226,.145)]:
            soft(milk, xx, yy, .077, r*1.721, r*.35, .05)
            soft(milk, xx+.037, yy+r*.182, .077, r, r*.474, .051)
        for j in range(3):
            ball((teal, pool, fern)[j], -.787+.736*j, -.306, .067,
                 .978, .862+.321*sin(j*2.31), .063)
        soft(marine, 0, -.581, .102, 2.351, .358, .055)
        for xx, yy in [(-.9,-.553),(-.621,-.674),(.861,-.603),(.528,-.531)]:
            soft(foam, xx, yy, .134, .226, .038, .023)
        for i in range(3):
            xx, yy = -.914+.908*i, -.404+.13*i
            box(walnut, xx, yy, .129, .608, .222, .107)
            box(bud, xx, yy+.108, .144, .664, .112, .105)
            for t in sides:
                box(oak, xx+.165*t, yy-.014, .181, .085, .069, .026)
        mascot(-.187, .238, .111, .591, coral, milk, .131)
        for i in range(3):
            disc(honey, .345+i*.272, .19+.071*sin(i*1.74), .091, .134, .113)
        title('1', milk, -1.037, .645, .084, .09, .146, .064)
        for j in range(3):
            ball(ruby, -.829+j*.152, .651, .076, .111, .117, .063)


# 08. A chunky tube TV, wood-veneered stereo cabinet, cartridge console and
# two controls docked on the lip. Open side cubbies stay visible at low angles.
k.start('gametv', ['Cartridge TV', 5.43, 3.1, 4.91, 'oak'])
feet(2.117, .856, .353, .214, pine)
box(walnut, 0, .341, 0, 5.287, .203, 2.186)
box(cocoa, 0, .792, -.996, 5.196, .91, .182)
for s in sides:
    for xx in (1.131, 2.481):
        box(oak, xx*s, .804, 0, .199, .916, 2.182, **paint)
    for i in range(4):
        with frame(s*(1.349+i*.273), .434, .607):
            soft((coral, teal, butter, marine)[(i+s)%4], 0, .332, 0, .231, .647, .783)
            box(cream, 0, .454, .397, .167, .163, .028)
            box(brass, 0, .138, .399, .181, .043, .028)
box(cream, 0, .57, .422, 1.874, .274, 1.21)
soft(night, 0, .752, .52, 1.714, .207, .928)
soft(ink, 0, .839, .35, 1.106, .107, .273)
cartridge(0, .781, .361, coral, .552)
for s in sides:
    soft(ink, .528*s, .581, 1.019, .428, .142, .072)
    for t in sides:
        disc(fog, .528*s+.102*t, .581, 1.064, .063, .042)
    soft((pool, coral)[s>0], .671*s, .783, .985, .216, .09, .067)
box(oak, 0, 1.236, 0, 5.426, .19, 2.653, **paint)
box(maple, 0, 1.156, 1.275, 5.278, .077, .118)
soft(night, 0, 1.428, -.349, 3.494, .237, 1.562)
soft(teal, 0, 2.685, -.665, 3.788, 2.458, 1.312)
soft(cream, 0, 2.691, -.173, 4.366, 2.586, 1.286)
soft(ink, -.376, 2.686, .386, 3.332, 2.259, .375)
soft(marine, -.376, 2.696, .538, 3.079, 2.026, .159)
pixel_island(-.376, 2.698, .627)
soft(brass, 1.657, 2.673, .473, .654, 2.116, .133)
for i in range(2):
    y = 3.403-i*.542
    disc(ink, 1.651, y, .577, .428, .171)
    disc(milk, 1.651, y, .667, .329, .115)
    soft(pine, 1.651, y, .732, .268, .062, .032, rz=1.12-i*1.693)
grille(1.651, 2.244, .544, .441, 6, .103)
disc(coral, 1.651, 1.844, .556, .175, .087)
for s in sides:
    with frame(s*1.247, 1.519, .975, .317, rx=-1.198, ry=-s*.123):
        gamepad((pool, coral)[s>0])
    soft(pine, 1.247*s, 1.399, .954, 1.39, .165, .53, rx=.233)
    with frame(s*1.311, 2.619, -1.295, ry=PI):
        grille(0, 0, .023, .688, 9, .145)
box(pine, 0, 2.584, -1.329, 1.471, 1.191, .142)
grille(0, 2.831, -1.409, 1.127, 4, .119)
for i, c in enumerate((milk, honey, coral)):
    disc(c, (i-1)*.293, 2.322, -1.439, .216, .149)
    disc(void, (i-1)*.293, 2.322, -1.518, .111, .063)
rod(night, .041, 4.001, -.494, .622, .163)
ball(teal, .041, 4.078, -.494, .486, .343, .452)
for s in sides:
    line(fog, (.041, 4.154, -.494), (.041+s*.876, 4.832, -.494), .051)
    ball(coral if s == 1 else pool, .041+s*.876, 4.832, -.494, .154)


# 09. Saturday screenings. A tiny hand-layered picture of the Lantern
# lighthouse sits on the pull-down cloth. The projector rides on its own dolly.
mould('jib', rounded_outline([(-.29,-.39), (.264,-.39), (.264,.496)], .071), .097, .012)
mould('breakwater', rounded_outline([(-.689,.162), (.689,.162), (.462,-.156), (-.411,-.156)], .077), .125, .021)


def harbor_film(x, y, z, scale=1):
    with frame(x, y, z, scale):
        box(denim, 0, 0, 0, 4.846, 2.668, .098)
        disc(mango, -.833, .111, .04, 1.874, .107)
        disc(butter, -.833, .131, .09, 1.661, .056)
        for xx, yy, ww in [(-1.411,.489,.941), (-.312,.804,.62), (1.582,.627,.874)]:
            soft(cream, xx, yy, .1, ww, .123, .131)
            soft(cream, xx-.066, yy+.063, .092, ww*.529, .179, .119)
        for xx, yy, u in [(-1.954,.816,.264), (-.113,.422,.141), (.586,.893,.193),
                          (1.893,.014,.236), (2.098,1.068,.158)]:
            spark(milk, xx, yy, .055, u)
        # Distant islands, light keeper's tower and striped lantern window.
        for xx, yy, u, c in [(1.484,-.382,1.371,pine),(.814,-.419,1.117,teal),
                             (-1.798,-.451,1.158,marine), (-.744,-.548,1.748,pine)]:
            ball(c, xx, yy, .099, u, .703, .174)
        box(milk, .951, .22, .17, .421, 1.199, .197)
        for j in range(3):
            box(coral, .951, -.194+j*.348, .261, .432, .143, .076)
        box(ink, .951, .759, .193, .581, .096, .312)
        box(butter, .951, .918, .184, .335, .268, .239)
        part('shade', coral, .951, 1.101, .179, .641, .222, .477)
        for s in sides:
            box(ink, .951+s*.201, .909, .237, .063, .249, .153)
        box(teal, 0, -.853, .181, 4.694, .779, .125)
        for j in range(3):
            soft((pool, marine, pine)[j], 0, -.618-j*.243, .228, 4.678, .287, .082)
        for xx, yy, w in [(-1.847,-.579,.56),(-1.172,-.797,.449),(.451,-.728,.729),
                          (.981,-1.022,.461),(1.683,-.867,.599),(-1.742,-1.085,.371)]:
            soft(foam, xx, yy, .274, w, .051, .04)
        cut('breakwater', coral, -.484, -.832, .294, .949)
        soft(milk, -.484, -.731, .352, 1.228, .06, .054)
        box(walnut, -.513, -.174, .216, .068, 1.218, .371)
        cut('jib', milk, -.847, -.186, .206, 1.087)
        cut('jib', honey, -.231, -.287, .203, .812, ry=PI)
        soft(coral, -.381, .398, .326, .297, .119, .089)


def caster(x, z, size=.263):
    disc(ink, x, size*.5+.001, z, size, size*.62)
    soft(ink, x, .006, z, size*.258, .012, size*.441)
    disc(maple, x, size*.5, z+size*.269, size*.587, size*.241)
    soft(brass, x, .953*size, z, size*.44, size*.512, size*.444)


k.start('projector', ['Harbor cinema', 5.58, 3.74, 4.54, 'ink'])
for s in sides:
    soft(ink, s*2.222, .086, -1.152, .641, .172, 1.433)
    box(slate, s*2.222, 2.207, -1.489, .143, 4.291, .194, **paint)
    soft(brass, s*2.222, .286, -1.489, .234, .392, .261)
    rod(honey, s*2.701, 4.358, -1.266, .356, .175, rz=HALF)
box(ink, 0, 2.837, -1.315, 5.197, 3.081, .223, **paint)
box(cream, 0, 2.837, -1.209, 5.018, 2.861, .079)
harbor_film(0, 2.831, -1.146)
rod(night, 0, 4.357, -1.266, .311, 5.422, rz=HALF)
rod(night, 0, 1.304, -1.266, .179, 5.253, rz=HALF)
rim(brass, 0, 1.139, -1.258, .288)
for t in sides:
    line(night, (t*2.187, .376, -1.486), (t*1.289, 1.369, -1.442), .089)
    box(slate, 0, 2.762+t*1.149, -1.451, 4.562, .158, .123)
with frame(1.381, 0, .917, ry=.327):
    for s in sides:
        for t in sides:
            caster(.741*s, .473*t, .244)
            rod(ink, .741*s, .617, .473*t, .104, .702)
    box(oak, 0, .304, 0, 1.812, .116, 1.26)
    box(oak, 0, .989, 0, 1.857, .162, 1.31)
    # Metal movie cans on the lower deck, stacked slightly off centre.
    for j in range(3):
        rod((marine, coral, teal)[j], -.139+j*.132, .444+j*.166, 0, 1.017, .176)
        rod(cream, -.139+j*.132, .48+j*.166, 0, 1.043, .048)
    soft(cream, 0, 1.374, 0, 1.577, .657, 1.185)
    soft(pine, 0, 1.237, 0, 1.604, .204, 1.101)
    with frame(.366, 1.413, -.556, ry=PI):
        disc(ink, 0, 0, .056, .537, .274)
        rim(brass, 0, 0, .199, .529)
        disc(pool, 0, 0, .204, .373, .088)
        ball(foam, -.048, .074, .249, .152, .073, .029)
    grille(-.344, 1.438, -.579, .594, 5, .061)
    grille(-.245, 1.425, .587, .766, 5, .067)
    disc(coral, .424, 1.433, .586, .189, .088)
    for i in range(4):
        rod((coral, ink, ink, mango)[i], -.451+i*.276, 1.714, .145, .157, .086)
    for s in sides:
        with frame(.782*s, 1.443, 0, ry=s*HALF):
            for j in range(5):
                soft(ink, (j-2)*.153, 0, 0, .074, .261, .057, rz=-.264)


    # Two pinned take-up reels and the dark strip of film between them.
    for s in sides:
        xx = s*.423
        line(ink, (.116*s, 1.619, -.173), (xx, 2.027, -.173), .112)
        disc(ink, xx, 2.027, -.17, .599, .174)
        for t in sides:
            disc(fog, xx, 2.027, -.17+t*.078, .697, .057)
            for j in range(5):
                a = j*TAU/5+s*.27
                disc(ink, xx+.211*sin(a), 2.027+.211*cos(a), -.17+t*.106, .155, .023)
            disc(brass, xx, 2.027, -.17+t*.121, .134, .07)
    box(ink, 0, 1.797, -.17, .854, .036, .131)


# 10. The match-day scoreboard. The twelve curved dark patches on the ball
# follow the vertices of an icosahedron, so the ball reads from every side.
pentagon = rounded_outline([(.154*sin(j*TAU/5), .154*cos(j*TAU/5)) for j in range(5)], .022, 3)
rows = [[(x, y, .441) for x,y in pentagon]]
for t in (1, .948, .789, .622, .472, .299, .119):
    rows.append([(x*t, y*t, sqrt(.509**2-t*t*(x*x+y*y))) for x,y in pentagon])
loft('ball-panel', rows)
mould('pennant', rounded_outline([(-.381,.53), (.381,.53), (.381,-.227),
                                 (0,-.606), (-.381,-.227)], .048), .108, .018)


def football(x, y, z, u):
    with frame(x, y, z, u, rx=.284, rz=.243):
        ball(milk, 0, 0, 0, 1)
        for s in sides:
            cut('ball-panel', ink, 0, 0, 0, rx=s*HALF)
            for i in range(5):
                with frame(0, 0, 0, ry=TAU*(i+.25*s)/5):
                    cut('ball-panel', ink, 0, 0, 0, rx=s*asin(1/sqrt(5)), rz=PI if s == 1 else 0)


k.start('gameday', ['Match day', 4.94, 1.9, 4.23, 'pine'])
plinth(4.94, 1.9, .217, pine)
box(maple, 0, .24, 0, 4.932, .108, 1.897)
soft(forest, 0, .309, 0, 4.781, .071, 1.744)
for s in sides:
    rod(ink, s*1.794, 1.379, -.295, .179, 2.199)
    rod(brass, s*1.794, .514, -.295, .262, .417)
    rod(brass, s*1.794, 1.859, -.295, .259, .591)
    rod(honey, s*1.682, 3.837, -.257, .46, .179)
    ball(coral if s < 0 else pool, s*1.682, 4.001, -.257, .378, .453, .378)
box(pine, 0, 2.831, -.255, 4.922, 2.039, .839, **paint)
box(brass, 0, 2.848, .161, 4.723, 1.817, .126)
box(void, 0, 2.847, .225, 4.602, 1.691, .079)
title('VS', cream, 0, 2.889, .273, .647, .344, .054)
for i, s in enumerate(sides):
    col = coral if s < 0 else pool
    soft(night, s*1.324, 2.748, .269, 1.368, 1.116, .123)
    title(('03','02')[i], col, s*1.324, 2.751, .342, 1.007, .801, .064)
    box(ink, s*1.324, 2.756, .377, 1.369, .038, .038)
    soft(col, s*1.324, 3.476, .282, 1.511, .152, .086)
    for j in range(3):
        disc(butter if j != 2 or i == 0 else slate, s*(1.837+j*.132), 2.083, .264, .084, .058)
    with frame(s*1.247, 1.217, -.168, 1.147):
        cut('pennant', col, 0, 0, 0, finish=False)
        rod(brass, 0, .467, 0, .103, 1.053, rz=HALF)
        star(milk, 0, .008, .078, .535, rz=-s*.245)
        soft(milk, 0, .335, .057, .722, .061, .037)
    with frame(s*1.287, 2.903, -.668, ry=PI):
        soft(marine, 0, 0, .013, 1.738, 1.491, .092)
        grille(0, .224, .063, 1.314, 5, .127)
        for t in sides:
            disc(brass, t*.578, -.481, .067, .128, .046)
soft(ink, 0, 2.297, .284, .921, .338, .082)
title('90', honey, 0, 2.293, .326, .493, .179, .052)
for j, (diam, y, h, c) in enumerate([(1.194,.423,.169,brass), (1.038,.579,.188,ink),
                                       (.973,.72,.123,honey), (.795,.804,.104,brass)]):
    rod(c, 0, y, .143, diam, h)
football(0, 1.354, .143, 1.17)


# 11. A standing QA station: portrait test runner, capture webcam, controller,
# handheld devices and a twin-fan tower. No seat or occupied anchor.
def keys(x, y, z, scale=1, c=cream):
    with frame(x, y, z, scale):
        soft(night, 0, .046, 0, 1.531, .112, .563)
        for j in range(4):
            for i in range(11):
                if j == 3 and i in range(3, 8):
                    continue
                col = c
                if i == 0 and j == 0:
                    col = coral
                if i == 10 and j == 2:
                    col = honey
                soft(col, (i-5)*.129, .112, (j-1.5)*.123, .109, .061, .101)
        soft(pool, 0, .112, .184, .627, .061, .103)


def checkmark(x, y, z, u=1):
    with frame(x, y, z, u):
        soft(mint, -.039, -.017, 0, .094, .041, .046, rz=-.74)
        soft(mint, .033, .009, 0, .151, .042, .045, rz=.896)


def monitor(w, h, shell, c):
    soft(ink, 0, .062, 0, w*.527, .132, .614)
    soft(slate, 0, .412, -.182, .168, .762, .172)
    center = h/2+.333
    box(shell, 0, center, -.014, w, h, .211)
    box(void, 0, center+.016, .079, w-.094, h-.121, .086)
    box(c, 0, center+.021, .111, w-.178, h-.227, .058)
    ball(pool, w*.386, .373, .098, .061, .033, .026)
    soft(night, 0, center, -.131, w*.462, h*.526, .136)
    grille(0, center+.091, -.203, w*.329, 4, .074)
    for s in sides:
        soft(fog, .215*w*s, .406, -.123, .177, .03, .039)


def phone(x, y, z, case, screen, u=1):
    with frame(x, y, z, u, rx=-.251):
        soft(case, 0, .397, 0, .432, .846, .112)
        soft(ink, 0, .397, .051, .403, .807, .052)
        soft(screen, 0, .397, .072, .355, .733, .037)
        soft(ink, 0, .731, .089, .156, .053, .019)
        star(milk, 0, .451, .099, .232)
        soft(milk, 0, .153, .089, .224, .028, .018)
    soft(night, x, y+.047*u, z-.014, .517*u, .133*u, .337*u)


k.start('testrig', ['Playtest bench', 5.88, 2.69, 3.76, 'petrol'])
feet(2.291, .797, .334, .253, ink)
for s in sides:
    box(marine, s*2.236, .673, -.047, 1.112, .877, 1.879, **paint)
    for j in range(2):
        box(teal, s*2.236, .452+j*.396, .903, .973, .344, .107, **paint)
        soft(brass, s*2.236, .526+j*.396, .973, .337, .075, .093)
    grille(s*2.236, .677, -.991, .697, 5, .104)
    soft(ink, 2.798*s, .668, -.086, .038, .366, .811)
box(slate, 0, .829, -.809, 3.612, .413, .189)
box(ink, 0, 1.093, 0, 5.773, .191, 2.612)
box(maple, 0, 1.189, 0, 5.872, .141, 2.634)
box(night, -.347, 1.265, .724, 3.227, .043, 1.056)
with frame(-.239, 1.256, -.727):
    monitor(2.463, 1.595, ink, denim)
    pixel_island(0, 1.161, .154, .721)
    soft(ink, 0, 1.973, -.019, .531, .222, .233)
    disc(pool, 0, 1.987, .103, .158, .061)
    disc(void, 0, 1.987, .139, .099, .039)
    disc(coral, .175, 1.987, .113, .042, .033)
with frame(-2.118, 1.256, -.478, ry=.347):
    monitor(1.301, 2.164, ink, night)
    soft(marine, 0, 2.211, .148, 1.019, .242, .064)
    title('QA', milk, 0, 2.221, .181, .539, .151, .037)
    for i in range(6):
        y = 1.913-i*.222
        if i != 4:
            checkmark(-.382, y, .149, .841)
        else:
            for s in sides:
                soft(coral, -.382, y, .152, .142, .041, .039, rz=.785*s)
        soft((aqua, butter, lilac)[i%3], .063-.066*sin(i), y, .137,
             .578-.132*sin(i), .072, .043)
    for i in range(6):
        box(pool if i < 4 else slate, -.387+i*.157, .615, .151, .122, .147, .049)
with frame(2.178, 1.251, -.355):
    soft(marine, 0, .973, 0, 1.081, 1.94, 1.632, **paint)
    soft(ink, 0, 1.021, .743, .934, 1.769, .216)
    for j in range(2):
        halo(0, .631+j*.788, .872, .692, (aqua, candy)[j])
    soft(brass, 0, 1.903, .277, .654, .124, .415)
    for j in range(3):
        rod((pool, coral, cream)[j], (j-1)*.158, 1.977, .266, .098, .061)
    for s in sides:
        with frame(.531*s, .949, -.016, ry=s*HALF):
            box(pine, 0, 0, 0, 1.262, 1.434, .082)
            grille(0, .312, .047, .897, 5, .118)
            spark(mint, 0, -.295, .045, .463)
    with frame(0, .992, -.798, ry=PI):
        halo(0, .286, 0, .686, fog)
        for j in range(3):
            soft(night, 0, -.276-j*.123, .026, .684, .074, .102)
phone(1.233, 1.269, -.028, candy, grape, .973)
phone(.682, 1.267, -.033, pool, marine, .782)
keys(-.303, 1.288, .83, 1.081)
soft(milk, .941, 1.384, .839, .323, .232, .479)
soft(ink, .941, 1.492, .768, .046, .04, .134)
with frame(-2.064, 1.442, .551, .237, rx=-1.176, ry=.294):
    gamepad(pool)
soft(teal, -2.064, 1.326, .51, .947, .171, .44, rx=.288, ry=.294)
# Cable bridge and rear ports between display stations and PC.
box(marine, -.216, 1.397, -1.208, 3.56, .289, .182)
for j in range(5):
    soft(ink, -.938+j*.351, 1.412, -1.301, .232, .103, .059)
    box(mint, -.94+j*.351, 1.412, -1.334, .141, .052, .021)


# 12. Rolling build farm. Swappable drive caddies, two switches, maintenance
# handles, patch leads and a pair of service fans visible from the rear.
cord('patch', bezier([(-.317, .021, 0), (-.317, -.337, .306), (.306, -.334, .326),
                     (.306, 0, 0)], 15), .049)
k.start('server', ['Build server', 2.69, 2.81, 4.54, 'ink'])
for s in sides:
    for t in sides:
        caster(s*.966, .724*t, .263)
box(ink, 0, .364, 0, 2.464, .251, 1.986)
box(slate, 0, 2.407, 0, 2.363, 4.088, 1.922, **paint)
box(ink, 0, 2.449, .896, 2.19, 3.949, .189)
box(ink, 0, 4.427, 0, 2.443, .174, 1.99)
for j in range(11):
    soft(slate, (j-5)*.173, 4.513, 0, .079, .048, 1.363)
for s in sides:
    with frame(s*1.173, 2.406, -.021, ry=s*HALF):
        soft(night, 0, 0, .013, 1.664, 3.65, .082)
        box(marine, 0, 0, .068, 1.479, 3.432, .064, **paint)
        for t in sides:
            grille(0, t*1.251, .101, 1.065, 5, .121)
            for j in sides:
                bolt(.639*t, 1.571*j, .107, .111, fog)
        soft(ink, 0, .311, .119, .72, .139, .103)
        for j in range(3):
            soft(pool if j != 1 else honey, (j-1)*.184, -.198, .098, .106, .374, .053, rz=-.438)
    box(fog, s*1.028, 2.391, 1.001, .098, 3.782, .104)
    for j in range(8):
        disc(ink, 1.031*s, .661+j*.496, 1.061, .058, .038)
# Power supply and diagnostic display.
soft(night, 0, .877, 1.034, 1.869, .629, .107)
halo(-.598, .871, 1.076, .457, pool)
soft(pine, .166, .876, 1.104, .873, .393, .067)
for j in range(6):
    h = .102+.17*sin(j*.961)**2
    soft(mint if j < 4 else honey, -.144+j*.124, .729+h*.5, 1.139, .083, h, .034)
disc(coral, .757, .894, 1.109, .141, .066)
for j in range(4):
    y = 1.436+j*.424
    box(slate if j%2 else night, 0, y, 1.052, 1.851, .363, .149)
    for i in range(4):
        x = (i-1.5)*.421
        soft(void, x, y, 1.131, .369, .274, .077)
        soft(fog, x-.047, y, 1.169, .181, .134, .057)
        disc(honey if i == j == 2 else mint, x+.098, y, 1.176, .057, .033)
for j in range(2):
    y = 3.39+j*.573
    box(marine, 0, y, 1.044, 1.843, .451, .108)
    for i in range(8):
        x = (i-3.5)*.218
        soft(ink, x, y+.036, 1.109, .174, .169, .068)
        soft(mint if (i+j)%3 else honey, x, y+.158, 1.111, .087, .038, .052)
    for i in range(2):
        c = (honey, pool, coral, violet)[j*2+i]
        x = (i*2-1)*.436
        cut('patch', c, x, y+.027, 1.142)
        for t in sides:
            box(c, x+t*.325, y+.045, 1.151, .119, .111, .112)
with frame(0, 2.37, -.953, ry=PI):
    soft(night, 0, 0, .035, 2.144, 3.801, .113)
    for s in sides:
        halo(.508*s, 1.213, .118, .886, fog)
        halo(.508*s, -1.198, .118, .886, fog)
        rod(ink, s*.876, 0, .267, .102, 1.136)
        for t in sides:
            disc(ink, s*.876, t*.522, .177, .145, .276)
    grille(0, .004, .094, 1.283, 7, .158)


# 13. Game jam podium. A turned cup with open handles, a silver controller
# and a bronze ball-top stick share one carved walnut presentation cabinet.
k.lathe('jam-cup', [(.296,-.5), (.339,-.481), (.346,-.449), (.332,-.412),
                    (.184,-.384), (.121,-.349), (.092,-.261), (.097,-.168),
                    (.147,-.128), (.219,-.095), (.31,-.033), (.389,.062),
                    (.441,.203), (.46,.354), (.489,.406), (.499,.444),
                    (.488,.478), (.472,.499), (.447,.495), (.433,.463),
                    (.428,.387), (.397,.224), (.336,.107), (.261,.048),
                    (.163,.009), (.067,.004)])
cord('cup-handle', bezier([(.597,.467,0), (1.081,.763,0), (.914,.092,0),
                            (.637,.066,0), (.434,.052,0), (.397,-.05,0),
                            (.242,-.08,0)], 11), .103, 16)
k.start('awards', ['Game jam awards', 5.19, 1.98, 3.43, 'walnut'])
plinth(5.17, 1.861, .261, cocoa)
box(walnut, 0, .534, .026, 5.049, .709, 1.728, **paint)
box(maple, 0, .917, .017, 5.186, .164, 1.877)
for s in sides:
    for j in range(4):
        soft(oak, s*(1.309+j*.296), .547, .889, .158, .506, .073)
soft(pine, 0, .557, .892, 2.189, .501, .132)
title('JAM', butter, 0, .557, .963, 1.139, .293, .054)
for s in sides:
    star(honey, .858*s, .546, .966, .281)
    soft(oak, s*1.735, 1.178, 0, 1.477, .377, 1.519, **paint)
    soft(cream, s*1.735, 1.368, 0, 1.468, .089, 1.502)
    soft(night, s*1.735, 1.532, 0, 1.105, .252, 1.015)
    soft(ice if s < 0 else bronze, s*1.735, 1.688, 0, 1.042, .091, .946)
    disc(fog if s < 0 else bronze, s*1.735, 1.177, .767, .315, .086)
    title('2' if s < 0 else '3', milk, s*1.735, 1.177, .817, .117, .179, .038)
box(pine, 0, 1.381, 0, 1.799, .818, 1.692)
box(brass, 0, 1.762, 0, 1.837, .112, 1.742)
disc(mango, 0, 1.401, .866, .562, .154)
rim(butter, 0, 1.401, .949, .528, .323)
title('1', butter, 0, 1.399, .947, .171, .3, .055)
for j in sides:
    for i in range(3):
        soft(honey, j*(.489+i*.097), 1.279+i*.103, .843, .104, .212, .052, rz=-j*.584)
rod(ink, 0, 1.881, 0, 1.192, .173)
part('jam-cup', honey, 0, 2.681, 0, 1.384, 1.481)
ring(butter, 0, 3.333, 0, 1.414, .933)
ring(brass, 0, 2.339, 0, .302, .693)
for s in sides:
    cut('cup-handle', honey, 0, 2.641, 0, 1.051, ry=PI if s == 1 else 0)
star(mango, 0, 3.036, .643, .668)
star(milk, 0, 3.036, .698, .487)
# Silver and bronze prizes.
soft(slate, -1.735, 1.901, -.041, .27, .409, .243)
with frame(-1.735, 2.169, -.011, .247, rx=-.176):
    gamepad(ice)
soft(bronze, 1.735, 1.858, 0, .914, .296, .836)
soft(maple, 1.735, 2.01, 0, .937, .107, .832)
rod(walnut, 1.606, 2.081, 0, .31, .123)
rod(brass, 1.606, 2.253, 0, .11, .32)
ball(mango, 1.606, 2.473, 0, .441)
for j in sides:
    rod(ruby, 1.977, 2.091, .164*j, .169, .127)
box(cocoa, 0, .547, -.851, 4.784, .421, .057)
for j in range(9):
    soft(walnut, (j-4)*.485, .547, -.885, .367, .297, .039)


# 14. Four patterns cut from the same felt. The longer ears, horns, leafy
# sprout and spines change their profiles, including at thumbnail scale.
cord('smile', bezier([(-.094,.005,0), (-.062,-.086,.011), (.062,-.086,.011),
                      (.094,.005,0)]), .027, 10)


def plush(style, x, y, z, u, c, trim, yaw=0, detailed=True):
    with frame(x, y, z, u, ry=yaw):
        ball(c, 0, .419, 0, .787, .814, .688)
        ball(cream, 0, .394, .229, .591, .528, .342)
        ball(c, 0, .849, 0, 1.048, .897, .842)
        for s in sides:
            ball(c, .379*s, .452, .078, .245, .447, .292, rz=.356*s)
            ball(trim, .232*s, .124, .215, .356, .263, .423)
            ball(ink, .171*s, .864, .391, .106, .156, .105)
            ball(milk, .171*s-.013, .901, .432, .035)
            ball(petal, .308*s, .762, .324, .142, .083, .064)
            if detailed:
                ball(cream, .232*s, .124, .39, .192, .134, .086)
                for j in range(3):
                    soft(cream, s*(.351+.037*j), .972-.056*j, .268-.027*j,
                         .057, .021, .058, rz=.477*s)
        cut('smile', ink, 0, .775, .414)
        if style == 0:
            for s in sides:
                ball(c, .286*s, 1.336, -.049, .286, .728, .271, rz=-.293*s)
                ball(trim, .293*s, 1.366, .066, .129, .482, .082, rz=-.293*s)
            ball(cream, 0, .337, -.303, .351)
        elif style == 1:
            for s in sides:
                part('cone', trim, s*.303, 1.263, .014, .309, .476, .28, rz=-s*.437)
                ball(c, s*.483, .976, -.014, .303, .154, .229, rz=.537*s)
            for j in range(3):
                ball(trim, 0, .562+j*.204, -.323, .225, .29, .269)
        elif style == 2:
            for s in sides:
                ball(trim, s*.154, 1.364, .01, .183, .507, .257, rz=-s*.994)
                ball(trim, s*.397, 1.099, -.064, .289, .224, .258)
            ball(fern, 0, 1.306, .02, .137)
        else:
            for j in range(3):
                ball(trim, (j-1)*.231, 1.239-.061*abs(j-1), -.076, .247,
                     .307+.088*(j==1), .221, rz=(1-j)*.553)
            for s in sides:
                ball(trim, s*.489, .915, 0, .324, .174, .225, rz=.612*s)
        if detailed:
            star(trim, 0, .373, .4, .259, rz=-.113)
            # Blanket-stitched back seam and woven care tag.
            for j in range(7):
                yy = -.29+.091*j
                zz = -.411*sqrt(1-(yy/.449)**2)
                soft(cream, 0, .849+yy, zz, .109, .027, .049, rx=-yy*1.68, rz=.211)
            soft(cream, .324, .298, -.18, .246, .117, .071, ry=.456)
            soft(coral, .387, .297, -.237, .067, .068, .042, ry=.456)


k.start('plushies', ['Plush library', 3.61, 1.68, 3.87, 'sage'])
feet(1.322, .503, .338, .192, walnut)
box(teal, 0, .411, -.069, 3.547, .315, 1.447, **paint)
for side in sides:
    soft(pine, side*1.656, 1.299, -.053, .222, 1.823, 1.353)
    soft(cream, side*1.656, 1.301, -.073, .236, 1.512, .805)
    soft(mint, side*1.668, 1.301, -.073, .268, 1.296, .617, **paint)
    soft(mango, side*1.659, 2.21, -.066, .268, .449, 1.342)
    soft(pool, side*.837, .414, .681, 1.558, .224, .118)
    soft(milk, side*.835, .426, .75, .456, .093, .106)
box(maple, 0, .555, -.053, 3.486, .143, 1.516)
box(maple, 0, 2.108, -.063, 3.421, .158, 1.518)
box(pine, 0, 1.351, -.708, 3.361, 1.69, .16)
for j in range(7):
    soft(teal, (j-3)*.442, 1.332, -.796, .343, 1.316, .081, **paint)
plush(1, -.744, .626, .061, .873, sky, lilac, .171)
plush(2, .744, .626, .073, .883, honey, fern, -.117)
plush(0, -.635, 2.183, .062, .998, lilac, candy, .217)
plush(3, .687, 2.183, -.044, .859, pool, honey, -.316)


# 15. The prize crane. An open, unglazed frame lets the
# player see through to the trolley rail, the grabber and the soft prizes.
cord('talon', bezier([(0,0,0), (.213,-.026,0), (.451,-.174,0), (.364,-.431,0),
                      (.341,-.528,0), (.301,-.542,0), (.238,-.591,0)], 9), .079, 14)
k.start('claw', ['Pocket crane', 3.22, 2.83, 4.49, 'rose'])
plinth(2.922, 2.006, .206, wine, z=-.156)
soft(candy, 0, .827, -.161, 3.114, 1.398, 2.162, **paint)
box(ruby, 0, .296, -.164, 3.137, .136, 2.16)
box(cream, 0, 1.411, -.166, 3.193, .164, 2.209)
box(teal, 0, 1.526, -.166, 2.993, .112, 2.013)
soft(wine, -.51, .755, .882, 1.447, .693, .246)
soft(ink, -.51, .759, .989, 1.239, .507, .129)
soft(coral, -.51, .609, 1.051, 1.179, .132, .097)
soft(honey, -.51, .995, 1.037, 1.323, .103, .098)
soft(ink, .854, .75, .922, .759, .618, .165)
for s in sides:
    soft(mango, .861+.172*s, .804, 1.017, .228, .282, .07)
    soft(void, .861+.172*s, .794, 1.063, .053, .189, .043)
for s in sides:
    for t in sides:
        x, z = s*1.431, -.156+.953*t
        box(teal, x, 2.679, z, .164, 2.34, .172)
        box(mint, x, 2.675, z, .079, 2.366, .188)
        rod(brass, x, 1.679, z, .243, .241)
        rod(brass, x, 3.729, z, .221, .243)
    soft(cream, s*1.409, 3.681, -.166, .189, .137, 2.077)
    soft(cream, s*1.42, 1.742, -.166, .163, .184, 2.089)
    with frame(1.536*s, .875, -.109, ry=s*HALF):
        for j in range(3):
            star((butter, milk, mint)[j], -.553+.523*j, .071*sin(j*1.339), .022, .433, rz=-.127*j)
# Pile of fabric creatures and coloured capsules.
plush(3, -.788, 1.576, -.627, .588, violet, butter, -.274, False)
plush(0, .803, 1.576, -.586, .638, coral, cream, -.401, False)
plush(1, -.912, 1.576, .227, .613, pool, mango, .18, False)
plush(2, .81, 1.576, .292, .531, honey, fern, -.243, False)
for j in range(5):
    ball((cream, lilac, coral, mango, mint)[j], -.442+.209*j, 1.702+.061*(j%2), .223*cos(j*1.48),
         .363+.052*(j%2))
for t in sides:
    rod(ice, 0, 3.66, -.132+t*.306, .083, 2.819, rz=HALF)
box(slate, -.041, 3.639, -.132, .672, .216, .751)
rod(ink, -.041, 3.418, -.132, .113, .377)
for j in range(4):
    rod(brass, -.041, 3.279+j*.085, -.132, .151, .057)
rod(teal, -.041, 3.207, -.132, .449, .223)
rod(honey, -.041, 3.107, -.132, .371, .105)
for j in range(3):
    cut('talon', ice, -.041, 3.142, -.132, ry=-.404+j*TAU/3)
plush(0, -.041, 2.088, -.106, .623, petal, ruby, .213, False)
box(wine, 0, 3.869, -.164, 3.179, .203, 2.233)
soft(candy, 0, 4.105, -.164, 3.211, .594, 2.26, **paint)
soft(cream, 0, 4.372, -.164, 3.167, .128, 2.224)
for j in range(6):
    soft(petal, (j-2.5)*.451, 4.436, -.164, .183, .063, 1.641)
soft(mango, 0, 4.116, .977, 2.157, .739, .237)
soft(wine, 0, 4.112, 1.074, 2.019, .623, .147)
title('GRAB', milk, 0, 4.1, 1.158, 1.683, .384)
for s in sides:
    star(butter, s*1.296, 4.125, .982, .498, rz=-s*.261)
soft(cream, 0, 1.293, 1.003, 2.876, .24, .819)
soft(teal, 0, 1.424, 1.137, 2.541, .101, .507)
rod(ink, -.72, 1.515, 1.169, .391, .121)
rod(brass, -.72, 1.651, 1.169, .117, .273)
ball(coral, -.72, 1.869, 1.169, .399)
rod(night, .73, 1.516, 1.151, .484, .113)
rod(honey, .73, 1.587, 1.151, .369, .127)
soft(wine, 0, .821, -1.239, 2.59, .968, .083)
grille(0, .934, -1.288, 1.691, 5, .102)
for s in sides:
    disc(cream, s*1.031, .578, -1.298, .116, .061)


# 16. A carnival cart. The popped kernels have a pinched waist and four
# asymmetric lobes. They are instanced both in the kettle and in the paper tub.
kernel = []
for j in range(1, 22):
    a = PI*j/22
    row = []
    for n in range(28):
        b = n*TAU/28
        r = .467*sin(a)*(1+.149*sin(b*3-a)*sin(a)+.108*cos(4*b)*sin(2*a)**2)
        row.append((r*sin(b), -.495*cos(a)+.057*sin(3*b+a)*sin(a), r*cos(b)))
    kernel.append(row)
loft('pop', kernel)


def kernels(x, y, z, radius, size):
    for j in range(3):
        n = (10, 6, 1)[j]
        for i in range(n):
            a = i*TAU/n+j*.291
            r = radius*(.802, .451, 0)[j]
            cut('pop', (cream, butter, milk)[(i+2*j)%3], x+r*sin(a),
                y+j*size*.443, z+r*cos(a), size*(.911+.082*sin(i*1.41)), rx=.4*i, ry=a)


def spoke_wheel(x, z, side, r):
    with frame(x, r+.001, z, r, ry=PI if side < 0 else 0):
        rim(ink, 0, 0, 0, 2, 1.57, 'wheel')
        rim(brass, 0, 0, .066, 1.732, 1.121)
        for j in range(10):
            a = j*TAU/10
            soft(coral, .446*sin(a), .446*cos(a), 0, .119, .777, .172, rz=-a)
        disc(wine, 0, 0, .011, .651, .383)
        disc(honey, 0, 0, .216, .469, .149)
        disc(cream, 0, 0, .283, .194, .094)
    soft(ink, x, .008, z, .191*r, .016, .222*r)


k.start('popcorn', ['Popcorn cart', 4.32, 2.29, 4.27, 'clay'])
for t in sides:
    spoke_wheel(-.859, t*.93, t, .591)
    caster(1.078, t*.631, .369)
    rod(wine, 1.078, .496, .631*t, .116, .282)
    rod(brass, -.859, .588, t*.772, .173, .396, rx=HALF)
box(wine, .02, .679, 0, 2.917, .343, 1.658)
box(coral, .02, 1.026, 0, 2.952, .701, 1.724, **paint)
box(honey, .02, 1.318, 0, 3.061, .126, 1.807)
box(cream, .158, 1.441, 0, 3.558, .181, 1.902)
for t in sides:
    soft(wine, .389, 1.057, t*.856, 1.829, .391, .072)
    for j in range(5):
        star(butter, -.273+j*.334, 1.061, t*.898, .24, rz=.134*j)
    line(brass, (-1.298, 1.136, t*.594), (-2.082, 1.634, t*.594), .097)
    ball(brass, -2.082, 1.634, t*.594, .108)
    for s in sides:
        x, z = -.246+s*1.202, t*.777
        rod(brass, x, 2.352, z, .091, 1.727)
        rod(ruby, x, 1.709, z, .144, .363)
        rod(ruby, x, 3.044, z, .156, .384)
rod(walnut, -2.082, 1.634, 0, .154, 1.229, rx=HALF)
box(wine, -.246, 3.194, 0, 2.897, .178, 2.028)
for j in range(9):
    c = coral if j%2 == 0 else milk
    xx = -.246+(j-4)*.316
    for s in sides:
        soft(c, xx, 3.407, s*.538, .324, .182, 1.212, rx=.331*s, finish=j%2==0)
        soft(c, xx, 3.138, s*1.073, .319, .336, .138, finish=j%2==0)
        ball(c, xx, 3.003, s*1.073, .314, .24, .142, finish=j%2==0)
rod(brass, -.246, 3.627, 0, .147, 2.891, rz=HALF)
for s in sides:
    ball(honey, -.246+1.463*s, 3.627, 0, .228)
    soft(mango, -.246, 3.906, s*.041, 1.833, .711, .127)
    soft(wine, -.246, 3.907, s*.128, 1.721, .581, .114)
    with frame(-.246, 3.907, s*.192, ry=PI if s < 0 else 0):
        title('POP', cream, 0, 0, 0, 1.198, .346, .054)
# Hanging kettle on a hinged yoke, serving tray, fresh tub.
for s in sides:
    rod(ink, -.279+s*.599, 2.651, -.093, .057, .963)
    rod(brass, -.279+s*.584, 2.237, -.093, .162, .242, rz=HALF)
ball(brass, -.279, 2.26, -.093, 1.134, .715, 1.008)
rod(ink, -.279, 2.361, -.093, 1.186, .179, 1.058)
rod(honey, -.279, 2.447, -.093, 1.228, .081, 1.099)
kernels(-.279, 2.528, -.093, .572, .337)
box(mango, -.268, 1.587, .013, 2.154, .158, 1.361)
for j in range(14):
    cut('pop', (milk, butter, cream)[j%3], -.268+.77*cos(j*1.944), 1.74+.059*sin(j*.742),
        .496*sin(j*2.731), .239+.068*sin(j)**2, rx=.731*j, rz=1.1*j)
part('funnel', milk, 1.487, 1.843, .427, .708, .657)
for j in range(8):
    a = j*TAU/8
    with frame(1.487, 1.843, .427, ry=a):
        soft(coral, 0, -.01, .294, .128, .586, .055, rx=.201)
ring(ruby, 1.487, 2.122, .427, .733, .517)
kernels(1.487, 2.174, .427, .334, .232)


# 17. Two flavours, stirrers and fruit medallions. Trigger handles pivot
# above removable drip grilles on the stainless serving ledge.
def fruit(x, y, z, diameter, peel, flesh):
    with frame(x, y, z, diameter):
        disc(peel, 0, 0, 0, 1, .124)
        disc(cream, 0, 0, .068, .852, .067)
        disc(flesh, 0, 0, .106, .743, .044)
        for j in range(4):
            soft(cream, 0, 0, .119+(j%2)*.006, .042, .761, .035, rz=j*PI/4)
        disc(milk, 0, 0, .133, .139, .057)


def soda(x, y, z, c, u=1, straw=1):
    with frame(x, y, z, u):
        part('funnel', c, 0, .274, 0, .478, .558)
        part('funnel', milk, 0, .322, 0, .439, .177, .435)
        rod(milk, 0, .554, 0, .507, .061)
        rod(cream, 0, .601, 0, .452, .047)
        line(ink, (0, .577, 0), (.086*straw, .827, 0), .044)
        line(ink, (.079*straw, .811, 0), (.176*straw, .873, 0), .044)


k.start('slush', ['Frosty duo', 3.36, 2.23, 4, 'lagoon'])
plinth(3.087, 1.989, .202, pine)
soft(pool, 0, .816, -.078, 3.169, 1.342, 1.916, **paint)
box(milk, 0, 1.419, .019, 3.283, .181, 2.179)
soft(marine, 0, .683, .867, 2.761, .761, .183)
for s in sides:
    x = .753*s
    c, light, dark = (mango, butter, coral) if s < 0 else (aqua, mint, teal)
    grille(x, .673, .966, 1.087, 5, .112)
    disc(brass, x-s*.564, 1.197, .893, .149, .061)
    soft(ink, x, 1.528, .631, 1.126, .097, .769)
    for j in range(7):
        soft(fog, x+(j-3)*.134, 1.584, .641, .063, .041, .619)
    soft(pine, x, 1.907, -.511, 1.193, .883, .924)
    soft(cream, x, 2.32, -.214, 1.427, .478, 1.464)
    # Frozen drink chamber and ribbed lid.
    rod(dark, x, 2.598, -.216, 1.312, .202)
    rod(c, x, 3.077, -.216, 1.251, .994)
    rod(light, x, 3.538, -.216, 1.261, .153)
    for j in sides:
        soft(milk, x+j*.457, 3.137, .183, .074, .685, .083, ry=j*.742)
    rod(cream, x, 3.672, -.216, 1.397, .183)
    ball(dark, x, 3.756, -.216, 1.251, .337, 1.248)
    rod(ink, x, 3.919, -.216, .267, .149)
    fruit(x, 3.055, .402, .731, dark, light if s < 0 else jade)
    for t in sides:
        disc(brass, x+t*.477, 2.349, .513, .079, .051)
    disc(night, x, 2.348, .553, .34, .273)
    rod(ink, x, 2.213, .659, .147, .236)
    soft(slate, x+.232, 2.409, .665, .114, .547, .087, rz=-.431)
    soft(dark, x+.347, 2.641, .669, .264, .154, .192, rz=-.263)
    with frame(1.566*s, .853, -.166, ry=s*HALF):
        fruit(0, 0, 0, .693, dark, light)
    soft(pine, x, .864, -1.019, 1.317, .817, .132)
    grille(x, .999, -1.094, .943, 4, .106)
    soft(ink, x, .622, -1.092, .364, .093, .045)
    disc(ink, x, 1.837, -.959, .312, .129)
soda(-.754, 1.594, .717, coral, .689, -1)
soda(.701, 1.594, .741, teal, .661, 1)


# 18. Late-night pizza trolley. Each slice is a separate round-edged wedge.
pizza_arc = [(.861*sin(i*.075), .861*cos(i*.075)) for i in range(-5, 6)]
mould('slice', [(-.017,.052)]+pizza_arc+[(.017,.052)], .118, .013)
cord('pizza-crust', [(x,y,0) for x,y in pizza_arc], .127, 14)


def fizzy(x, y, z, u, c):
    with frame(x, y, z, u):
        rod(fog, 0, .053, 0, .351, .108)
        rod(c, 0, .336, 0, .408, .584)
        rod(ice, 0, .624, 0, .358, .084)
        ring(cream, 0, .662, 0, .373, .271)
        ring(slate, 0, .668, .03, .131, .153, .19)
        spark(milk, 0, .337, .201, .279)


k.start('snacks', ['Pizza break', 4, 2.4, 2.53, 'clay'])
for s in sides:
    for t in sides:
        caster(1.698*s, .908*t, .287)
        rod(brass, 1.698*s, .822, .908*t, .093, .974)
box(coral, 0, .375, 0, 3.797, .154, 2.179, **paint)
box(wine, 0, 1.204, 0, 3.919, .237, 2.296)
box(maple, 0, 1.344, 0, 3.991, .158, 2.391)
for s in sides:
    rod(brass, 1.888, 1.582, .857*s, .103, .443)
    ball(brass, 1.888, 1.792, .857*s, .127)
    box(coral, 0, 1.207, 1.157*s, 3.718, .119, .083, **paint)
rod(walnut, 1.888, 1.795, 0, .153, 1.746, rx=HALF)
# Flattened cartons below, served pie on a round tray above.
for i in range(3):
    with frame(-.478, .452+i*.201, -.017, ry=-.033+.037*i):
        box(oak, 0, .091, 0, 1.913, .184, 1.902)
        box(cream, 0, .174, 0, 1.934, .062, 1.932)
        soft(ruby, 0, .092, .954, .481, .115, .043)
        for s in sides:
            soft(walnut, .643*s, .087, .951, .243, .039, .043)
for j in range(8):
    rod(cream if j%2 else milk, 1.081, .482+j*.061, .073, .918, .069)
rod(marine, -.644, 1.456, -.041, 2.174, .101)
ring(cream, -.644, 1.501, -.041, 2.184, .568)
for i in range(8):
    # Slide a slice away from the wheel and turn it slightly.
    a = i*PI/4
    with frame(-.644+(-.106 if i == 2 else 0), 1.559, -.041, rx=-HALF, rz=a):
        cut('slice', honey, 0, 0, 0)
        cut('pizza-crust', oak, 0, 0, .058)
        disc(ruby, .082, .543, .074, .176, .054)
        disc(coral, -.084, .696, .073, .147, .052)
        rim(pine, -.042, .398, .079, .116, .167, 'wheel')
        ball(fern, -.157, .546, .071, .087, .146, .048, rz=-.562)
for j in range(3):
    fizzy(.696+j*.391, 1.419, -.684, .881, (ruby, pool, mango)[j])
# Paper tub of bread sticks, herb sauce and folded napkins.
part('funnel', coral, 1.353, 1.687, .323, .661, .537)
ring(milk, 1.353, 1.891, .323, .684, .673)
for i in range(6):
    a = i*TAU/6
    with frame(1.353, 1.668, .323, ry=a):
        rod(maple if i%2 else honey, 0, .399+.042*sin(i), .204, .142, .838, rx=.19)
rod(milk, .761, 1.519, .744, .438, .207)
rod(jade, .761, 1.621, .744, .368, .053)
for j in range(4):
    soft(mint if j%2 else milk, .741, 1.438+j*.033, .112, .431, .043, .521, ry=.031*j)


# 19. Balloon bouquet. The bow is tied to the upper gift, each string
# terminates in the knot of its balloon, and the gifts sit on the ground.
balloon_profile = bezier([(.019,-.5), (.029,-.398), (.478,-.261), (.498,.093),
                          (.514,.359), (.257,.507), (.031,.5)], 11)
k.lathe('helium', balloon_profile, 48)
cord('ribbon', [(0, i/22, .72*sin(PI*i/22)) for i in range(23)], .145, 10)
cord('bow', bezier([(0,.134,0), (-.457,.583,.172), (-.887,.006,.127), (-.067,.022,0)],
                  19), .104, 12)
star_path = [((.56 if j%2 == 0 else .291)*sin(j*PI/5),
              (.56 if j%2 == 0 else .291)*cos(j*PI/5)) for j in range(10)]
mould('foil-star', rounded_outline(star_path, .117), .362, .044)


def tie(key, c, a, b, w):
    dx, dy, dz = (v-u for u, v in zip(a, b))
    length = sqrt(dx*dx+dy*dy+dz*dz)
    part(key, c, *a, w, length, w, rx=atan2(dz, dy), rz=asin(-dx/length))


def gift(x, y, z, u, c, ribbon, turn=0, finish=False):
    with frame(x, y, z, u, ry=turn):
        soft(c, 0, .398, 0, 1.078, .796, 1.078, finish=finish)
        soft(c, 0, .747, 0, 1.151, .227, 1.151, finish=finish)
        for j in (0, 1):
            box(ribbon, 0, .401, 0, .177, .799, 1.092, ry=j*HALF)
            box(ribbon, 0, .748, 0, .191, .257, 1.171, ry=j*HALF)
            cut('bow', ribbon, 0, .867, 0, .851, ry=j*PI)
        ball(ribbon, 0, .937, 0, .246, .174, .228)


k.start('balloons', ['Birthday bouquet', 3.39, 2.21, 5.13, 'rose'])
gift(.268, 0, -.116, 1.169, coral, butter, -.111, True)
gift(-.922, 0, .492, .729, pool, milk, .259)
balloons = [(-.768, 3.516, -.546, 1.113, violet), (.323, 4.374, -.431, 1.307, coral),
            (1.177, 3.506, .143, .968, pool), (-1.116, 2.828, .222, .934, petal),
            (.078, 3.223, .527, 1.115, honey), (.63, 2.559, -.591, .931, mango),
            (-.763, 4.591, .346, 1.027, honey)]
for j, (x, y, z, size, c) in enumerate(balloons):
    turn = -.234*x
    foil = j in (3, 6)
    bottom = -.345 if foil else -.568
    knot = (x-sin(turn)*size*bottom, y+cos(turn)*size*bottom, z)
    tie('ribbon', cream if j%2 else maple, (.268, 1.132, -.116), knot, .114)
    with frame(x, y, z, size, rz=turn):
        part('cone', c, 0, bottom-.044, 0, .135, .164, .124)
        ball(c, 0, bottom-.023, 0, .122)
        if foil:
            cut('foil-star', c, 0, 0, 0)
            cut('lucky', butter if j == 6 else milk, 0, 0, .162, .705)
        else:
            part('helium', c, 0, 0, 0, 1, 1.149)
            ball(milk, -.231, .292, .405, .095, .219, .057, rx=-.179, rz=-.552)
            ball(milk, -.311, .131, .385, .071)


# 20. A low illuminated rhythm floor. Curved rails frame the arrows at the
# sides, leaving the near edge open. The scoring lights point at the player.
arrow_path = [(-.174,-.418), (.174,-.418), (.174,0), (.418,0), (0,.457), (-.418,0), (-.174,0)]
mould('beat-arrow', rounded_outline(arrow_path, .052), .137, .014)
cord('dance-rail', bezier([(0, .126, .932), (0, .872, .932), (0, 1.174, 1.022),
                          (0, 1.174, .587), (0, 1.174, .116), (0, 1.174, -.181),
                          (0, 1.174, -.57), (0, 1.174, -.896), (0, .966, -.849),
                          (0, .126, -.849)]), .121, 16)
k.start('rhythm', ['Step sequencer', 4.27, 4.88, 4.24, 'petrol'])
plinth(4.269, 4.622, .221, marine)
box(aqua, 0, .223, 0, 4.251, .111, 4.577)
box(ink, 0, .286, 0, 4.232, .098, 4.551)
step_colors = [candy, pool, honey, violet]
for i in range(3):
    for j in range(3):
        x, z = (i-1)*1.072, .579+(j-1)*1.071
        soft(slate, x, .337, z, 1.028, .111, 1.024)
        if i == j == 1:
            rod(night, x, .405, z, .866, .068)
            star(milk, x, .458, z, .666, rx=-HALF)
        elif i == 1 or j == 1:
            a = atan2(x, -(z-.579))
            idx = round(a/HALF)%4
            soft(step_colors[idx], x, .391, z, .933, .067, .917)
            cut('beat-arrow', milk, x, .432, z, .868, rx=-HALF, rz=-a)
        else:
            for v in sides:
                for u in sides:
                    rod(fog, x+u*.373, .396, z+v*.373, .084, .036)
for s in sides:
    cut('dance-rail', coral, s*1.849, 0, .638)
    rod(wine, s*1.849, 1.174, .639, .156, 1.091, rx=HALF)
    for t in (-.849, .932):
        rod(brass, s*1.849, .379, t+.638, .25, .151)
    soft(marine, s*1.687, 1.833, -1.689, .757, 3.166, .903, **paint)
    soft(ink, s*1.687, 1.833, -1.289, .611, 2.937, .218)
    for j in (0, 1):
        halo(s*1.687, .787+1.956*j, -1.178, .554, (candy, pool)[j], True)
    for j in range(6):
        soft(step_colors[j%4], s*1.687, 1.306+.174*j, -1.171, .312, .117, .068, rz=s*.228)
    rod(night, s*1.687, 3.409, -1.713, .517, .171)
    ball(candy if s < 0 else pool, s*1.687, 3.597, -1.713, .437, .46, .443)
soft(marine, 0, 2.033, -1.699, 2.986, 3.564, 1.105, **paint)
box(ink, 0, 2.574, -1.22, 2.794, 2.419, .381)
box(pool, 0, 2.581, -1.022, 2.588, 2.226, .098)
box(night, 0, 2.577, -.97, 2.441, 2.086, .098)
for i in range(4):
    x = (i-1.5)*.559
    soft(ink, x, 2.471, -.928, .486, 1.619, .069)
    cut('beat-arrow', step_colors[i], x, 1.982+.329*((i+2)%4), -.871, .466, rz=-HALF*i)
    soft(step_colors[i], x, 3.362, -.911, .508, .081, .063)
    for j in range(3):
        soft(slate, x, 1.902+j*.587, -.891, .252, .023, .023)
soft(ink, 0, 3.932, -1.386, 2.699, .599, .643)
title('BEAT', butter, 0, 3.946, -1.04, 1.795, .343, .066)
for s in sides:
    spark(candy if s < 0 else pool, 1.105*s, 3.941, -1.061, .301)
soft(slate, 0, 1.242, -1.214, 2.577, .257, .796)
for j in range(4):
    rod(step_colors[j], (j-1.5)*.554, 1.383, -1.001, .249, .118)
box(pine, 0, .826, -1.204, 1.988, .684, .15)
grille(0, .824, -1.128, 1.818, 4, .139)
box(slate, 0, 2.131, -2.238, 2.39, 2.991, .112)
grille(0, 2.893, -2.298, 1.828, 6, .117)
soft(ink, 0, 1.284, -2.311, 1.681, .558, .114)
for s in sides:
    disc(brass, .483*s, 1.284, -2.37, .262, .091)
    disc(void, .483*s, 1.284, -2.419, .163, .034)
    with frame(1.673*s, 1.753, -2.129, ry=PI):
        for j in range(8):
            soft(night, 0, -.667+.181*j, .01, .477, .081, .071)


# 21. The glass arch of a tabletop jukebox, scaled to stand on the floor.
# The concentric grooves, selection slips and tone arm are all geometry.
arch_top = [(1.363*cos(i*PI/32), 1.363*sin(i*PI/32)) for i in range(33)]
mould('jukebox-arch', arch_top+[(-1.363,-1.997), (1.363,-1.997)], .83, .089)
k.start('jukebox', ['Honeycomb jukebox', 3, 2.01, 3.74, 'clay'])
plinth(2.998, 1.722, .289, walnut)
box(brass, 0, .276, 0, 2.916, .131, 1.659)
cut('jukebox-arch', wine, 0, 2.331, -.288, 1.031)
cut('jukebox-arch', coral, 0, 2.326, .012, 1.012, **paint)
cut('jukebox-arch', honey, 0, 2.289, .187, .964)
cut('jukebox-arch', butter, 0, 2.279, .274, .898)
cut('jukebox-arch', walnut, 0, 2.263, .344, .805)
cut('jukebox-arch', pine, 0, 2.244, .429, .739)
for s in sides:
    soft(brass, 1.128*s, .892, .542, .339, 1.154, .376)
    soft(pool, 1.128*s, 1.216, .611, .228, 1.715, .322)
    for j in range(3):
        soft(cream, 1.127*s, .727+j*.536, .652, .312, .098, .324)
    soft(honey, 1.12*s, .448, .617, .493, .209, .418)
    with frame(1.386*s, 1.486, -.184, ry=s*HALF):
        soft(wine, 0, 0, 0, .688, 1.649, .123)
        for j in range(5):
            soft(honey, 0, -.343+.164*j, .061, .532, .071, .073)
        star(cream, 0, .513, .064, .347)
# Checker grille with two sets of lozenges.
soft(cocoa, 0, .977, .694, 1.939, 1.131, .182)
for j in range(7):
    xx = (j-3)*.248
    soft(brass, xx, 1.015, .788, .071, .922, .068)
    for t in sides:
        for v in sides:
            soft(honey, xx+v*.074, 1.024+t*.213, .817+v*.007, .303, .062, .064, rz=v*t*.941)
disc(ink, 0, 2.441, .714, 1.723, .162)
for j in range(3):
    rim(slate, 0, 2.441, .793, 1.521-j*.174, .57, 'hoop')
disc(coral, 0, 2.441, .805, .686, .101)
rim(cream, 0, 2.441, .853, .631, .443, 'hoop')
disc(brass, 0, 2.441, .874, .147, .137)
for j in range(11):
    a = PI*(j*.1-.5)
    disc(milk if j%2 else mango, 1.128*sin(a), 2.297+1.128*cos(a), .629, .129, .091)
line(cream, (.721, 2.798, .867), (.672, 2.377, .867), .067)
line(cream, (.672, 2.377, .867), (.493, 2.167, .867), .067)
disc(brass, .721, 2.798, .849, .176, .165)
soft(honey, .495, 2.159, .857, .142, .241, .107, rz=-.64)
soft(wine, 0, 1.732, .741, 2.601, .489, .42)
for i in range(11):
    x = (i-5)*.208
    soft(cream if i%3 else butter, x, 1.765, .955, .177, .239, .071)
    soft(night, x, 1.811, .991, .096, .046, .028)
soft(brass, 0, 1.521, .858, 2.386, .088, .203)
box(walnut, 0, 1.691, -.719, 2.131, 2.483, .121)
grille(0, 2.141, -.783, 1.52, 6, .139)
soft(wine, 0, .974, -.802, 1.081, .294, .131)
for s in sides:
    for t in sides:
        disc(brass, s*.913, 1.698+t*1.068, -.786, .099, .059)


# 22. The reverse of the sprint board is a working pinboard: branching
# dependency sketch, pinned colour study and an illustrated reference card.
k.start('sprint', ['Sprint board', 5.14, 1.44, 3.84, 'pine'])
for s in sides:
    for t in sides:
        caster(2.166*s, .513*t, .251)
    soft(pine, s*2.166, .329, 0, .31, .178, 1.434, **paint)
    rod(brass, s*2.166, 1.169, 0, .129, 1.549)
    soft(ink, s*2.166, .469, 0, .244, .231, .326)
    soft(teal, s*2.166, 1.136, 0, .273, .495, .299)
box(pine, 0, 2.391, 0, 5.139, 2.883, .297, **paint)
box(cream, 0, 2.403, .151, 4.923, 2.612, .122)
box(oak, 0, 2.403, -.151, 4.951, 2.667, .122)
for s in sides:
    soft(maple, s*.759, 2.431, .211, .043, 2.266, .033)
    for t in sides:
        bolt(2.483*s, 2.401+1.339*t, .146, .093)
for j in range(3):
    x = (j-1)*1.536
    col = (marine, mango, jade)[j]
    soft(col, x, 3.341, .227, 1.314, .378, .078)
    for i in range(3):
        disc(cream, x+.21*i-.181, 3.341, .266, .095, .039)
    if j == 0:
        soft(milk, x-.493, 3.341, .272, .163, .16, .041)
    elif j == 1:
        rim(ink, x-.493, 3.341, .271, .185, .189)
    else:
        checkmark(x-.493, 3.341, .275, 1.231)
    for n in range((3, 2, 3)[j]):
        y = 2.799-.538*n
        with frame(x, y, .231+n*.001, rz=.065*sin(j*1.947+n*2.149)):
            soft((butter, mint, petal, ice, milk)[(j+2*n)%5], 0, 0, 0, 1.207, .449, .052)
            soft(col, -.072, .068, .029, .811, .069, .023)
            soft(fog, -.166, -.063, .029, .597, .043, .023)
            disc(night, .439, -.068, .028, .166, .029)
            ball((candy, pool, mango)[(j+n)%3], .439, -.068, .047, .122, .123, .051)
            disc(coral, .019, .189, .037, .084, .052)
    if j == 1:
        with frame(x-.061, 1.691, .239):
            soft(night, 0, 0, 0, 1.141, .387, .066)
            for i in range(5):
                soft(pool if i < 3 else slate, -.409+i*.204, 0, .041, .137, .201, .043)
box(teal, 0, 1.119, .352, 4.56, .121, .456)
for j, c in enumerate((marine, ruby, pine)):
    rod(cream, -.926+j*.657, 1.231, .407, .119, .593, rz=HALF)
    rod(c, -1.132+j*.657, 1.231, .407, .133, .201, rz=HALF)
soft(ink, 1.56, 1.263, .396, .617, .179, .226)
with frame(0, 2.396, -.203, ry=PI):
    soft(milk, -.981, .072, .03, 2.189, 1.941, .057, rz=-.058)
    for j in range(3):
        x = -1.63+j*.657
        soft((marine, teal, coral)[j], x, .509, .066, .431, .244, .041)
        soft((honey, jade, lilac)[j], x, -.361, .066, .431, .244, .041)
        line(ink, (x,.383,.066), (-.98,.071,.066), .044)
        line(ink, (x,-.251,.066), (-.98,.071,.066), .044)
    disc(candy, -.98, .071, .083, .176, .049)
    for j in sides:
        disc(coral, -.98+j*.759, .888-.047*j, .076, .132, .081)
    with frame(1.087, .402, .033, rz=.105):
        box(marine, 0, 0, 0, 1.688, 1.19, .068)
        planet(.083, .046, .068, .736)
        for s in sides:
            spark(butter, .538*s, .236*s, .047, .264)
        soft(milk, 0, .574, .052, .393, .174, .05, rz=-.017)
    for j, c in enumerate((violet, pool, petal, butter)):
        soft(c, .524+.437*j, -.679, .018, .39, .577, .066, rz=-.152)
        disc(cream, .541+.437*j, -.478, .06, .079, .051)


def marker_cup(x, y, z, c):
    rod(c, x, y+.286, z, .496, .579)
    rod(cocoa, x, y+.572, z, .414, .043)
    ring(cream, x, y+.562, z, .506, .669)
    for j in range(6):
        with frame(x, y+.43, z, ry=j*TAU/6):
            paint_color = (pool, lilac, honey, candy, pine, coral)[j]
            with frame(0, 0, .104, rx=.149+.123*sin(2.7*j)):
                h = .593+.107*cos(3.241*j)
                rod(paint_color, 0, h*.5, 0, .081, h)
                part('cone', maple, 0, h+.044, 0, .086, .101)
                part('cone', ink, 0, h+.096, 0, .041, .053)


# 23. Character art desk. Recessed palette rail, paper swatches, pen rest,
# spring-balanced task lamp and two banks of flat files.
k.start('artdesk', ['Character art desk', 5.32, 2.69, 3.59, 'sage'])
feet(2.011, .798, .293, .231, walnut)
for s in sides:
    box(jade, 1.921*s, .694, -.029, 1.207, .882, 1.984, **paint)
    for j in range(3):
        soft(mint, 1.921*s, .424+j*.275, .951, 1.112, .239, .122)
        soft(brass, 1.921*s, .449+j*.275, 1.026, .379, .081, .061)
    box(forest, 1.921*s, .694, -1.009, 1.018, .748, .109)
box(pine, 0, 1.146, 0, 5.248, .189, 2.633)
box(maple, 0, 1.244, 0, 5.311, .171, 2.689)
soft(pine, -.243, 1.395, -.043, 2.801, .146, 1.289)
for s in sides:
    line(slate, (-.243+s*.871, 1.391, -.526), (-.243+s*.871, 2.051, -.122), .106)
with frame(-.243, 2.091, .023, rx=-.729):
    soft(ink, 0, 0, 0, 3.336, 1.983, .193)
    box(night, 0, .04, .089, 3.184, 1.764, .066)
    box(cream, -.143, .056, .124, 2.412, 1.526, .043)
    for j in range(6):
        disc((coral, honey, mint, pool, grape, candy)[j], 1.314, .669-.247*j, .127, .176, .058)
    for j in range(5):
        soft(fog, -1.466, .546-.239*j, .119, .121, .109, .043)
    # The same lantern creature in silhouette and final colour.
    for i in sides:
        with frame(-.137+.551*i, -.049, .156, .879):
            c = ink if i < 0 else teal
            ball(c, 0, 0, 0, .967, 1.061, .139)
            for t in sides:
                ball(c, .378*t, .422, 0, .316, .534, .114, rz=-.677*t)
                ball(c, .218*t, -.486, 0, .299, .19, .091)
                if i > 0:
                    ball(mint, .384*t, .416, .048, .161, .33, .081, rz=-.685*t)
            if i > 0:
                ball(mint, 0, .04, .059, .838, .712, .132)
                sprout_face(0, .029, .118, .727)
                star(honey, 0, -.369, .044, .194)
    soft(pool, .968, -.923, .092, .329, .048, .038)
    soft(slate, 0, .047, -.101, 1.603, 1.208, .151)
    grille(0, .241, -.178, 1.171, 4, .11)
marker_cup(1.933, 1.327, -.304, pool)
for i, c in enumerate((lilac, milk, petal, butter)):
    with frame(1.911, 1.353+i*.042, .606, ry=.081*i-.167):
        soft(c, 0, 0, 0, .811, .054, .744)
        if i == 3:
            for j in range(3):
                soft((coral, pool, candy)[j], (j-1)*.219, .03, -.081, .166, .287, .034)
soft(teal, 0, 1.376, 1.03, 1.992, .099, .29)
rod(ink, -.098, 1.461, 1.023, .109, 1.487, rz=HALF)
rod(cream, -.661, 1.461, 1.023, .117, .197, rz=HALF)
part('cone', fog, .741, 1.461, 1.023, .112, .211, rz=-HALF)
# Articulated desk lamp with twin balancing arms.
rod(pine, -2.166, 1.389, -.611, .679, .143)
joints = [(-2.166,1.392,-.611), (-2.491,2.515,-.637), (-1.738,3.453,-.031)]
for i in range(2):
    for t in sides:
        p, q = joints[i:i+2]
        line(teal, (p[0]+t*.077,p[1],p[2]), (q[0]+t*.077,q[1],q[2]), .076)
for point in joints:
    disc(pine, *point, .269, .181)
    disc(brass, point[0], point[1], point[2]+.081, .141, .112)
with frame(*joints[-1], rz=.436):
    part('shade', coral, 0, -.216, 0, .948, .537)
    ring(cream, 0, -.473, 0, .947, .573)
    ball(butter, 0, -.449, 0, .462, .296, .457)


# 24. Audio workstation with near-field monitors, condenser mic and a pop
# screen, piano controller, transport controls, sliders and a multitrack view.
k.start('soundrig', ['Sound workshop', 5.3, 2.68, 3.42, 'lilac'])
feet(2.221, .948, 1.278, .221, slate)
for s in sides:
    box(grape, 2.233*s, .719, 0, .329, .965, 2.067, **paint)
    box(night, 2.233*s, .328, 0, .387, .181, 2.202)
    soft(mint, 2.409*s, .687, 0, .043, .105, 1.416)
box(night, 0, .843, -.887, 4.622, .519, .241)
box(plum, 0, 1.173, 0, 5.241, .252, 2.606)
box(slate, 0, 1.294, 0, 5.299, .153, 2.673)
for s in sides:
    with frame(s*1.898, 1.366, -.656, ry=-s*.227):
        soft(plum, 0, .793, 0, 1.083, 1.636, .859, **paint)
        soft(ink, 0, .793, .366, .966, 1.488, .224)
        halo(0, .569, .486, .826, honey, True)
        halo(0, 1.216, .48, .393, fog, True)
        soft(night, 0, .777, -.437, .713, 1.204, .068)
        grille(0, 1.013, -.48, .544, 5, .1)
        disc(brass, 0, .429, -.496, .169, .091)
with frame(0, 1.369, -.832):
    monitor(2.658, 1.711, ink, night)
    for j in range(4):
        y = 1.727-j*.276
        c = (pool, petal, violet, honey)[j]
        soft(ink, 0, y, .148, 2.329, .223, .046)
        disc(c, -.997, y, .166, .112, .042)
        for i in range(3):
            soft(c, -.657+i*.687+.061*j, y, .181, .201+abs(.298*sin(i*1.627+j)), .131, .035)
    soft(milk, .193, 1.311, .212, .031, 1.166, .034)
    for i in range(17):
        soft(mint, -.876+.101*i, .669, .141, .067, .064+.156*sin(i*1.079)**2, .041)
soft(grape, -.162, 1.467, .704, 3.341, .261, 1.128, **paint)
box(ink, -.162, 1.599, .704, 3.179, .098, 1.037)
for j in range(18):
    x = -.166+(j-8.5)*.164
    box(milk, x, 1.679, .886, .152, .114, .586)
    if j%7 not in (2,6) and j!=17:
        box(ink, x+.082, 1.743, .743, .091, .152, .369)
for i in range(8):
    rod((coral,pool,honey,violet)[i//2], -.162+(i-3.5)*.323, 1.689, .389, .166, .143)
soft(ink, 2.011, 1.461, .617, .866, .217, 1.273)
for j in range(3):
    x = 2.011+(j-1)*.217
    soft(fog, x, 1.579, .743, .059, .061, .768)
    soft((coral, honey, pool)[j], x, 1.649, .502+j*.221, .169, .167, .127)
    rod(cream, x, 1.593, .168, .141, .128)
rod(night, -2.211, 1.408, .652, .559, .129)
line(ink, (-2.211,1.409,.652), (-2.468,2.571,.831), .095)
line(ink, (-2.468,2.571,.831), (-1.391,3.191,.882), .093)
disc(fog, -2.468, 2.571, .831, .228, .137)
rod(ink, -1.391, 3.107, .882, .138, .211)
rod(brass, -1.391, 2.852, .882, .337, .433)
ball(fog, -1.391, 2.574, .882, .382, .491, .383)
for j in range(4):
    ring(slate, -1.391, 2.479+j*.063, .882, .379, .223)
disc(night, -1.399, 2.499, 1.179, .443, .056)
rim(ink, -1.399, 2.499, 1.179, .506, .577)
line(ink, (-1.561,2.838,.882), (-1.621,2.613,1.181), .043)


# 25. Headset charging tree. The visor has its own mould with a nose cutout.
# The headband passes behind the two oculars, then over the crown.
half_mask = bezier([(0,.492), (.476,.492), (.916,.544), (1.009,.262),
                    (1.147,-.213), (1.019,-.536), (.594,-.548),
                    (.208,-.556), (.212,-.358), (0,-.358)], 8)
mould('visor', half_mask+[(-x,y) for x,y in half_mask[-2:0:-1]], .472, .089)
cord('head-band', bezier([(-.937,.046,0), (-.999,.141,-1.479), (.997,.141,-1.479),
                          (.937,.046,0)], 28), .207, 18)
cord('crown-band', bezier([(0,.369,.107), (0,.858,-.207), (0,.719,-1.107),
                            (0,.109,-1.102)], 24), .14)
k.start('vrstand', ['Headset dock', 4.49, 2.06, 3.3, 'petrol'])
rod(pine, 0, .118, 0, 2.559, .236, 2.056)
rod(pool, 0, .255, 0, 2.476, .091, 1.991)
part('flare', marine, 0, .698, 0, 2.389, .889, 1.899, rx=PI, **paint)
with frame(0, .675, .822, rx=-.309):
    soft(ink, 0, 0, 0, .924, .309, .171)
    for i in range(4):
        soft(pool if i < 3 else slate, (i-1.5)*.169, 0, .087, .113, .148, .048)
rod(pine, 0, 1.096, 0, 1.656, .211, 1.457)
ring(aqua, 0, 1.201, 0, 1.691, .577, 1.482)
rod(ink, 0, 1.639, -.168, .453, 1.171)
rod(brass, 0, 1.259, -.168, .537, .116)
soft(marine, 0, 1.441, -.124, 2.956, .191, .477, **paint)
soft(cream, 0, 2.103, .077, 1.61, .239, 1.119)
for t in sides:
    box(mint, t*.236, 1.436, .113, .046, .119, .036)
    soft(teal, t*1.484, 1.494, -.04, .518, .21, .644)
    with frame(t*1.533, 1.551, .033, rx=-.131, rz=-.286*t):
        soft(milk, 0, .381, 0, .287, .863, .291)
        soft(slate, 0, .614, .081, .312, .421, .197)
        ball(ink, 0, .846, .068, .542, .452, .409)
        rim(cream, 0, .899, -.041, .917, .644)
        soft(cream, 0, .539, -.023, .456, .151, .222)
        disc(marine, 0, .874, .267, .194, .114)
        for j in sides:
            disc(pool if t == 1 else coral, j*.099, .725, .201, .086, .076)
with frame(0, 2.611, .443, rx=-.109):
    cut('head-band', night, 0, 0, 0)
    cut('crown-band', cream, 0, 0, 0)
    soft(slate, 0, .161, -1.051, 1.293, .394, .29)
    soft(ink, 0, .152, -1.212, .731, .192, .131)
    cut('visor', ink, 0, .002, -.08, 1.067)
    cut('visor', cream, 0, .021, .101, 1.082)
    cut('visor', marine, 0, .024, .225, .98)
    cut('visor', void, 0, .036, .276, .896)
    for s in sides:
        disc(fog, .717*s, .124, .488, .217, .063)
        disc(ink, .717*s, .124, .521, .164, .047)
        ball(pool, .717*s-.029, .159, .543, .054)
        soft(aqua, .548*s, -.212, .477, .293, .049, .053)
        rod(marine, 1.074*s, .045, -.016, .483, .176, rz=HALF)
        rod(fog, 1.168*s, .044, -.014, .283, .061, rz=HALF)
        disc(teal, .462*s, -.033, -.334, .633, .141)
        disc(ink, .462*s, -.033, -.422, .562, .091)
        disc(denim, .462*s, -.033, -.467, .433, .081)
        ball(sky, .462*s, -.033, -.508, .327, .32, .061)
    spark(mint, 0, .087, .494, .337)
    for j in range(3):
        soft(slate, -.339+j*.105, .196, .484, .034, .144, .037, rz=-.501)


# 26. A cartridge shop shelf with facing covers, individual spines and
# pullout controller bins. The backing is laminated in contrasting strips.
k.start('cartshelf', ['Cartridge library', 4.47, 1.51, 4.1, 'walnut'])
feet(1.806, .492, .334, .226, pine)
box(walnut, 0, 1.842, -.578, 4.258, 3.286, .211, **paint)
for j in range(9):
    soft(oak, (j-4)*.439, 1.872, -.692, .371, 2.934, .063)
for s in sides:
    box(walnut, s*2.086, 1.862, -.011, .182, 3.243, 1.432, **paint)
    for j in (.609, 1.992, 3.163):
        rod(brass, 2.188*s, j, .314, .119, .083, rz=HALF)
for h in (.329, 1.211, 2.209, 3.486):
    box(maple, 0, h, 0, 4.464, .162, 1.483)
for s in sides:
    soft(teal, .994*s, .744, .061, 1.891, .706, 1.186)
    soft(pine, .994*s, .789, .641, .611, .203, .117)
    soft(brass, .994*s, .812, .702, .438, .076, .098)
    for j in sides:
        disc(cream, s*.994+j*.727, .527, .647, .095, .051)
for j in range(13):
    x = (j-6)*.297
    col = (pool, coral, butter, lilac, grape, jade, candy, marine)[(j*3)%8]
    height = .739+.068*cos(j*.479)
    soft(col, x, 1.282+height*.5, .118, .264, height, .971)
    box(cream, x, 1.834, .594, .176, .219, .049)
    soft(ink, x, 1.434, .601, .151, .058, .047)
    if j%2 == 1:
        disc(brass, x, 1.838, .632, .081, .035)
for j in range(3):
    x = (j-1)*1.273
    with frame(x, 2.278, .211, rx=-.129):
        col = (marine, ruby, grape)[j]
        soft(col, 0, .509, 0, 1.122, 1.039, .377)
        soft(ink, 0, .586, .179, .987, .743, .08)
        soft((denim, teal, violet)[j], 0, .588, .215, .899, .617, .037)
        if j == 0:
            planet(0, .588, .244, .49, mango)
        elif j == 1:
            mascot(0, .588, .239, .573)
        else:
            star(butter, 0, .588, .251, .567)
            for s in sides:
                spark(cream, .302*s, .589+.139*s, .235, .16)
        for s in sides:
            soft(milk, s*.301, .112, .179, .357, .057, .039)
    soft(brass, x, 2.351, .566, 1.068, .134, .122)
# The save sign is flanked by two enamel star finials.
soft(teal, 0, 3.799, -.064, 2.66, .59, .401)
title('SAVE', butter, 0, 3.831, .146, 1.587, .279, .045)
for s in sides:
    soft(pine, s*1.659, 3.77, -.086, .581, .421, .477)
    star(honey, s*1.659, 3.793, .172, .388)


# 27. Pinstripe calathea. The pattern passes through the folded blade like
# coloured clay inlay. It reads from above and from beneath the leaf.
def pinstripes():
    verts, faces = [], []
    for s in sides:
        for j in range(6):
            first = len(verts)
            for i in range(9):
                t = i/8
                y = .109+j*.126+.138*t
                r = .018+.484*sin(PI*y)**.73*(1.103-.211*y)
                x = (.092+t*.618)*r
                z = -.181*sin(PI*y)+.109*y*y+.183*x
                # An elliptical cross section with a fine point at each end.
                for k0 in range(8):
                    a = k0*TAU/8
                    sy = (.004+.029*sin(PI*t))*cos(a)
                    dz = (-.181*PI*cos(PI*y)+.218*y)*sy
                    sz = (.017+r*.065)*sqrt(1-(x/r)**2)*sin(a)
                    verts.append((x*s, y+sy, z+dz+sz))
                if i:
                    for k0 in range(8):
                        row = first+8*(i-1)
                        a, b = row+k0, row+(k0+1)%8
                        faces.append((a,b,b+8,a+8))
            faces.append(tuple(range(first,first+8)))
            faces.append(tuple(reversed(range(first+64,first+72))))
    mesh('pinstripe', verts, faces)


pinstripes()
k.start('calathea', ['Pinstripe plant', 3.03, 3.75, 3.63, 'rose'])
for j in range(3):
    a = j*TAU/3
    rod(walnut, .593*sin(a), .239, .593*cos(a), .189, .478)
    rod(brass, .593*sin(a), .069, .593*cos(a), .206, .113)
rod(walnut, 0, .428, 0, 1.761, .146)
pottery(0, 0, 1.846, 1.142, petal, 'flare', .458)
ring(cream, 0, .929, 0, 1.463, .534)
for j in range(13):
    a = j*TAU/13
    with frame(.804*sin(a), 1.144, .804*cos(a), ry=a):
        ball(ruby, 0, 0, 0, .128, .215, .129, rx=.216)
        ball(cream, 0, .084, .048, .119, .09, .089)
for j in range(17):
    a = j*2.399
    tier = j//6
    h = 1.156+.201*cos(j*1.916)
    r = (.56, .377, .173)[tier]
    rise = (.393, .683, .979)[tier]+.147*cos(j*.845)
    pitch = (1.168, .711, .311)[tier]+.183*sin(1.67*j)
    with frame(0, 1.431, 0, ry=a):
        line(forest, (0,0,.113), (0,rise,r), .061)
        with frame(0, rise, r, rx=pitch):
            c = (pine, forest, jade, 0x488550)[j%4]
            w = h*(.506+.087*cos(j*1.239)**2)
            part('ruffle', c, 0, 0, 0, w, h, h)
            part('pinstripe', (fern, mint, bud)[j%3], 0, 0, 0, w, h, h)
            part('midrib', lime, 0, 0, 0, w, h, h)


# 28. Flowering prickly pear. Bosses sit on the actual ellipsoid, rather
# than on a flat face. Each paddle grows from another, at a different angle.
def blossom(x, y, z, u, c):
    with frame(x, y, z, u, rx=.648):
        for i in range(7):
            a = TAU*i/7
            ball(c, .211*sin(a), .139, .211*cos(a), .243, .438, .318,
                 ry=a, rz=.071, rx=.189)
        ball(honey, 0, .276, 0, .346, .33, .347)
        for j in range(3):
            ball(butter, .088*sin(j*TAU/3), .437, .088*cos(j*TAU/3), .089)


def paddle(x, y, z, w, h, d, c, turn, lean, flower=None):
    with frame(x, y, z, ry=turn, rz=lean):
        ball(c, 0, 0, 0, w, h, d)
        for i in range(13):
            u = sin(i*2.39)*.417*sqrt(i/13)
            v = cos(i*2.39)*.433*sqrt(i/13)
            for s in sides:
                zz = s*d*sqrt(.25-u*u-v*v)
                ball(lime, w*u, h*v, zz, .047*w+.017, .076*w+.017, .051)
        if flower is not None:
            blossom(.084*w, .471*h, .016, .621*w, flower)


k.start('cactus', ['Prickly pear', 2.5, 1.96, 3.8, 'clay'])
pottery(0, 0, 1.937, 1.155, coral)
ring(cream, 0, .421, 0, 1.753, .951)
ring(brass, 0, .314, 0, 1.674, .43)
for j in range(12):
    a = j*TAU/12
    with frame(.851*sin(a), .696, .851*cos(a), ry=a):
        soft(honey if j%2 else milk, 0, 0, 0, .207, .206, .063, rz=.785)
paddle(-.086, 1.621, -.104, .989, 1.596, .658, forest, .217, .137)
paddle(.671, 2.126, -.147, .786, 1.26, .472, jade, -.415, -.756)
paddle(.964, 2.822, -.042, .568, .787, .428, fern, -.107, .106, candy)
paddle(-.783, 2.038, -.064, .763, 1.23, .509, fern, .265, .626, coral)
paddle(-.196, 2.863, -.011, 1.012, 1.436, .611, jade, -.146, -.111, petal)
paddle(.339, 1.395, .429, .476, .942, .346, bud, -.986, -.429)
paddle(-.439, 1.347, .391, .547, .671, .286, jade, .897, .467, butter)


# 29. A tiny forest in a brass lantern. The case is intentionally open between
# the bars, so the two mushrooms and the rosette garden remain fully visible.
k.lathe('toadstool', [(.12,-.5), (.359,-.467), (.464,-.412), (.498,-.346),
                      (.495,-.271), (.459,-.111), (.405,.073), (.338,.226),
                      (.262,.346), (.192,.417), (.107,.472), (.046,.497)])
def mushroom(x, y, z, u, c, tilt):
    with frame(x, y, z, u, rz=tilt):
        ball(cream, 0, .438, 0, .398, 1.099, .398)
        ring(maple, 0, .668, 0, .426, .489)
        part('toadstool', c, 0, 1.146, 0, 1.21, .744)
        ball(milk, 0, .842, 0, 1.161, .211, 1.161)
        for j in range(7):
            a = j*TAU/7
            r = .449 if j%2 else .327
            ball(milk, r*sin(a), 1.366 if j%2 == 0 else 1.267, r*cos(a),
                 .149, .084, .151, ry=a, rx=.757)
        ball(milk, .051, 1.507, -.039, .184, .059, .153)


def roseplant(x, y, z, u, c, c2):
    for i in range(9):
        tilt = 1.143-.069*i
        leaf(x, y, z, i*2.399, tilt, u*(1-.051*i), u*.431, c if i < 6 else c2)
    ball(c2, x, y+u*.361, z, u*.267, u*.521, u*.247)


k.start('terrarium', ['Lantern garden', 2.82, 2.82, 3.56, 'pine'])
rod(ink, 0, .106, 0, 2.417, .212)
rod(brass, 0, .231, 0, 2.713, .151)
rod(pine, 0, .444, 0, 2.691, .369, **paint)
ring(honey, 0, .599, 0, 2.814, .946)
rod(cocoa, 0, .627, 0, 2.488, .162)
for j in range(8):
    a = TAU*(j+.5)/8
    b = a+PI/4
    def node(r, h, v):
        return (r*sin(v), h, r*cos(v))
    p, q = node(1.317, .564, a), node(1.213, 2.202, a)
    line(brass, p, q, .053)
    line(brass, q, node(1.213, 2.202, b), .054)
    line(brass, q, node(.293, 2.914, a), .062)
    ball(honey, *q, .106)
    ball(mango, *node(1.342, .436, a), .098)
rod(pine, 0, 2.953, 0, .713, .177)
rod(brass, 0, 3.034, 0, .552, .119)
rim(brass, 0, 3.284, 0, .541, .69)
for j in range(7):
    a = j*TAU/7
    ball((jade, fern, forest)[j%3], .712*sin(a), .753, .761*cos(a), .882, .43, .712, ry=a)
mushroom(-.323, .728, -.146, .964, coral, .116)
mushroom(.415, .755, .23, .603, mango, -.194)
roseplant(.61, .823, -.533, .656, teal, mint)
roseplant(-.474, .879, .616, .591, jade, bud)
roseplant(.716, .873, .561, .45, bud, lime)
for j in range(9):
    a = TAU*j/9
    ball((oak, cream, maple)[j%3], .978*sin(a), .824, .979*cos(a), .211, .166, .244)


# 30. A little self-propelled studio courier. The packet is held by two
# padded grippers. The cargo battery and charging terminals are at the back.
k.start('buildbot', ['Build courier', 2.48, 2.63, 3.36, 'petrol'])
for s in sides:
    with frame(.766*s, 0, -.082, ry=HALF*s):
        soft(night, 0, .417, 0, 1.823, .781, .547)
        for t in sides:
            x = .57*t
            disc(ink, x, .413, .028, .824, .579)
            disc(fog, x, .413, .317, .549, .117)
            disc(teal, x, .413, .382, .401, .11)
            disc(honey, x, .413, .439, .166, .067)
        for j in range(7):
            soft(ink, (j-3)*.208, .046, .029, .159, .092, .566)
        disc(slate, 0, .407, .282, .369, .091)
        disc(pool, 0, .407, .344, .24, .061)
soft(marine, 0, .626, -.134, 1.769, .754, 1.779, **paint)
soft(ink, 0, .733, .749, 1.478, .288, .316)
for t in sides:
    soft(mint, t*.484, .736, .898, .256, .103, .071)
soft(cream, 0, 1.261, -.322, 1.502, .979, 1.214)
soft(brass, 0, .956, -.318, 1.53, .142, 1.241)
rod(ink, 0, 1.751, -.357, .713, .29)
rod(brass, 0, 1.776, -.357, .754, .108)
with frame(0, 2.291, -.383, ry=-.122, rz=.046):
    soft(teal, 0, .018, 0, 1.838, 1.044, 1.302, **paint)
    soft(cream, 0, .048, .133, 1.905, 1.096, 1.123)
    soft(ink, 0, .021, .581, 1.779, .878, .473)
    soft(void, 0, .031, .77, 1.571, .692, .122)
    for s in sides:
        soft(pool, s*.306, .034, .837, .145, .282, .072)
        ball(milk, s*.306-.018, .106, .87, .062)
        soft(candy, s*.561, -.067, .826, .161, .061, .046)
        rod(marine, s*.953, .069, -.044, .564, .176, rz=HALF)
        rod(honey, s*1.034, .069, -.044, .394, .094, rz=HALF)
        rod(cream, s*1.081, .069, -.044, .182, .054, rz=HALF)
    cut('smile', mint, 0, -.036, .84, 1.413)
    rod(pine, .419, .62, -.087, .259, .144)
    line(ink, (.419,.616,-.087), (.578,.926,-.122), .068)
    ball(coral, .578, .926, -.122, .226)
    grille(0, .035, -.637, 1.043, 5, .122)
soft(pine, 0, .984, .733, 1.724, .158, 1.159)
soft(oak, 0, 1.349, .736, 1.265, .618, .869)
box(coral, 0, 1.355, .736, .194, .638, .891)
box(brass, 0, 1.313, .736, 1.286, .093, .894)
soft(milk, -.371, 1.464, 1.169, .352, .173, .034)
for i in range(4):
    box(ink, -.481+i*.069, 1.464, 1.186, .024, .081+.031*(i%2), .016)
for s in sides:
    rod(marine, s*.801, 1.468, -.311, .431, .267, rz=HALF, **paint)
    line(ink, (.917*s,1.468,-.296), (1.039*s,1.251,.437), .184)
    ball(pool, 1.039*s, 1.251, .437, .351)
    line(fog, (1.039*s,1.251,.437), (.784*s,1.4,.903), .176)
    soft(honey, s*.716, 1.354, .954, .207, .387, .45)
    for j in sides:
        soft(brass, s*.647, 1.37+.113*j, 1.117, .222, .096, .136)
soft(marine, 0, 1.221, -.936, 1.144, .726, .214)
for s in sides:
    disc(honey, s*.267, 1.369, -1.066, .207, .114)
    disc(ink, s*.267, 1.369, -1.114, .121, .071)
grille(0, 1.094, -1.047, .771, 3, .079)


# 31. Photo booth with a real entrance. The gathered velvet curtain runs
# in a little brass track. The lens barrel has a separate iris and glints.
def curtain():
    sections = []
    for j in range(27):
        t = j/26
        gather = sin(PI*t)**1.57
        x = -.054+.282*gather
        w = .486-.336*gather
        sections.append([(x+cos(a)*w, 2.877*t, .116*sin(a)+.076*cos(4*PI*cos(a)))
                         for a in [i*TAU/60 for i in range(60)]])
    loft('drape', sections)


def instant(x, y, z, u, turn=0):
    with frame(x, y, z, u, rz=turn):
        box(milk, 0, 0, 0, .783, .996, .067)
        box(grape, 0, .067, .039, .668, .719, .046)
        ball(pool, 0, .043, .064, .546, .519, .094)
        for s in sides:
            ball(honey, s*.149, .257, .063, .131, .204, .071, rz=-.469*s)
            ball(ink, s*.096, .076, .104, .057, .092, .039)
        cut('smile', ink, 0, .03, .11, .603)
        soft(coral, 0, -.396, .037, .313, .057, .026)


curtain()
k.start('photobooth', ['Flash photo booth', 4.76, 3.32, 4.56, 'rose'])
plinth(4.422, 2.526, .223, wine)
box(maple, 0, .244, 0, 4.411, .144, 2.516)
box(candy, 0, 1.863, -1.067, 4.359, 3.346, .342, **paint)
box(plum, -2.034, 1.824, -.064, .334, 3.223, 2.313)
box(petal, -2.163, 1.839, -.071, .131, 2.962, 1.903, **paint)
box(violet, -.773, 1.856, -.899, 2.73, 3.249, .212)
for xx, yy, size in [(-1.437,1.132,.467),(-.561,2.223,.627),(-1.213,2.761,.367),
                     (-.137,1.054,.345),(-1.474,1.859,.219),(-.034,2.807,.184)]:
    spark(butter, xx, yy, -.789, size, rz=xx*.21)
soft(wine, -.728, .328, -.034, 2.118, .086, 1.883)
soft(candy, -.728, .37, -.034, 1.899, .049, 1.553)
rod(brass, -.697, 3.261, .941, .087, 2.729, rz=HALF)
for s in sides:
    with frame(-.712+s*.821, .433, .947, ry=PI if s < 0 else 0):
        cut('drape', ruby, 0, 0, 0)
        soft(honey, .277, 1.38, 0, .439, .156, .549)
        star(butter, .279, 1.35, s*.267, .289)
    for j in range(4):
        ring(brass, -.712+s*(.469+j*.235), 3.271, .939, .158, .161, .158, rz=HALF)
soft(candy, 1.283, 1.926, -.068, 1.82, 3.397, 2.329, **paint)
box(milk, 1.283, 1.857, 1.007, 1.652, 2.931, .213)
soft(marine, 1.283, 2.294, 1.114, 1.427, 1.361, .154)
disc(ink, 1.284, 2.366, 1.216, 1.027, .292)
rim(brass, 1.284, 2.366, 1.363, 1.01, .759)
disc(denim, 1.284, 2.366, 1.396, .796, .177)
disc(void, 1.284, 2.366, 1.484, .613, .147)
ball(pool, 1.284, 2.366, 1.549, .491, .491, .172)
ball(foam, 1.19, 2.472, 1.612, .137, .091, .087)
soft(ink, 1.289, 1.332, 1.133, 1.184, .239, .117)
soft(brass, 1.289, 1.372, 1.191, .982, .071, .037)
instant(1.328, .968, 1.201, .721, -.105)
disc(coral, 1.276, 1.761, 1.22, .204, .131)
soft(plum, 0, 3.532, 0, 4.548, .477, 2.648)
soft(mango, 0, 3.646, .011, 4.577, .358, 2.707)
for j in range(12):
    disc(butter, (j-5.5)*.303, 3.637, 1.33, .151, .121)
soft(candy, -.35, 4.061, .138, 3.456, .99, 1.609, **paint)
soft(wine, -.35, 4.091, .912, 3.204, .773, .245)
title('SNAP', butter, -.35, 4.09, 1.054, 2.439, .442, .069)
for s in sides:
    spark(milk, -.35+s*1.368, 4.096, 1.018, .212)
soft(pine, 1.692, 3.941, .451, .397, .337, .392)
ball(butter, 1.692, 4.235, .451, .609, .63, .617)
with frame(2.166, 1.921, -.021, ry=HALF):
    soft(wine, 0, 0, 0, 1.541, 2.631, .123)
    instant(-.188, .596, .079, 1.019, -.118)
    instant(.143, -.518, .078, 1.068, .19)
    for i in sides:
        disc(honey, .029, .479*i+.489, .139, .117, .093)
with frame(-2.218, 1.811, -.077, ry=-HALF):
    for j in range(3):
        star(cream, .239*sin(j*3.957), .721*(j-1), .012, .639, rz=j*.177)
box(wine, 0, 1.913, -1.244, 3.863, 2.831, .105)
for j in range(7):
    soft(coral, -.991+j*.327, 2.082, -1.302, .177, 1.934, .066, **paint)
grille(0, .781, -1.306, 2.371, 3, .113)


# 32. Electronics workbench. A magnifier hangs over an actual little bug
# model on a test board. The scope, colour jumpers, and supply are wired.
cord('scope-trace', [(i/20, .114*sin(i*PI/5), 0) for i in range(21)], .039)
cord('jumper', bezier([(-.123,0,0), (-.134,.371,0), (.143,.371,0), (.126,0,0)]), .032)
k.start('buglab', ['Debug bench', 4.71, 2.55, 3.28, 'petrol'])
feet(1.931, .878, 1.186, .232, pine)
for t in sides:
    box(marine, 1.931*t, .647, -.062, .195, .524, 1.851, **paint)
    rod(brass, 1.931*t, 2.114, -.988, .126, 1.992)
box(marine, 0, .816, -.811, 3.873, .361, .206, **paint)
box(pine, 0, 1.144, 0, 4.673, .202, 2.481)
box(oak, 0, 1.256, 0, 4.702, .146, 2.547)
box(marine, 0, 2.447, -1.004, 4.094, 1.553, .186, **paint)
box(night, 0, 2.453, -.932, 3.911, 1.363, .147)
box(brass, 0, 3.196, -.859, 4.237, .153, .539)
for s in sides:
    for i in range(4):
        c = (mango, coral, pool, lilac)[i]
        xx = s*(.987+i*.257)
        soft(slate, xx, 2.392, -.838, .201, 1.052, .11)
        rod(brass, xx, 2.549, -.746, .061, .887)
        rod(c, xx, 2.244, -.742, .139, .548)
        rod(ink, xx, 2.473, -.736, .153, .093)
        part('cone', ice, xx, 3.006, -.742, .072, .118)
soft(cream, 0, 2.562, -.719, 1.689, 1.069, .471)
soft(ink, -.144, 2.575, -.49, 1.192, .827, .143)
box(pine, -.124, 2.595, -.421, 1.061, .709, .074)
for j in (-1,0,1):
    box(teal, -.128, 2.597+.168*j, -.38, .983, .016, .018)
    box(teal, -.128+.224*j, 2.597, -.379, .016, .617, .018)
cut('scope-trace', mint, -.628, 2.601, -.362)
for i in range(3):
    disc(night, .622, 2.304+.263*i, -.476, .209, .141)
    disc((coral, pool, honey)[i], .622, 2.304+.263*i, -.387, .139, .059)
box(jade, -.079, 1.346, .218, 2.5, .061, 1.678)
box(forest, -.079, 1.394, .216, 1.894, .089, 1.239)
for j in range(8):
    soft(brass, -.849+.22*j, 1.455, .516, .084, .064, .418)
    soft(slate, -.849+.22*j, 1.503, .721, .147, .066, .145)
for s in sides:
    for j in range(3):
        cut('jumper', (coral, honey, pool)[j], -.083+s*.674, 1.436, -.232+j*.173)
# A real, very small six-legged bug. Split enamel wings and a pair of antennae.
ball(ink, -.104, 1.607, .263, .816, .429, .689)
for s in sides:
    ball(ruby, -.104+.167*s, 1.698, .133, .349, .378, .553, ry=-s*.139)
    for j in range(3):
        ball(ink, -.104+s*(.182+.055*sin(3.947*j)), 1.874-.021*abs(j-1), -.003+.137*j, .079)
        line(ink, (-.104+.261*s,1.657,.024+.178*j), (-.104+.49*s,1.451,-.063+.221*j), .063)
    ball(milk, -.104+.148*s, 1.694, .553, .112, .145, .133)
    ball(night, -.104+.148*s, 1.716, .617, .071)
    line(ink, (-.104+.064*s,1.731,.444), (-.104+.152*s,1.926,.559), .033)
    ball(brass, -.104+.152*s, 1.926, .559, .081)
# Hinged magnifying ring with a row of inspection LEDs.
rod(night, -1.781, 1.429, .641, .655, .214)
for a,b in [((-1.781,1.416,.641),(-2.041,2.343,.571)),
            ((-2.041,2.343,.571),(-1.284,2.277,.241))]:
    line(marine, a, b, .133)
    disc(brass, *b, .232, .168)
with frame(-.759, 2.219, .554, rx=.561, rz=.23):
    ring(ink, 0, 0, 0, 1.371, 1.388)
    ring(cream, 0, .052, 0, 1.303, .931)
    for i in range(9):
        a = TAU*i/9
        ball(butter, .605*sin(a), -.082, .605*cos(a), .086)
soft(ink, 1.714, 1.722, .203, .862, .791, 1.352)
soft(marine, 1.714, 1.752, .834, .744, .671, .189)
soft(ink, 1.714, 1.913, .949, .56, .196, .059)
for j in range(4):
    soft((mint, mint, honey, coral)[j], 1.501+j*.142, 1.913, .986, .057, .119, .046)
for t in sides:
    disc(fog, 1.714+t*.151, 1.619, .941, .253, .131)
    disc(honey if t == 1 else coral, 1.714+t*.151, 1.024, .162, .059)
rod(brass, 1.739, 2.344, .04, .137, .576)
rod(coral, 1.739, 2.321, .04, .487, .319)
for t in sides:
    rod(cream, 1.739, 2.334+t*.161, .04, .626, .071)
box(teal, 0, 2.453, -1.092, 3.761, 1.232, .083)
grille(0, 2.444, -1.136, 2.821, 5, .132)


def check_mesh(key, profile):
    """Verify the exported triangle soup once per shared profile."""
    from collections import Counter
    from mathutils.bvhtree import BVHTree
    points, normals, indices = (np.array(values).reshape(-1, 3) for values in profile)
    assert np.isfinite(points).all() and points.shape == normals.shape, key
    assert np.allclose(np.linalg.norm(normals, axis=1), 1, atol=1e-4), key
    assert indices.min() >= 0 and indices.max() < len(points), key
    # Join the positions, including vertices split at a normal discontinuity.
    coords, remap = np.unique(points, axis=0, return_inverse=True)
    faces = remap.reshape(-1)[indices]
    edges = Counter()
    for a, b, c in faces:
        edges.update([(a, b), (b, c), (c, a)])
    assert all(n == 1 and edges[b, a] == 1 for (a, b), n in edges.items()), (key, 'open edge')
    a, b, c = (coords[faces[:, i]] for i in range(3))
    cross = np.cross(b-a, c-a)
    assert np.linalg.norm(cross, axis=1).min() > 1e-11 and (a*cross).sum() > 0, key
    tris = faces.tolist()
    tree = BVHTree.FromPolygons(coords.tolist(), tris, all_triangles=True)
    for i, j in tree.overlap(tree):
        if i < j:
            assert not set(tris[i]).isdisjoint(tris[j]), (key, 'self-intersection', i, j)


def check_support(key, parts):
    """Flood from the floor through intersecting or embedded solid parts."""
    from mathutils.bvhtree import BVHTree
    trees, corners, bounds = [], [], []
    for points, faces in parts:
        trees.append(BVHTree.FromPolygons(points.tolist(), faces, all_triangles=True, epsilon=4e-6))
        corners.append(Vector(points[0]))
        bounds.append((points.min(axis=0), points.max(axis=0)))
    lo, hi = np.array(bounds).transpose(1, 0, 2)
    assert abs(lo[:, 1].min()) < 1e-7, (key, 'floor')
    near = np.all((lo[:, None] <= hi[None, :]+8e-6) & (hi[:, None]+8e-6 >= lo[None, :]), axis=2)

    def inside(i, j):
        point, normal, _, _ = trees[j].find_nearest(corners[i])
        return (corners[i]-point).dot(normal) <= 8e-6

    active = list(np.flatnonzero(lo[:, 1] < 1e-7))
    loose = set(range(len(parts))) - set(active)
    while active:
        i = active.pop()
        for j in list(loose):
            if near[i, j] and (inside(i, j) or inside(j, i) or trees[i].overlap(trees[j])):
                loose.remove(j)
                active.append(j)
    assert not loose, (key, 'detached parts', sorted(loose))


def share_spheres():
    """Let the Android compiler reuse the two compact UV sphere buffers.

    Blender varies face order and the final decimal of smooth normals between
    builds. Adopt the existing Kit ordering only for equivalent geometry.
    """
    cache = atelier.ROOT/'art'/'harbor.json'
    if not cache.is_file():
        return
    shared = json.loads(cache.read_text())['meshes']

    def signature(profile):
        p, n, t = (list(zip(*[iter(values)]*3)) for values in profile)
        faces = sorted(min((p[a], p[b], p[c]), (p[b], p[c], p[a]), (p[c], p[a], p[b]))
                       for a, b, c in t)
        return faces, [normal for _, normal in sorted(zip(p, n))]

    for name in ('egg', 'bead'):
        if name not in shared:
            continue
        faces, normals = signature(k.distance[name])
        other, existing = signature(shared[name])
        if faces == other and len(normals) == len(existing) and np.allclose(
                normals, existing, atol=2e-6, rtol=0):
            k.distance[name] = shared[name]


def export():
    # The transform records are also used by the editor. Measure both LODs,
    # keeping the entire silhouette inside the centered collision footprint.
    verify = '--check' in sys.argv

    def profiles(source):
        result = {}
        for name, data in source.items():
            if verify:
                check_mesh(name, data)
            result[name] = (np.array(data[0]).reshape(-1, 3), np.array(data[2]).reshape(-1, 3).tolist())
        return result

    share_spheres()
    dense = profiles(k.meshes)
    distance = {**dense, **profiles(k.distance)}
    for key, model in k.models.items():
        lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
        assert key.isalpha() and key.islower() and any(p[-1] for p in model['parts'])
        for layer in (dense, distance):
            parts = []
            for shape, _, x, y, z, w, h, d, rx, ry, rz, _ in model['parts']:
                points, faces = layer[shape]
                matrix = np.array(rotation(rx, ry, rz)) * [w, h, d]
                v = points @ matrix.T + [x, y, z]
                lo, hi = np.minimum(lo, v.min(axis=0)), np.maximum(hi, v.max(axis=0))
                if verify:
                    parts.append((v, faces))
            if verify:
                check_support(key, parts)
        assert abs(lo[1]) < 1e-7 and hi[1] < 10, (key, lo, hi)
        dims = (2*max(hi[0], -lo[0]), 2*max(hi[2], -lo[2]), hi[1])
        size = [ceil((val-1e-6)*100)/100 for val in dims]
        print('BOUNDS', key, len(model['parts']), size, lo.round(3), hi.round(3), flush=True)
        if key == 'welcome':
            assert size[:2] == [8, 3]
        assert model['spec'][1:4] == size, (key, 'update catalog dimensions', size)
    if verify:
        print('Verified', len(k.models), 'models at both resolutions', flush=True)
    # Kit.save also emits the shared profile cache. Leave existing kits and
    # their cache untouched even when run against a newer Blender version.
    root = atelier.ROOT
    with TemporaryDirectory(dir=root/'art') as stage:
        try:
            atelier.ROOT = Path(stage)
            k.save()
            for ext in ['.blend', '.json']:
                file = 'festival'+ext
                (atelier.ROOT/'art'/file).replace(root/'art'/file)
        finally:
            atelier.ROOT = root
    k.proofs(dim=480, samples=8)


if __name__ == '__main__':
    export()
