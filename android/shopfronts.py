"""Two rows of small businesses. Fronts face +Z, with a clear 12.4 unit lot."""
from math import cos, sin, pi, atan, hypot
from atelier import bpy

# Ceramic glazes, lacquer, brass, smoked glass and painted timber.
chalk = 0xFFF8DA
cream = 0xFFE7B1
sand = 0xE9BF87
gold = 0xE99C37
honey = 0xFFCE55
butter = 0xFFEE85
peach = 0xFFA277
tangerine = 0xF5793D
coral = 0xDA5143
terra = 0xAB4431
berry = 0x84374A
rose = 0xF68994
pink = 0xFFC3B5
lilac = 0xAA8DDC
iris = 0x6F589C
plum = 0x403262
ink = 0x1D303D
navy = 0x283D5D
denim = 0x375D87
sea = 0x268497
glass = 0x68BDD1
foam = 0xB7F6DD
mint = 0x61D6B2
aqua = 0x30AB9C
jade = 0x367862
pine = 0x18514C
leaf = 0x88B954
oak = 0xCD8253
wood = 0x8D503B
coffee = 0x603934
half = pi / 2
sides = (-1, 1)


def profiles(k):
    # Small battens and mosaic pieces share the same one-step chamfer, even
    # in close-up. Reserve the rounder, multi-resolution edges for hero forms.
    k.bevel('batten', .064, 1)
    k.bevel('stud', .112, 1, 12)

    # A low-cost rolled edge around small portholes and the tower flashings.
    k.lathe('rim24', [(.45, -.5), (.5, -.385), (.5, .385), (.45, .5)], segments=24)

    def plaque(key, points):
        """Extrude a counter-clockwise outline with a rolled edge on each face."""
        n = len(points)
        verts = [(x * scale, -z, y * scale) for z, scale in
                 [(-.5, .92), (-.36, 1), (.36, 1), (.5, .92)] for x, y in points]
        faces = [tuple(reversed(range(n))), tuple(range(n * 3, n * 4))]
        for j in range(3):
            for i in range(n):
                a = j * n + i
                b = j * n + (i + 1) % n
                faces.append((a, b, b + n, a + n))
        mesh = bpy.data.meshes.new(key)
        mesh.from_pydata(verts, [], faces)
        k._put(key, bpy.data.objects.new(key, mesh))

    plaque('pediment', [(-.5, -.5), (.5, -.5), (.011, .5), (-.011, .5)])
    plaque('fanlight', [(-.5, -.5), (.5, -.5)] +
           [(.5 * cos(i*pi/16), .15 + .35 * sin(i*pi/16)) for i in range(17)])
    plaque('longboard', [(.5 * cos(i*pi/14), .5 * sin(i*pi/14)) for i in range(28)])

    petals = []
    for i in range(20):
        a = i*pi/10
        r = .47+.087*cos(5*a)
        petals.append((r*sin(a), -r*cos(a)))
    plaque('rosette', petals)


def shops(k):
    profiles(k)
    box, soft, label = k.box, k.round, k.label

    def trim(*args, **kw):
        k.part('batten', *args, **kw)

    def disc(c, x, y, z, d, depth=.1, **kw):
        k.part('stud', c, x, y, z, d, depth, d, rx=half, **kw)

    def coin(c, x, y, z, d, depth):
        k.rod(c, x, y, z, d, depth, d, rx=half)

    def oval(c, x, y, z, w, h, d, tilt=0):
        k.part('longboard', c, x, y, z, w, h, d, rz=tilt)

    def arch(c, x, y, z, w, h, d):
        k.part('fanlight', c, x, y, z, w, h, d)

    # Common datum for the row. Leave 1.9 units for stalls, stairs and signs.
    face = 6.06

    def shell(name, c, h, plinth):
        k.start(name)
        box(c, 0, h/2, -.69, 10.5, h, 13.5)
        trim(plinth, 0, .34, -.69, 10.72, .68, 13.67)
        trim(cream, 0, .72, -.69, 10.73, .105, 13.71)

    def door(x, color, glazing=glass, width=2.24, h=4.16, paired=False):
        z = face
        trim(ink, x, h/2+.07, z+.08, width+(.227 if paired else .28), h+.14, .27)
        box(color, x, h/2+.12, z+.237, width, h, .155)
        trim(glazing, x, h*.652, z+.324, width-.39, h*.565, .122)
        trim(chalk, x-.14, h*.844, z+.397, width*.483, .133, .052, rz=.05)
        pull = -1 if paired and x > 0 else 1
        trim(gold, x+pull*width*.31, h*.409, z+.445, .11, .68, .189)
        if not paired:
            trim(sand, x, .118, z+.626, width+.63, .236, 1.34)
        elif x < 0:
            trim(sand, 0, .118, z+.626, width+.63-2*x, .236, 1.34)

    def window(x, y, w, h, color=pine, tint=glass, z=face, archway=False):
        frame = arch if archway else trim
        frame(color, x, y, z+.104, w, h, .276)
        frame(tint, x, y, z+.255, w-.31, h-.33, .147)
        trim(color, x, y+.129*h, z+.343, w-.13, .144, .113)
        trim(cream, x, y-h*.5, z+.199, w+.292, .181, .598)

    def side_windows(levels, frame, tint):
        for s in sides:
            for y in levels:
                for z in [-4.66, -.73, 3.21]:
                    trim(frame, s*5.255, y, z, .24, 2.82, 2.29)
                    trim(tint, s*5.376, y, z, .133, 2.51, 1.97)
                    trim(frame, s*5.458, y+.449, z, .084, .13, 2.08)

    def service_door(x, paint, frame):
        trim(frame, x, 2.22, -7.478, 2.692, 4.427, .351)
        trim(paint, x, 2.057, -7.662, 2.279, 4.008, .151)
        trim(ink, x, 2.962, -7.763, 1.749, 1.293, .095)
        trim(glass, x, 2.962, -7.829, 1.524, 1.067, .085)
        trim(honey, x-.784, 1.82, -7.816, .133, .621, .176)

    def back_window(x, y, w, h, frame, tint):
        trim(frame, x, y, -7.458, w, h, .283)
        trim(tint, x, y, -7.632, w-.293, h-.318, .132)
        trim(frame, x, y+.153*h, -7.728, w-.137, .141, .102)
        trim(cream, x, y-h*.5, -7.606, w+.213, .168, .512)

    def skylight(x, y, z, w, d, color, frame, count):
        # A short coaming with inset panes.
        trim(frame, x, y, z, w, .586, d)
        u = (w-.285)/count
        for j in range(count):
            trim(color, x+(j+.5-count/2)*u, y+.305, z, u-.16, .192, d-.429)

    def gable(y, h, wall, roof, edge):
        k.part('pediment', wall, 0, y+h*.49, -.69, 10.47, h, 13.5)
        slope = atan(h / 5.24)
        length = hypot(5.56, h*5.56/5.24)
        for s in sides:
            box(roof, s*2.793, y+h*.475, -.593, length+.028, .564, 14.23, rz=-s*slope)
            trim(edge, s*2.79, y+h*.468, 6.555, length+.038, .47, .239, rz=-s*slope)
        box(edge, 0, y+h, -.48, .523, .496, 14.28)

    def canopy(x, y, w, color, stripes=9, pitch=.38):
        for j in range(stripes):
            c = color if j % 2 == 0 else chalk
            u = w/stripes
            a = x+u*(j-(stripes-1)*.5)
            trim(c, a, y, 6.921, u+.012, .179, 1.874, rx=pitch)
            soft(c, a, y-.912*sin(pitch)-.159, 6.932+.911*cos(pitch), u+.004, .423, .213)

    # An arcade built like a pocket console. Two little cabinets flank the
    # doors. The rooftop takes its palette from the two sets of arcade keys.
    shell('arcade', 0x5261A0, 11.36, plum)
    box(iris, 0, 10.68, -.618, 10.934, .868, 13.99)
    box(mint, 0, 11.183, -.615, 11.045, .286, 14.04)
    box(plum, 0, 11.548, -.604, 11.246, .548, 14.15)
    for s in sides:
        for j in range(3):
            trim([rose, honey, mint][j], s*(4.12+.365*j), 7.726, 6.201, .254, 5.873, .292)
            trim([mint, honey, rose][j], s*5.293, 8.86+j*.423, -.753, .137, .238, 13.456)
        # The doorway and cabinets are recessed under a thick transom.
        door(1.082*s, iris, sea, 1.927, paired=True)
        x = 3.553*s
        trim(plum, x, 2.537, 6.164, 2.52, 4.738, .38)
        body = coral if s < 0 else aqua
        box(body, x, 1.955, 6.695, 1.947, 3.682, 1.084)
        trim(ink, x, 2.746, 7.254, 1.66, 1.449, .173)
        trim(gold if s < 0 else mint, x, 2.844, 7.353, .737, .432, .073)
        for j in sides:
            trim(ink, x+.144*j, 2.879, 7.402, .124, .142, .044)
        trim(plum, x, 1.924, 7.409, 2.089, .281, .747, rx=.186)
        trim(gold, x-.379, 2.199, 7.485, .075, .405, .087)
        disc(rose, x-.379, 2.433, 7.486, .267, .199)
        # The two cabinets share the four Neon Quartet keys, in game order.
        keys = [(0x922950, 0xFF7692), (0xA75D29, 0xFFD84E)] if s < 0 else [
            (0x256383, 0x67E3CF), (0x633DB7, 0xB8A2FF)]
        for j, (base, light) in enumerate(keys):
            u = x+.199+j*.378
            trim(base, u, 2.033, 7.607, .322, .149, .257, rx=.186)
            trim(light, u, 2.096, 7.629, .264, .112, .223, rx=.186)
        trim(plum, x, 1.181, 7.263, .517, .499, .169)
        trim(honey, x, 1.246, 7.356, .316, .068, .077)
    side_windows([2.974, 6.484], plum, 0x78C7CC)
    soft(plum, 0, 5.423, 6.799, 10.67, 1.998, 1.526)
    box(coral, 0, 5.445, 7.555, 10.097, 1.621, .274)
    label('ARCADE', chalk, 0, 5.469, 7.724, 7.595, 1.114, .154)
    for s in sides:
        trim(butter, 4.409*s, 5.465, 7.732, .499, .499, .149, rz=pi/4)
    # Turquoise face with a dark glass screen, dimples and soft keys.
    soft(plum, 0, 9.803, 5.547, 8.425, 6.106, 2.69)
    soft(mint, 0, 9.903, 6.514, 7.945, 5.672, 1.215)
    soft(ink, 0, 10.631, 7.087, 6.526, 3.164, .622)
    for s in sides:
        soft(foam, 1.294*s, 10.789, 7.423, .477, 1.052, .227)
        soft(rose, 2.03*s, 10.18, 7.435, .637, .289, .189)
    for x, tilt in [(-.346, -.311), (.346, .311)]:
        soft(foam, x, 10.139, 7.431, .84, .228, .209, rz=tilt)
    box(plum, -2.343, 8.087, 7.103, 1.44, .48, .376)
    box(plum, -2.343, 8.087, 7.126, .48, 1.448, .376)
    for j, c in enumerate([honey, coral]):
        coin(plum, 1.517+j*.96, 7.91+j*.37, 7.11, .963, .242)
        coin(c, 1.517+j*.96, 7.91+j*.37, 7.271, .791, .224)
    for j in range(2):
        trim(pine, -.332+j*.51, 7.847, 7.144, .336, .14, .139)
    for x in [-2.294, 2.357]:
        box(plum, x, 12.961, 5.586, 1.683, .517, 1.332)

    # A pair of photovoltaic panels and a capped air handler.
    for z in [-4.218, -.113]:
        skylight(-1.663, 11.941, z, 5.336, 3.74, denim, 0x354466, 4)
        trim(0x5881A5, -1.663, 12.362, z, 4.951, .058, .114)
    box(iris, 2.841, 12.138, -3.277, 2.878, .823, 3.666)
    for j in range(5):
        trim(plum, 2.841, 12.574, -4.259+j*.497, 1.986, .13, .233)
    service_door(-2.637, iris, plum)
    for x in [-2.637, 2.314]:
        back_window(x, 7.383, 3.723, 2.807, plum, 0x72AEC3)
    for i, h in enumerate([1.169, 1.949, 2.938, 1.691]):
        trim([mint, honey, rose, cream][i], .988+i*.812, 2.987, -7.539, .581, h, .248)

    # A vinyl shop with a giant turntable, a chrome tonearm and an equalizer
    # relief on the alley wall. Below it are the latest sleeves in wooden bins.
    shell('records', 0xFFAC57, 7.25, wood)
    box(pine, 0, 6.979, -.533, 11.094, 1.02, 13.944)
    trim(cream, 0, 7.316, -.541, 11.206, .156, 14.123)
    box(aqua, 0, 7.611, -.529, 11.365, .44, 14.231)
    door(-3.479, coral, 0x88D5C5, 2.153, 4.42)
    trim(pine, 1.233, 2.764, 6.116, 6.913, 3.883, .354)
    for x in [-.916, 1.241, 3.375]:
        trim(sea, x, 2.771, 6.336, 2.035, 3.47, .194)
        trim(foam, x-.31, 3.923, 6.448, .776, .186, .089, rz=.307)
    for x in [-.43, 2.966]:
        trim(wood, x, 1.048, 6.944, 3.198, 1.861, 1.259)
        trim(oak, x, 1.801, 7.563, 3.28, .343, .277)
        for i, c in enumerate([chalk, mint, coral] if x < 0 else [honey, chalk, lilac]):
            u = x+(i-1)*.977
            trim(c, u, 2.179, 7.151, .92, 1.047, .16, rx=-.254)
            disc(pine, u, 2.341, 7.202, .566, .122)
            disc([peach, honey, chalk, mint, coral, butter][i+(3 if x > 0 else 0)],
                 u, 2.341, 7.265, .207, .059)
    box(oak, 0, 5.517, 6.687, 10.93, 1.643, 1.636)
    box(pine, 0, 5.511, 7.507, 10.659, 1.513, .239)
    label('RECORDS', butter, 0, 5.541, 7.641, 8.341, 1.031, .149)
    for s in sides:
        for j, h in enumerate([.97, 2.056, 2.632, 1.471, 3.413, 2.127, 1.118, 1.718, 2.476, 1.345, .824]):
            trim(pine if j % 3 else terra, s*5.263, 3.655, -5.368+.937*j, .213, h, .498)
    soft(wood, 0, 8.051, 4.718, 9.06, 1.028, 3.017)
    coin(cream, -.709, 9.742, 4.956, 6.998, .984)
    coin(ink, -.709, 9.742, 5.444, 6.707, .515)
    for w in [5.966, 4.213]:
        k.part('hoop', 0x426078, -.709, 9.742, 5.691, w, .985, w, rx=half)
    coin(coral, -.709, 9.742, 5.741, 2.502, .148)
    coin(honey, -.709, 9.742, 5.846, .807, .194)
    disc(ink, -.709, 9.742, 5.966, .342, .16)
    coin(pine, 3.493, 8.92, 5.67, 1.572, 1.524)
    coin(honey, 3.493, 8.92, 6.534, 1.104, .279)
    k.line(chalk, (3.48, 8.92, 6.493), (3.082, 11.564, 6.493), .267)
    k.line(chalk, (3.082, 11.564, 6.493), (1.503, 11.877, 6.493), .267)
    box(peach, 1.475, 11.86, 6.5, .871, .515, .808, rz=-.197)

    skylight(0, 7.991, -1.523, 7.626, 5.693, 0x62C9BC, pine, 5)
    trim(pine, 0, 8.427, -1.523, 7.511, .161, .174)
    service_door(3.054, coral, pine)
    trim(wood, -1.868, 2.337, -7.511, 5.63, 4.581, .347)
    for j in range(8):
        trim(mint if j > 5 else jade, -1.868, .449+j*.531, -7.714, 5.022, .479, .191)
    trim(cream, -1.868, .863, -7.837, .756, .168, .14)

    # A deco movie palace. Shallow terracing keeps sky visible between roofs.
    shell('cinema', 0xC65B49, 12.374, berry)
    trim(berry, 0, 12.42, -.624, 11.018, .636, 13.964)
    trim(honey, 0, 12.826, -.622, 11.117, .198, 14.063)
    box(terra, 0, 13.178, -1.358, 8.547, 1.381, 10.441)
    for s in sides:
        x = 3.836*s
        for j in range(2):
            trim(cream, s*(4.889-.614*j), 8.983, 6.181, .34, 6.686-.644*j, .394)
        for y in [7.647, 10.712]:
            window(x, y, 1.754, 2.36, navy, 0x5898A7)
        # Two film posters. A moonlit beacon and a mountain sunset.
        trim(honey, 3.637*s, 2.382, 6.189, 2.636, 3.726, .304)
        trim(navy if s < 0 else pink, 3.637*s, 2.382, 6.354, 2.317, 3.406, .171)
        coin(butter if s < 0 else coral, 3.637*s-.202, 2.867, 6.474, 1.258, .145)
        x = 3.637*s
        if s < 0:
            # North Light, painted in layers on a little relief poster.
            trim(chalk, x+.213, 2.223, 6.545, .508, 1.362, .233)
            trim(coral, x+.213, 2.387, 6.666, .523, .301, .094)
            trim(berry, x+.213, 2.96, 6.566, .723, .174, .201)
            trim(honey, x+.213, 3.167, 6.566, .417, .296, .192)
            k.part('pediment', coral, x+.213, 3.451, 6.56, .707, .292, .223)
            trim(sea, x, 1.587, 6.607, 2.109, .467, .231)
            for j in sides:
                trim(foam, x+.405*j, 1.574+j*.062, 6.733, .663, .101, .069)
        else:
            for j in sides:
                k.part('pediment', sea if j < 0 else pine, x+.412*j, 1.842-.144*j, 6.534+.062*j,
                       1.431, 1.215-.431*j, .172)
            k.part('pediment', chalk, x-.412, 2.557, 6.578, .458, .515, .106)
            for u, y, a in [(.625, 3.49, .205), (.805, 3.126, .127)]:
                trim(cream, x+u, y, 6.449, a, a, .087, rz=pi/4)
        trim(cream, s*3.637, 1.047, 6.465, 1.609, .132, .126)
        door(s*1.045, berry, 0x367989, 1.83, 4.42, paired=True)
    side_windows([3.117, 8.325], berry, 0x579EAF)
    for j, w in enumerate([6.134, 4.994, 3.908]):
        box([berry, gold, coral][j], 0, 9.909+j*.698, 5.27+j*.327, w, 8.853+j*1.334, 3.044)
    for s in sides:
        trim(honey, s*1.578, 11.721, 7.474, .159, 9.811, .237)
    # Golden reel. Five perforations and two fine brass rims.
    coin(berry, 0, 15.281, 7.261, 4.805, .561)
    coin(honey, 0, 15.281, 7.588, 4.37, .28)
    for i in range(5):
        a = i*2*pi/5
        coin(berry, 1.241*sin(a), 15.281+1.241*cos(a), 7.758, 1.092, .136)
    disc(berry, 0, 15.281, 7.784, .561, .119)
    for j in range(3):
        trim(butter, 0, 8.106+1.541*j, 7.49, 1.127, 1.127, .259, rz=pi/4)
    box(berry, 0, 5.737, 6.824, 11.199, 2.86, 2.134)
    trim(cream, 0, 5.756, 7.798, 10.627, 1.847, .278)
    label('CINEMA', coral, 0, 5.753, 7.936, 8.489, 1.271, .117)
    for s in sides:
        trim(gold, 0, 5.756+s*1.133, 7.794, 10.982, .42, .197)
        for i in range(-8, 9):
            disc(butter, .623*i, 5.753+s*1.135, 7.914, .223, .117)

    # Projection booth with louvres over the two exhaust stacks.
    box(terra, 0, 14.268, -3.481, 6.77, 1.234, 3.261)
    for x in [-1.659, 1.659]:
        trim(berry, x, 14.939, -3.481, 2.826, .258, 2.211)
        for j in range(4):
            trim(oak, x, 15.094, -4.164+j*.468, 2.424, .144, .211)
        service_door(x, berry, gold)
        trim(cream, x, 4.578, -7.655, 2.779, .369, .465)
    for x in [-3.237, 0, 3.237]:
        back_window(x, 8.424, 2.469, 3.214, berry, 0x6098A7)
    trim(gold, 0, 11.074, -7.526, 10.236, .156, .256)

    # A gabled antiquarian bookshop with open timber shutters, folio crest
    # and weathered copper roof. Stacks of books show through the lower panes.
    shell('books', 0xF1CB83, 12.128, pine)
    gable(12.044, 4.116, sand, jade, pine)
    trim(pine, 0, 6.796, -.741, 10.938, .298, 13.727)
    box(terra, 3.756, 14.562, -3.896, 1.231, 3.902, 1.665)
    box(cream, 3.756, 16.479, -3.896, 1.39, .456, 1.862)
    side_windows([3.392, 9.286], wood, sea)
    for s in sides:
        x = 2.699*s
        window(x, 9.247, 2.644, 3.594, pine, glass, archway=True)
        trim(pine, x, 9.111, 6.421, .131, 3.134, .101)
        for j in sides:
            trim(jade, x+1.756*j, 9.075, 6.171, .736, 2.96, .333)
            for y in [8.011, 10.037]:
                trim(pine, x+1.756*j, y, 6.367, .684, .139, .111)
        for z in [-6, -3, 0, 3, 6]:
            trim(pine, s*2.853, 14.352, z, 7.168, .182, .177, rz=-s*.665)
        trim(coffee, x+1.177*s, 12.009, 6.179, .284, .623, .63)
        trim(wood, x, 1.904, 6.145, 3.593, 3.674, .484)
    # A bookworm tucked into one upstairs window. Two angled covers and
    # a pair of paws rest on the sill below the glazing bar.
    x = -2.699
    for s in sides:
        k.part('bead', honey, x+.527*s, 9.189, 6.505, .357, .714, .279, rz=-s*.596)
    k.part('bead', lilac, x, 8.605, 6.511, 1.691, 1.612, .654)
    k.part('bead', chalk, x, 8.727, 6.785, .922, .919, .283)
    k.part('rim24', plum, x+.048, 8.652, 6.916, .531, .114, .531, rx=half)
    disc(chalk, x-.065, 8.757, 6.978, .15, .058)
    for s in sides:
        disc(rose, x+s*.535, 8.467, 6.742, .188, .087)
        trim(chalk, x+s*.414, 7.944, 6.753, .817, .751, .25, rz=.17*s)
        trim(berry, x+s*.432, 7.872, 6.89, .893, .748, .087, rz=.17*s)
        trim(coral, x+s*.432, 7.895, 6.941, .799, .644, .055, rz=.17*s)
        k.part('bead', lilac, x+s*.829, 7.966, 6.944, .316, .392, .295, rz=-.332*s)
    trim(berry, x, 7.802, 6.901, .149, .675, .102)
    trim(gold, x, 7.949, 6.978, .172, .172, .067, rz=pi/4)
    door(0, pine, sea, 2.485, 4.277)
    for s in sides:
        x = s*3.24
        trim(pine, x, 2.305, 6.299, 3.435, 4.236, .561)
        for y in [1.204, 2.64]:
            trim(coffee, x, y, 6.559, 3.034, 1.361, .171)
            for i in range(6):
                h = [.916, 1.247, .836, 1.057, .758, 1.227][i]
                trim([rose, cream, jade, gold, coral, glass][(i+s*int(3*y))%6],
                     x-.97+i*.408, y-.616+h*.5, 6.725, .34, h, .276)
        trim(mint, x, 3.799, 6.558, 2.981, .676, .183)
    box(pine, 0, 5.326, 6.477, 10.723, 1.919, .999)
    label('BOOKS', cream, 0, 5.345, 7.02, 6.618, 1.178, .12)
    for s in sides:
        disc(honey, 4.531*s, 5.372, 7.006, .421, .196)
        trim(wood, 2.337*s, 13.68, 6.151, 5.962, .255, .303, rz=-s*.652)
        trim(coral, s*1.072, 12.897, 6.456, 2.359, 2.201, .484, rz=s*.218)
        trim(chalk, s*1.041, 12.919, 6.781, 2.061, 1.829, .295, rz=s*.218)
        for i in range(3):
            trim(oak, s*1.032, 12.522+.431*i, 6.964, 1.282, .099, .085, rz=s*.218)

    service_door(-2.987, jade, pine)
    for x in [-2.928, 2.928]:
        back_window(x, 9.379, 2.921, 3.323, pine, sea)
    back_window(1.762, 3.062, 4.549, 2.827, wood, 0x96D6C9)
    coin(pine, 0, 13.201, -7.396, 2.022, .518)
    coin(cream, 0, 13.201, -7.677, 1.54, .198)
    trim(pine, .159, 13.382, -7.804, .132, .657, .096, rz=-.676)
    trim(pine, -.162, 13.321, -7.816, .127, .506, .096, rz=.829)

    # Surf school. Weatherboards climb to a split butterfly roof. The paired
    # longboards on the deck mark the rental counter beside the front door.
    shell('surf', 0x55BBAA, 7.197, pine)
    for j in range(7):
        trim(0x48A195, 0, 1.171+j*.851, -.68, 10.569, .097, 13.542)
    for s in sides:
        trim(cream, s*5.026, 3.737, 6.082, .364, 7.24, .461)
        trim(pine, s*2.771, 7.732, -.638, 5.701, .713, 14.184, rz=.26*s)
        trim(chalk, s*2.77, 8.114, -.64, 5.72, .221, 14.216, rz=.26*s)
        for j in range(3):
            trim([peach, cream, coral][j], s*(1.288+1.581*j),
                 7.006, 6.137, .247, .832+j*.719, .41)
        for z in [-4.24, .47]:
            trim(cream, 5.263*s, 3.977, z, .319, 2.898, 3.786)
            trim(sea, 5.451*s, 3.977, z, .123, 2.526, 3.419)
            trim(chalk, 5.547*s, 3.977, z, .124, 2.739, .146)
    # Raised seams follow the slopes of the butterfly roof.
    for s in sides:
        for z in [-6.062, -3.216, -.371, 2.475, 5.322]:
            trim(sand, s*2.753, 8.245, z, 5.649, .129, .121, rz=.26*s)
    trim(pine, 0, 7.512, -.614, .284, .318, 14.218)
    service_door(3.176, peach, pine)
    for x in [-3.649, -.394]:
        trim(wood, x, 3.545, -7.556, .291, 5.107, .304)
    for j, c in enumerate([coral, cream, honey]):
        oval(c, -1.85, 2.172+1.425*j, -7.785, 5.709, 1.078, .277)
        trim(pine, -3.638+j*.291, 2.172+1.425*j, -7.932, .152, .791, .112, rz=-.192)
    # Rising sun over three curling bands.
    coin(cream, .387, 7.733, 5.806, 5.472, .842)
    coin(tangerine, .387, 7.733, 6.263, 5.063, .312)
    for j in range(3):
        soft([honey, peach, coral][j], .387, 8.544-j*.511, 6.447, 4.341+j*.242, .321, .161)
    for j in range(3):
        soft([foam, aqua, sea][j], .387, 7.171-j*.314, 6.458+.103*j, 6.422-j*.472, .341, .261)
    door(-1.78, 0xF69257, 0x387D8D, 1.992, 4.392)
    window(1.954, 2.653, 4.779, 3.466, pine, sea)
    for j in [-1, 1]:
        trim(cream, 1.954+j*.726, 2.629, 6.453, .147, 3.297, .123)
    # Tiny shoal painted across two panes of the rental window.
    for x, y, size, c in [(.456, 1.952, .96, peach), (1.977, 2.291, .787, honey)]:
        disc(c, x, y, 6.413, .571*size, .087)
        k.part('pediment', c, x+.34*size, y, 6.42, .491*size, .337*size, .084, rz=pi/2)
        disc(ink, x-.097*size, y+.043*size, 6.461, .111*size, .041)
        disc(foam, x-.377, y+.363, 6.387, .119, .071)
    for a, w in [(-3.652, 2.934), (3.591, 2.351)]:
        trim(wood, a, .136, 7.073, w, .27, 1.393)
        trim(wood, a, 1.08, 6.519, w, .223, 1.049)
    for j, x in enumerate([-4.196, -3.048, 3.528]):
        tilt = [.137, -.114, -.243][j]
        y = 2.95 if j == 0 else 2.541
        h = (y-.255)*2/cos(tilt)
        z = 6.869+.132*j
        oval([coral, honey, 0xE77E65][j], x, y, z, 1.342, h, .322, tilt)
        trim(chalk, x, y, z+.163, .173, h*.837, .078, rz=tilt)
        for t in [-1, 1]:
            trim(chalk, x-t*.31*sin(tilt), y+t*.31*cos(tilt), z+.185, 1.248, .205, .096, rz=tilt)
        disc(pine, x, y, z+.235, .311, .101)
    trim(pine, .104, 5.468, 6.301, 9.984, .59, .654)
    box(cream, .104, 5.468, 6.571, 7.071, 1.945, .811)
    label('SURF', pine, .133, 5.502, 7.008, 5.593, 1.223, .127)
    for s in sides:
        for j in range(3):
            trim([butter, cream, coral][j], .088+s*(3.766+j*.524), 5.483,
                 6.667, .34, 1.717-.374*j, .368, rz=-.192*s)

    # A cinnamon bakery with a hand-twisted pretzel, striped fabric valance,
    # dormer windows and loaves stacked in the shop windows.
    shell('bakery', 0xFFD79D, 10.262, terra)
    box(berry, 0, 10.552, -.674, 10.968, .684, 14.083)
    box(coral, 0, 11.739, -.731, 10.818, 2.791, 13.725)
    box(terra, 0, 13.132, -.741, 9.992, .446, 12.718)
    for x in [-3.447, 3.447]:
        window(x, 8.689, 2.067, 2.744, wood, 0x7EACC0, archway=True)
        trim(wood, x, 8.734, 6.407, .124, 2.483, .168)
        arch(cream, x*.844, 11.819, 6.097, 2.514, 2.391, 1.082)
        arch(berry, x*.844, 11.829, 6.631, 1.89, 1.901, .225)
        arch(0x8EAFB0, x*.844, 11.821, 6.759, 1.553, 1.594, .118)
        trim(cream, x*.844, 11.098, 6.858, 2.272, .217, .511)
    box(terra, 3.131, 13.856, -4.401, 1.39, 2.94, 1.634)
    box(cream, 3.131, 15.171, -4.401, 1.657, .615, 1.826)
    trim(wood, 3.131, 15.484, -4.401, 1.214, .088, 1.249)
    side_windows([3.028, 7.749], terra, 0x80B7BA)
    door(0, coral, 0x87BFBC)
    for s in sides:
        x = 3.187*s
        window(x, 2.404, 3.276, 3.056, wood, 0x367487)
        trim(oak, x, 2.259, 6.511, 3.181, .197, .397)
        for j in range(3):
            u = x+.924*(j-1)
            oval(sand, u, 1.658, 6.593, .774, 1.288, .424, -.36)
            for r in sides:
                trim(chalk, u+.061*r, 1.658+.147*r, 6.798, .442, .089, .097, rz=.261)
            k.part('stud', honey, u, 2.817, 6.593, .876, .468, .846, rx=half)
            trim(cream, u, 2.945, 6.811, .504, .101, .093, rz=.633)
    canopy(0, 4.63, 10.615, coral, 11)
    box(berry, 0, 6.044, 6.431, 9.481, 1.804, .873)
    label('BAKERY', chalk, 0, 6.061, 6.917, 7.429, 1.082, .133)
    coin(terra, 0, 9.026, 6.179, 4.839, .727)
    coin(berry, 0, 9.026, 6.519, 4.425, .293)
    pretzel(k, honey)
    for x, y, z, tilt in [(-1.58, 9.533, 7.196, .438), (.963, 9.923, 7.434, .907),
                          (-1.081, 8.149, 7.524, .282), (.672, 7.959, 7.519, -.331),
                          (.367, 9.321, 7.476, -.13), (-.958, 9.96, 7.108, -.208)]:
        trim(chalk, x, y, z, .217, .116, .154, rz=tilt)

    skylight(-1.296, 13.474, -1.202, 4.904, 4.071, 0x9CC6C1, wood, 3)
    service_door(2.859, coral, terra)
    back_window(-1.906, 3.223, 4.732, 2.709, wood, 0x8FB6B7)
    for x in [-2.946, 0, 2.946]:
        back_window(x, 7.832, 2.164, 2.994, terra, 0x8FB6B7)

    # Winter garden with clerestory, copper gutters and a climbing rose.
    shell('florist', 0x478677, 7.309, pine)
    for s in sides:
        for j in range(4):
            z = -5.443+j*3.087
            trim(0x92D4C9, s*5.236, 3.859, z, .177, 5.413, 2.805)
            trim(pine, s*5.339, 4.409, z, .101, .161, 2.812)
        trim(pine, 5.309*s, 7.142, -.614, .518, .432, 13.968)
        trim(gold, 5.311*s, 7.364, -.614, .549, .155, 14.063)
    gable(7.306, 3.184, 0x7FC6BC, 0x8DD6C5, pine)
    for s in sides:
        for z in [-7.528, -4.772, -1.996, .797, 3.572, 6.334]:
            trim(jade, 2.772*s, 9.212, z, 6.618, .173, .181, rz=-s*.546)
        trim(pine, 2.841*s, 9.149, -.593, .148, .241, 14.179)
        trim(pine, 1.382*s, 8.389, 6.198, .159, 2.712, .349)
        trim(pine, 3.248*s, 7.834, 6.198, .159, 1.262, .349)
    box(pine, 0, 10.474, -.437, .49, .527, 14.411)
    for z in [-7.175, 6.108]:
        k.rod(gold, 0, 10.992, z, .138, .691)
        k.ball(honey, 0, 11.298, z, .37)
    door(0, jade, 0xADDABE, 2.102, 4.686)
    for s in sides:
        x = 3.228*s
        arch(pine, x, 3.113, 6.149, 3.619, 5.198, .354)
        arch(0xA1E7CC, x, 3.163, 6.361, 3.16, 4.566, .204)
        trim(jade, x, 3.329, 6.522, .172, 4.619, .171)
        trim(jade, x, 3.969, 6.54, 3.211, .161, .117)
        # Two tiers of flower troughs with broad leaves and five-petal blooms.
        for j in range(2):
            y = .433+j*1.446
            z = 7.328-j*.417
            if j:
                trim(wood, x, y-.38, 6.68, 3.828, .207, 1.245)
            box(terra if s < 0 else oak, x, y, z, 3.823, .866, .885)
            trim(sand, x, y+.328, z, 3.987, .214, 1.013)
            for n in [-1, 0, 1]:
                u = x+1.139*n
                h = y+1.024+.133*cos(n*3+j*2+s)
                k.part('stud', leaf if n else jade, u+.229, h-.279, z, .651, .276, 1.155, rx=half, ry=.749)
                k.part('rosette', [rose, butter, pink, honey][(n+2*j+s)%4], u-.161, h, z+.155, .825, .825, .345)
                disc(coral, u-.161, h, z+.358, .322, .117)
    # A bumblebee decal just above the blooms.
    for dx in [-.115, .108]:
        k.part('bead', chalk, 4.037+dx, 3.697, 6.499, .233, .352, .156, rz=-dx*4.04)
    k.part('bead', honey, 4.037, 3.469, 6.534, .754, .504, .257)
    trim(coffee, 4.133, 3.469, 6.63, .122, .452, .092, rz=-.107)
    disc(coffee, 3.871, 3.516, 6.654, .116, .057)
    box(pine, 0, 5.991, 6.621, 9.681, 1.868, .821)
    label('BLOOMS', chalk, 0, 6.037, 7.092, 7.544, 1.044, .14)
    for j in range(5):
        a = j*2*pi/5
        oval(rose if j%2 else pink, .874*sin(a), 8.425+.874*cos(a), 6.832+j*.013, 1.362, 1.972, .616, -a)
    coin(honey, 0, 8.425, 7.228, 1.534, .421)

    service_door(0, jade, pine)
    for s in sides:
        for j in range(2):
            trim(0x94DBCA, s*(2.284+1.794*j), 3.867, -7.511, 1.593, 5.998, .192)
            trim(jade, s*(2.284+1.794*j), 4.443, -7.653, 1.807, .179, .143)
    trim(gold, 0, 7.193, -7.509, 10.751, .219, .529)
    trim(pine, 0, 8.436, -7.61, .222, 2.456, .274)

    # The inn has a pale, wind-swept tower, sheltered balconies, navy copper
    # roofs and a pennant on the belvedere above the eastern end of the quay.
    shell('inn', 0xF4B67E, 13.687, navy)
    trim(navy, 0, 5.986, -.714, 10.966, .48, 13.872)
    trim(chalk, 0, 6.308, -.714, 10.899, .219, 13.866)
    trim(navy, 0, 13.582, -.734, 11.106, .668, 14.143)
    trim(gold, 0, 13.913, -.734, 11.209, .23, 14.213)
    box(denim, 0, 14.247, -.653, 10.665, .594, 13.761)
    # The turret covers the nearest casements on one side.
    side_windows([8.226, 11.542], chalk, denim)
    for s in sides:
        for z in [-4.66, -.73]:
            trim(chalk, 5.229*s, 3.127, z, .301, 2.119, 2.296)
            trim(denim, 5.398*s, 3.127, z, .111, 1.817, 1.992)
    for y in [8.194, 11.749]:
        for x in [-3.56, -.61]:
            window(x, y, 2.184, 2.677, chalk, denim)
            trim(chalk, x, y, 6.428, .117, 2.671, .155)
        trim(chalk, -2.17, y-1.262, 6.821, 5.925, .276, 1.708)
        trim(navy, -2.17, y-.372, 7.568, 5.964, .231, .256)
        for i in range(-4, 5):
            trim(navy, -2.17+i*.672, y-.833, 7.539, .136, .892, .171)
    # A striped beach towel folded over the top balcony rail.
    box(coral, -3.571, 11.466, 7.594, 1.606, .266, .474)
    trim(coral, -3.571, 10.948, 7.799, 1.606, 1.124, .149)
    for j in range(2):
        trim(cream, -3.571, 10.569+j*.182, 7.884, 1.599, .093, .067)
    door(-2.072, navy, 0x64A3AA)
    for x in [-4.162, -.003]:
        arch(cream, x, 2.538, 6.21, 1.551, 3.32, .373)
        arch(denim, x, 2.538, 6.458, 1.192, 2.979, .185)
    box(navy, -2.125, 5.189, 6.813, 6.149, 1.545, 1.734)
    label('INN', honey, -2.086, 5.268, 7.707, 3.621, 1.021, .171)
    for s in sides:
        disc(chalk, -2.101+s*2.455, 5.274, 7.741, .419, .153)
    x, z = 2.844, 5.018
    k.rod(cream, x, 7.784, z, 4.704, 15.568)
    for y in [1.084, 5.947, 13.776, 15.162]:
        k.part('rim24', navy, x, y, z, 4.816, .492, 4.816)
        k.part('rim24', honey, x, y+.28, z, 4.869, .136, 4.869)
    for y in [3.617, 8.201, 11.574]:
        for c, p, d, w in [(navy, 7.314, 2.013, .656), (honey, 7.631, 1.669, .203), (sea, 7.753, 1.329, .119)]:
            k.part('rim24', c, x, y, p, d, w, d, rx=half)
        trim(foam, x-.223, y+.224, 7.827, .623, .147, .086, rz=.477)
    k.rod(navy, x, 15.544, z, 5.33, .448)
    k.rod(glass, x, 16.531, z, 4.048, 1.771)
    for i in range(8):
        a = i*pi/4
        trim(cream, x+2.032*cos(a), 16.523, z+2.032*sin(a), .291, 1.814, .288, ry=-a)
    k.part('rim24', gold, x, 17.444, z, 5.113, .281, 5.113)
    k.part('shade', navy, x, 18.423, z, 5.468, 2.001, 5.468)
    k.rod(honey, x, 19.774, z, .138, 2.326)
    trim(coral, x-.864, 20.341, z, 1.758, .904, .122)
    trim(chalk, x-1.375, 20.341, z, .182, .913, .157)

    # Quiet timber roof terrace and a pair of deck chairs facing the bay.
    trim(oak, -.028, 14.576, -1.923, 9.097, .194, 8.836)
    for s in sides:
        trim(navy, 4.473*s, 15.464, -1.923, .153, .177, 8.736)
        trim(navy, 0, 15.464, -1.923+s*4.273, 9.017, .173, .153)
        for j in range(5):
            trim(chalk, s*4.466, 15.033, -6.193+j*2.135, .136, .972, .132)
        for j in [-1, 0, 1]:
            trim(chalk, 2.214*j, 15.033, -1.923+s*4.273, .136, .972, .132)
        trim(chalk, s*1.944, 14.786, -1.32, 2.396, .303, 4.157)
        trim(chalk, s*1.944, 15.486, -3.864, 2.373, .291, 2.126, rx=.851)
        for j in sides:
            trim(coral, s*1.944+.602*j, 14.949, -1.32, .587, .092, 3.89)
            trim(coral, s*1.944+.602*j, 15.582, -3.737, .587, .106, 1.946, rx=.851)
    service_door(0, navy, chalk)
    for y in [3.047, 8.133, 11.623]:
        for s in sides:
            back_window(s*3.197, y, 2.593, 2.453, chalk, denim)


def pretzel(k, color):
    """Sweep a tapered strand of dough along a three-dimensional knot."""
    from mathutils import Vector
    knots = [Vector(p) for p in [
        (-1.158, -.937, .358), (-.541, -.558, .364), (.447, .729, .355),
        (1.029, .976, .192), (1.663, .513, .086), (1.495, -.505, .227),
        (.933, -1.014, .391), (0, -1.134, .054), (-.933, -1.014, -.391),
        (-1.495, -.505, -.227), (-1.663, .513, -.086), (-1.029, .976, -.192),
        (-.447, .729, -.355), (.541, -.558, -.364), (1.158, -.937, -.358)]]
    path = []
    points = [knots[0], *knots, knots[-1]]
    for a, b, c, d in zip(points, points[1:], points[2:], points[3:]):
        for j in range(4):
            t = j*.25
            path.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a))))
    path.append(knots[-1])
    n = 10
    verts, faces = [], []
    for j, center in enumerate(path):
        tangent = (path[min(len(path)-1, j+1)]-path[max(0, j-1)]).normalized()
        u = Vector((-tangent.y, tangent.x, 0)).normalized()
        v = tangent.cross(u)
        r = .321 if 0 < j < len(path)-1 else .223
        for i in range(n):
            a = i*2*pi/n
            x, y, z = center+r*(u*cos(a)+v*sin(a))
            # Keep the profile inside the unit cube for camera culling.
            verts.append((x*.25, -z*.25, y*.25))
            if j:
                p, q = (j-1)*n+i, (j-1)*n+(i+1)%n
                faces.append((p, q, q+n, p+n))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(verts)-n, len(verts))))
    mesh = bpy.data.meshes.new('pretzel')
    mesh.from_pydata(verts, [], faces)
    k._put('pretzel', bpy.data.objects.new('pretzel', mesh))
    k.part('pretzel', color, 0, 9.026, 7.026, 4, 4, 3.052)
