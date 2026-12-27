"""The two banks' gardens. All plants root at ground level; mature trees are 8 high.

Called by quay.py in background Blender. The entire planting plan reuses a small
set of closed clay profiles, including the leaves, so a grove can be instanced
in batches instead of allocating a mesh for every tree. The same part transforms
drive both the campus meshes in quay.json and the six close-up foliage profiles
in grove-closeup.json.
"""
import json
from math import asin, atan2, cos, pi, sin, tau

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from atelier import ROOT


def _profiles(k):
    """Turn a sequence of horizontal sections into a softly shaded solid.

    Author directly in the game's Y-up coordinates. The optional section
    function can bend the centre line or flute the outside at each height.
    """
    surfaces, closeup = {}, {}

    def sweep(sides, profile, section):
        vertices, faces = [], []
        previous = None
        for y, r in profile:
            # Concentrate vertices around the broadest part of the crown.
            count = sides(r) if callable(sides) else sides
            ring = []
            for i in range(count if r else 1):
                a = tau*i/count
                x, z = r*cos(a), -r*sin(a)
                ring.append(len(vertices))
                vertices.append(section(x,y,z,a) if section else (x,y,z))
            if previous is None:
                first = ring
            else:
                # Walk the two rings in angular order. When both advance
                # together this creates a quad. A pole is a stationary ring.
                m, n = len(previous), len(ring)
                i, j = int(m==1), int(n==1)
                while i<m or j<n:
                    a, b = previous[i%m], ring[j%n]
                    lower, upper = (2*i+1)*n, (2*j+1)*m
                    face = [a]
                    if lower <= upper:
                        i += 1
                        face.append(previous[i%m])
                    if upper <= lower:
                        j += 1
                        face.append(ring[j%n])
                    faces.append((*face,b))
            previous = ring
        if len(first)>1:
            faces.append(tuple(reversed(first)))
        if len(ring)>1:
            faces.append(tuple(ring))
        return vertices, faces

    def shape(name, sides, profile, section=None, detail=None):
        key = 'grove-'+name
        mesh = bpy.data.meshes.new(key)
        ob = bpy.data.objects.new(key, mesh)
        vertices, faces = sweep(sides, profile, section)
        mesh.from_pydata([(x,-z,y) for x,y,z in vertices], [], faces)
        k._put(key, ob)
        # The flower and fruit stems must touch the actual lobes, even after
        # the same crown has been stretched into a low, windswept pine.
        if name in ('cloud', 'spire'):
            surfaces[name] = BVHTree.FromPolygons(vertices, faces)
        if detail:
            # Keep the campus silhouette in quay.json. The same instances
            # use the denser sweep in the .blend and the close camera.
            k.distance[key] = k.meshes[key]
            mesh.clear_geometry()
            vertices, faces = sweep(*detail, section)
            mesh.from_pydata([(x,-z,y) for x,y,z in vertices], [], faces)
            k._put(key, ob)
            closeup[key] = k.meshes[key]

    def sphere(segments, height=.5):
        return [(-height,0)] + [(-height*cos(i*pi/segments),.5*sin(i*pi/segments))
                                 for i in range(1,segments)] + [(height,0)]

    def arc(a, b, c, d, steps):
        # Omit the endpoint so consecutive cubic arcs share one ring.
        knots = []
        for i in range(steps):
            t = i/steps
            s = 1-t
            knots.append(tuple(s**3*u+3*s*s*t*v+3*s*t*t*w+t**3*x
                               for u,v,w,x in zip(a,b,c,d)))
        return knots

    def cloud(x, y, z, a):
        f = 1 + (.034*sin(5*a+3*y) + .032*cos(3*a-1.7*y))*(1-3*y*y)
        return x*f+.074*y, y+.087*(x*x+z*z)*sin(4*a)+.068*x, z*f

    def spire(x, y, z, a):
        f = 1 + .054*sin(4*a+3*y)*(1-2.6*y*y)
        return x*f+.39*y*abs(y), y+.086*x, z*f

    def petals(x, y, z, a):
        # Scallop each petal in plan and press a valley between its neighbours.
        valley = (.5+.5*cos(5*a))**2
        f = 1.156-.447*valley
        return f*x, y+(x*x+z*z)*(.53-.846*valley), f*z

    def frond(x, y, z, a):
        # An arch with a folded centre and incised leaf margins. Rotate its
        # long (+Y) axis out from the stem like the ribs of an umbrella.
        t = y+.5
        if .25<t<.875:
            x *= 1-.284*cos(a)**2*(.5-.5*cos(t*16*pi))**1.67
        return x+.111*sin(pi*t), y, z*.136+1.841*t*t-1.474*t+.24*abs(x)+.079*x*sin(tau*t)

    def flare(x, y, z, a):
        # One flared base keeps the foot flush to a shared paving level.
        t = y+.5
        flute = 1 + (.051+.116*max(0,1-6*t))*cos(5*a+.26)
        return x*flute+.335*t-.095*sin(t*tau), y, z*flute

    shape('bole', 12, [(-.5,.585),(-.489,.587),(-.447,.422),(-.356,.336),
                       (-.132,.29),(.117,.25),(.354,.227),(.492,.18),(.5,.153)],flare)
    shape('bough', 8, [(-.5,.35),(-.425,.451),(.08,.385),(.45,.293),(.5,.247)],
          lambda x,y,z,a: (x+.131*cos(pi*y),y,z))
    shape('cloud', lambda r: max(7,round(42*r)), sphere(9), cloud,
          (lambda r: max(10,round(86*r)),sphere(19)))

    def taper(lo,hi):
        # Tangent arcs run from the low shoulder to the soft tip of a cypress.
        return (arc((-.519,0),(-.519,.341),(-.467,.518),(-.222,.503),lo)
                + arc((-.222,.503),(.023,.488),(.501,.186),(.501,0),hi) + [(.501,0)])

    shape('spire', lambda r:max(6,round(34*r)), taper(4,6), spire,
          (lambda r:max(10,round(70*r)),taper(7,12)))

    def blade(x,y,z,a):
        return x+.103*y, y, z+.89*y*y+.38*abs(x)

    shape('leaf', 7, [(-.5,.102),(-.264,.398),(.061,.5),(.33,.391),(.491,.151)],
          blade, (12,sphere(8)))
    shape('blossom', 20, [(-.45,0),(-.042,.437),(.31,.318),(.266,0)], petals,
          (lambda r: max(30,10*round(11*r)),
           [(-.45,0),(-.356,.236),(-.204,.381),(-.032,.431),
            (.176,.398),(.296,.319),(.332,.188),(.249,0)]))
    shape('bud', 9, sphere(5,.49), detail=(16,sphere(9)))

    def rib(n):
        return [(i/n-.5,.028+.465*sin(pi*i/n)**.79) for i in range(n)]+[(.5,0)]

    shape('frond', 8, rib(16), frond, (12,rib(48)))

    # Grove profiles live beside the shared primitive library. Other kit
    # exports can regenerate closeup.json without losing these shapes.
    path = ROOT/'art'/'grove-closeup.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(closeup,separators=(',',':'))+'\n')
    return surfaces


def grow(k):
    surfaces = _profiles(k)

    def part(shape, *args, **kw):
        k.part('grove-'+shape, *args, **kw)

    def stem(color, a, b, width):
        a, b = Vector(a), Vector(b)
        v = b-a
        # Boughs overlap the parent slightly to hide the cut at a fork.
        length = v.length+.32*width
        part('bough', color, *((a+b)*.5), width, length, width,
             rx=atan2(v.z,v.y), rz=asin(-v.x/v.length))

    def roots(color, end, width):
        x,h,z = end
        part('bole', color, 0,h*.5,0, width,h,width, ry=atan2(-z,x))

    def crown(c, x, y, z, w, h, d, shape='cloud'):
        # Turn adjacent lobes slightly so their flutes and highlights vary.
        turn = .337*sin(2.61*x - 1.95*z)
        part(shape, c, x,y,z, w,h,d, ry=turn)
        return shape, Vector((x,y,z)), Vector((w,h,d)), turn

    def surface(cluster, azimuth, elevation):
        shape, center, size, turn = cluster
        azimuth -= turn
        direction = Vector((sin(azimuth)*cos(elevation),sin(elevation),cos(azimuth)*cos(elevation)))
        point, face, _, _ = surfaces[shape].ray_cast(Vector((0,0,0)), direction)
        # Aim the ornament outwards even on a narrow, highly scaled crown.
        normal = Vector([a/b for a,b in zip(face,size)]).normalized()
        spin = Matrix.Rotation(turn,3,'Y')
        offset = Vector([a*b for a,b in zip(point,size)])
        return center+spin@offset, spin@direction.lerp(normal,.71).normalized()

    def flower(cluster, a, elevation, width, petals, eye):
        p, n = surface(cluster, a, elevation)
        frame = n.to_track_quat('Y','Z').to_matrix() @ Matrix.Rotation(1.22*a,3,'Y')
        rx,ry,rz = frame.to_euler('ZYX')
        part('blossom', petals, *(p+n*width*.041), width, width*.33, width, rx=rx, ry=ry, rz=rz)
        part('bud', eye, *(p+n*width*.168), width*.31, width*.19, width*.31, rx=rx, ry=ry, rz=rz)

    def tuft(cluster, a, elevation, length, colors, spread=.79, breadth=.58):
        p, n = surface(cluster, a, elevation)
        tangent = Vector((cos(a),0,-sin(a)))
        up = n.cross(tangent).normalized()
        # Lay the blades along the tangent plane, tucking each stalk into
        # the crown. Their fold follows the branch no matter its azimuth.
        for i,c in enumerate(colors):
            angle = spread*(2*i/(len(colors)-1)-1) + .26*sin(4*a)
            blade = length*(.84 if i==0 else 1)
            axis = (up*cos(angle)+tangent*sin(angle)+n*.371).normalized()
            side = axis.cross(n).normalized()
            frame = Matrix((side,axis,side.cross(axis))).transposed()
            rx,ry,rz = frame.to_euler('ZYX')
            part('leaf',c,*(p+axis*blade*.328-n*blade*.042),blade*breadth,blade,blade*.272,
                 rx=rx,ry=ry,rz=rz)

    # Wide parasol of cherry blossom, with coral shaded lower branches.
    k.start('cherry')
    bark = 0x784037
    roots(bark, (-.36,2.78,.014), 1.02)
    elbow = (-.36,2.63,0)
    stem(bark, elbow, (.49,4.72,-.14), .704)
    stem(bark, (-.29,2.89,0), (-1.91,3.68,.03), .528)
    stem(bark, (-1.89,3.677,.03), (-2.28,4.79,.12), .365)
    stem(bark, (-1.6,3.51,.024), (-1.95,4.42,-1.44), .304)
    stem(bark, (.037,3.41,-.044), (1.79,3.84,.22), .469)
    stem(bark, (1.755,3.83,.213), (2.24,5.15,.45), .337)
    stem(bark, (.257,4.16,-.08), (-.13,5.04,1.594), .326)
    stem(bark, (.438,4.55,-.108), (1.26,5.14,-1.558), .37)
    stem(bark, (-.414,2.64,0), (-.93,4.8,-.11), .362)
    boughs = [
        crown(0xd34e65,-1.64,5.188,-1.29, 3.293,2.214,3.05),
        crown(0xef6a75,1.05,5.587,-1.55, 3.951,2.563,3.246),
        crown(0xee748e,-2.327,5.213,.175, 3.373,2.344,3.109),
        crown(0xe45e78,2.13,5.352,.31, 3.315,2.422,3.24),
        crown(0xf77c89,-.211,5.733,1.22, 3.36,2.193,3.13),
        crown(0xff929a,-1.194,6.089,-.092, 3.618,2.888,3.724),
        crown(0xff9ea8,1.007,6.722,.031, 3.813,2.632,3.47),
    ]
    # Pair a few small buds with the open flowers, including the sunny
    # upper branches seen from the floor camera.
    for i, angle, elevation, scale in [(0,-2.55,.22,.62),(1,2.87,.51,.79),(2,-.47,.2,.68),
                                        (3,.55,.151,.85),(4,.03,.14,.76),(5,-.67,.59,.79),
                                        (6,.165,.682,.89),(6,1.194,.422,.604),
                                        (3,1.391,.207,.59),(5,-.304,.936,.478),(6,2.389,.692,.714)]:
        tint = 0xffeee2 if scale>.71 else 0xffd2bd
        flower(boughs[i],angle,elevation,scale,tint,0xff9d37)
    for i,a in [(2,-1.01),(3,.06),(4,.701),(5,-2.26)]:
        tuft(boughs[i],a,.276 if i<5 else .49,.681,(0xffad91,0xffc8a6))

    # Old citrus, with little orange clusters tucked under the broad leaves.
    k.start('citrus')
    bark = 0x874939
    roots(bark, (.259,3.21,-.071), .939)
    for end in [(-1.602,4.227,.37),(-.155,5.27,-.548),(1.519,4.19,-.158),(.36,4.85,1.23)]:
        stem(bark, (.208,2.815,-.055), end, .519)
    boughs = [
        crown(0x2a7455,-.16,5.286,-1.09, 3.747,3.046,3.252),
        crown(0x38875b,-1.47,5.152,.205, 3.042,2.691,3.194),
        crown(0x408e4b,1.394,5.037,-.096, 3.151,2.47,3.35),
        crown(0x60aa50,.132,5.586,1.252, 3.173,2.739,2.741),
        crown(0x77b64e,-.575,6.209,-.283, 3.845,3.693,3.784),
        crown(0x91c354,1.296,6.228,.277, 2.637,2.537,2.426),
    ]
    for j,(i,a,e) in enumerate([(0,2.75,.07),(0,3.23,.38),(1,-.96,.211),(1,-.32,-.11),
                                 (2,.96,-.195),(2,1.49,.47),(3,.4,-.287),(3,-.226,.234),
                                 (4,-.594,.742),(5,.331,.366),(5,2.481,.8)]):
        p,n = surface(boughs[i],a,e)
        r = .276+.064*sin(j*1.41)
        center = p+n*.48*r
        part('bud',0xff8b2b if j%2 else 0xffb32a,*center,2*r,1.889*r,2*r)
        tip = center+Vector((.281*r*cos(a),.939*r,-.281*r*sin(a)))
        part('leaf',0x28592f,*tip,r*.647,r*1.247,r*.324,rx=.122,ry=a,rz=-1.01)
    for i,a in [(1,-1.43),(2,.81),(3,-.322),(4,2.25),(4,-.9),(5,1.081)]:
        tuft(boughs[i],a,.471,.716,(0x91cb54,0xbedc65))

    # A salt wind has turned this pine into a staircase of green clouds.
    k.start('cloudpine')
    bark = 0x734738
    roots(bark, (-.511,2.147,.06), 1.129)
    trunk = [(-.496,2.069,.06),(.64,3.601,-.17),(.147,5.063,-.328),(.987,6.172,-.04),(.693,7.171,.18)]
    for a,b,w in zip(trunk,trunk[1:],[.734,.55,.416,.329]):
        stem(bark,a,b,w)
    for a, b, w in [((-.174,2.491,.01),(-1.98,2.837,.303),.401),
                    ((-1.93,2.838,.303),(-2.297,3.64,.463),.273),
                    ((.552,3.465,-.139),(2.188,4.039,.007),.422),
                    ((2.099,4.021,.006),(2.337,4.739,.213),.32),
                    ((.441,4.11,-.227),(.287,4.81,-1.792),.304),
                    ((.164,5.04,-.313),(-1.297,5.389,-.214),.372),
                    ((-1.227,5.398,-.227),(-1.49,5.926,-.111),.262),
                    ((.711,5.884,-.112),(.48,6.326,1.417),.265)]:
        stem(bark,a,b,w)
    for j,(x,y,z,w,d) in enumerate([(-2.174,3.667,.543,3.912,2.915),
                                     (.311,4.82,-1.784,3.67,2.71),
                                     (2.101,4.781,.19,3.68,2.712),
                                     (-1.493,6.135,-.189,3.568,2.863),
                                     (.425,6.354,1.391,2.765,2.042),
                                     (.752,7.101,.041,3.954,3.215)]):
        top = 0x65ad78 if j%2 else 0x7ebb6a
        crown(0x185852 if j%2 else 0x23725e,x,y,z,w,1.289,d)
        # Alternate the sunlit side so the pads do not repeat in lockstep.
        high = crown(0x3d9068 if j%2 else 0x489c6d,
                     x+.431*cos(2.33*j),y+.398,z-.197*sin(1.52*j),w*.704,.944,d*.78)
        if j in (0,2,4,5):
            angle = .442 if j==5 else -.281 if j==2 else -.681
            tuft(high,angle,.552,.704,(top,0x9aca7b),.72,.51)

    # Golden ginkgo. The flame-shaped masses climb a narrow trunk.
    k.start('ginkgo')
    bark = 0x794333
    roots(bark, (.03,3.66,.104), .875)
    stem(bark, (.033,3.483,.093),(-.191,5.661,-.104), .506)
    for x,y,z in [(-1.356,4.397,.45),(1.421,4.718,-.304),(.241,4.129,-1.169),(.373,5.083,1.201)]:
        stem(bark,(0,y-1.671,.087),(x*.793,y-.829,z*.793),.394)
        stem(bark,(x*.774,y-.866,z*.774),(x,y+.281,z),.306)
    boughs = [
        crown(0xe08031,.247,5.319,-1.182, 2.736,3.285,2.387,'spire'),
        crown(0xf39937,-1.255,5.101,.381, 2.39,2.882,2.118,'spire'),
        crown(0xe88e39,1.274,5.291,-.225, 2.221,3.068,2.368,'spire'),
        crown(0xffb73f,.253,5.663,1.198, 2.289,2.859,2.063,'spire'),
        crown(0xfbc94a,-.194,6.225,-.192, 3.29,3.661,2.976,'spire'),
    ]
    for i,a,e in [(0,-2.5,.01),(1,-.666,.24),(2,.697,.12),(3,-.35,.32),(4,-1.97,.263),(4,.511,.38)]:
        tuft(boughs[i],a,e,.852,(0xf9c437,0xffeb85,0xffdb61),.949,.63)

    # The palm has a ringed trunk and two tiers of individually folded fronds.
    k.start('palm')
    bark = 0xaf6640
    roots(bark, (-.321,1.521,.031), .91)
    points = [(-.305,1.371,.028),(-.471,2.511,.206),(-.408,3.678,.262),
              (-.095,4.715,.197),(.371,5.717,.081),(.623,6.687,-.017)]
    for j,(a,b) in enumerate(zip(points,points[1:])):
        stem(0xa66240 if j%2 else 0xc4844c,a,b,.72-.038*j)
    hub = Vector(points[-1])
    part('bud',0x78632f,*hub,1.074,1.139,1.081)
    for tier in range(2):
        count = 7-2*tier
        for j in range(count):
            a = j*tau/count+.21+.382*tier+.105*sin(j*3.481)
            length = (3.421 if not tier else 2.633)+.281*sin(j*1.73)
            color = ((0x187d59,0x289362,0x45a858),(0x70b948,0x8ec753,0x58aa54))[tier][j%3]
            origin = hub+Vector((0,tier*.161,0))
            center = origin+Vector((sin(a),0,cos(a)))*(.5*length)
            depth = 2.428+.62*tier+.313*sin(j*2.645)
            part('frond',color,*center,1.702-.245*tier,length,depth,rx=pi/2,rz=-a)
    for a in [-.183,1.453,3.693]:
        p = hub+Vector((.509*sin(a),-.567,.509*cos(a)))
        part('bud',0xe8922b,*p,.703,.831,.673)

    # Dark columnar cypress. Tighter profile for the alleys and narrow lots.
    k.start('cypress')
    bark = 0x78473b
    roots(bark, (-.11,3.412,.07), .819)
    stem(bark,(-.104,3.236,.069),(.05,5.129,.007),.537)
    for i,(x,y,z) in enumerate([(-.671,3.773,.238),(.63,4.091,-.392),(.247,4.378,.553),
                                (-.331,4.607,-.701),(.048,5.731,-.038)]):
        if i<4:
            stem(bark,(-.102,y-1.902,0),(x,y-.451,z),.31)
        frond = crown([0x236951,0x1c6757,0x36875d,0x338566,0x50a061][i],x,y,z,
                      1.847 if i==4 else 1.528,4.614 if i==4 else 3.22,1.704,'spire')
        angles = [(1.029,.222),(-.947,.398),(2.933,.22)] if i==4 else [(atan2(x,z),.175+.18*sin(i*2))]
        for a,e in angles:
            tuft(frond,a,e,.811,(0x60ac5f,0x87bd58),.471,.45)

    # Distant silhouettes share the same softly fluted profiles. No tiny
    # flowers or individual leaves are needed beyond the cottage roofs.
    k.start('faroak')
    part('bough',0x814c3e,0,2.422,0, .817,4.844,.817)
    crown(0x397e59,-1.163,4.807,.119, 4.383,4.419,4.61)
    crown(0x6eab5e,1.028,5.916,-.111, 4.112,4.159,4.791)
    k.start('farpine')
    part('bough',0x6e4538,0,2.21,0, .769,4.42,.769)
    crown(0x226959,-.218,4.241,0, 4.762,4.714,4.31,'spire')
    crown(0x47946b,-.146,6.027,0, 3.618,3.922,3.588,'spire')
    k.start('farpoplar')
    part('bough',0x875640,0,2.12,0, .627,4.24,.627)
    crown(0x618e4c,-.299,4.218,-.169, 2.922,5.345,3.074,'spire')
    crown(0x9fb94e,.537,5.657,.391, 2.063,4.711,2.07,'spire')

    # Blue flowers along the water, golden ones at the studio steps.
    k.start('hydrangea')
    low = crown(0x22685d,-.408,.5615,-.053,1.547,1.123,1.429)
    high = crown(0x41966d,.367,.702,.012,1.579,1.393,1.583)
    for cluster,a,e,w,c in [(low,-.311,.338,.54,0x9c9ff3),
                            (high,.564,.163,.492,0x867ae9),(high,.257,1.151,.451,0xabc7ff)]:
        flower(cluster,a,e,w,c,0xf2db93)
    tuft(low,-.84,.486,.394,(0x41966d,0xb3d96a))

    k.start('sunbush')
    tall = crown(0x84b943,-.361,.7115,.071,1.619,1.423,1.522)
    short = crown(0x43854a,.495,.4875,-.06,1.342,.975,1.426)
    for cluster,a,e,w,c in [(tall,-.453,.465,.612,0xffc646),
                            (tall,.476,.722,.413,0xffe37b),(short,.137,.391,.566,0xff8d3b)]:
        flower(cluster,a,e,w,c,0xc95824)
    tuft(short,.711,.661,.463,(0xbaca47,0x92c352))
