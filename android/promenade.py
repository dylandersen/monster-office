"""Street miniatures. Local +Z faces the customer, Y=0 is the pavement."""
from math import cos, sin, pi, tau, asin, atan2, dist
import bpy
import bmesh
from mathutils import Matrix, Vector

# The two neighborhoods share metalwork and timber but have different enamel.
ink = 0x22333C
pine = 0x174E50
brass = 0xD48D37
gold = 0xFFBD48
butter = 0xFFE38D
ivory = 0xFFF0CD
chalk = 0xFFFBEB
walnut = 0x71422F
chestnut = 0xA15836
oak = 0xCE8550
wafer = 0xF4AE63
cherry = 0xE04732
wine = 0x8B3025
berry = 0xEC4960
melon = 0xFF9194
petal = 0xFFD1CE
teal = 0x168881
lagoon = 0x58CDB4
mint = 0xACF0D6
glass = 0x4B9EAD
leaf = 0x599345

def _profile(k, key, points, faces):
    """Store a unit-cube mesh for camera culling and keep its authored pivot."""
    center = Vector([(min(axis)+max(axis))/2 for axis in zip(*points)])
    # Uniform normalization preserves both corner normals and soft highlights.
    span = max(max(axis)-min(axis) for axis in zip(*points))
    local = [(Vector(p)-center)/span for p in points]
    mesh = bpy.data.meshes.new(key)
    mesh.from_pydata([(x,-z,y) for x,y,z in local], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges), key
    bm.to_mesh(mesh)
    bm.free()
    k._put(key, bpy.data.objects.new(key, mesh))

    def place(c,x,y,z,w=1,h=None,d=None,rx=0,ry=0,rz=0):
        h = w if h is None else h
        d = w if d is None else d
        # Match Kit.part and the Android compiler's game-space XYZ order.
        rotation = Matrix.Rotation(rx,3,'X') @ Matrix.Rotation(ry,3,'Y') @ Matrix.Rotation(rz,3,'Z')
        dx,dy,dz = rotation @ Vector((center.x*w,center.y*h,center.z*d))
        return k.part(key,c,x+dx,y+dy,z+dz,w*span,h*span,d*span,rx,ry,rz)
    return place

def _profiles(k):
    # Small hardware is shared by the promenade models. Keep the dense common
    # profiles for the parts that define a silhouette on the phone.
    k.bevel('pier-slat', .09, 1)
    k.lathe('pier-pin', [(.40,-.5),(.5,-.445),(.5,.445),(.40,.5)], 8)
    k.lathe('pier-pip', [(.1,-.49),(.35,-.35),(.5,0),(.35,.35),(.1,.49)], 10)

    # A rounded wisp of steam. The ends taper under two tiny caps.
    points, faces = [], []
    steps, sides = 12, 8
    for i in range(steps+1):
        t = i / steps
        r = .095 * sin(pi*t)**.6 + .01
        for j in range(sides):
            a = tau*j/sides
            points.append((.115*sin(t*tau)+r*cos(a), t-.5, r*sin(a)))
            if i:
                u = i*sides+j
                v = i*sides+(j+1)%sides
                faces.append((u-sides,v-sides,v,u))
    faces.extend([range(sides),range(steps*sides,(steps+1)*sides)])
    steam = _profile(k,'pier-steam',points,faces)

    # A single stripe of the gelato cart's retractable canopy. The outer
    # scallop rolls down and back into a narrow stitched hem.
    points, faces = [], []
    profile = [(-1.95, .12),(-1.71,.28),(-.65,.37),(.43,.29),
               (1.40,.05),(1.94,-.28),(2.08,-.49),(2.08,-.70),
               (2.04,-.73),(1.99,-.70),(1.99,-.53),(1.86,-.36),
               (1.36,-.045),(.42,.19),(-.65,.27),(-1.68,.18),(-1.95,.02)]
    n = len(profile)
    for i in range(7):
        x = i/6-.5
        for j,(z,y) in enumerate(profile):
            dip = .235*cos(pi*x) if 7 <= j <= 9 else 0
            points.append((x,y-dip,z))
            if i:
                a,b = i*n+j,i*n+(j+1)%n
                faces.append((a-n,b-n,b,a))
    faces.extend([range(n),range(6*n,7*n)])
    scallop = _profile(k,'pier-scallop',points,faces)
    return steam, scallop

def _pin(k, c, a, b, width):
    span = dist(a,b)
    dx,dy,dz = (q-p for p,q in zip(a,b))
    k.part('pier-pin', c, *((p+q)/2 for p,q in zip(a,b)), width,span,width,
           rx=atan2(dz,dy), rz=asin(-dx/span))

def _espresso(k,steam):
    """An enamel coffee wagon with a cup-shaped roof sign."""
    k.start('espresso')
    bar, soft, disk = k.box, k.round, k.rod
    def mini(*a,**kw): k.part('pier-slat',*a,**kw)
    def dot(*a,**kw): k.part('pier-pip',*a,**kw)
    def trim(*a,**kw): k.part('pier-pin',*a,**kw)

    # Low two-tone chassis and four wheels on brass axles.
    soft(wine,0,.57,0,5.69,.52,3.28)
    soft(cherry,0,1.29,0,5.96,1.75,3.42)
    soft(gold,0,.72,0,6.015,.122,3.48)
    soft(ivory,0,1.90,0,6.02,.16,3.48)
    for s in (-1,1):
        for z in (-1.08,1.08):
            disk(ink,s*2.91,.564,z,1.128,.33,rz=pi/2)
            disk(ivory,s*3.083,.564,z,.814,.112,rz=pi/2)
            k.part('rivet',cherry,s*3.15,.564,z,.57,.091,.57,rz=pi/2)
            trim(gold,s*3.212,.564,z,.23,.11,rz=pi/2)
        for j in range(3):
            mini(wine,s*2.976,1.17+.169*j,0,.067,.076,.795)
    soft(walnut,0,2.098,0,6.42,.267,3.90)
    bar(oak,0,2.229,0,6.36,.113,3.86)
    soft(wine,0,1.318,1.726,4.86,1.123,.19)
    soft(ivory,0,1.319,1.832,4.69,.998,.145)
    k.label('ESPRESSO',wine,0,1.319,1.924,3.88,.624,.09)
    for s in (-1,1):
        dot(gold,2.18*s,1.33,1.929,.166)
        for j in range(3):
            mini(ivory,s*(2.49+j*.143),1.319,(1.567,1.501,1.394)[j],
                 .068,.685,.184,ry=s*(.417+.123*j))

    # Framed rear service doors and counter-height shelves.
    for s in (-1,1):
        soft(wine,s*1.27,1.31,-1.698,2.439,.963,.109)
        bar(cherry,s*1.27,1.31,-1.76,2.302,.855,.085)
        mini(brass,s*.341,1.422,-1.851,.472,.107,.124)
        for t in (-1,1):
            disk(walnut,2.78*s,3.157,1.486*t,.16,1.906)
            for y in (2.428,3.925):
                trim(brass,2.78*s,y,1.486*t,.243,.282)
        _pin(k,brass,(s*2.789,3.55,1.483),(s*2.212,4.081,1.483),.086)
    bar(chestnut,0,2.652,-1.569,5.56,.754,.147)
    mini(brass,0,3.047,-1.57,5.56,.086,.223)
    # Rolled red diner roof, gold piping and light bulbs under the eaves.
    soft(wine,0,4.109,0,6.55,.216,4.25)
    soft(butter,0,4.231,0,6.628,.118,4.306)
    soft(cherry,0,4.382,0,6.54,.286,4.246)
    for x in (-2.49,-1.661,-.832,0,.832,1.661,2.49):
        dot(butter,x,4.018,1.864,.198,.237,.198)
    for s in (-1,1):
        soft(wine,2.06*s,4.501,0,.179,.078,3.948)
    # Giant cappuccino with a heart in the foam.
    disk(brass,0,4.54,0,2.51,.145,1.653)
    disk(ivory,0,4.624,0,2.304,.138,1.587)
    k.part('funnel',chalk,-.084,5.042,0,1.946,.969,1.534)
    k.part('wheel',ivory,1.026,5.084,0,.994,.995,.778,rx=pi/2)
    disk(chestnut,-.084,5.536,0,1.685,.051,1.33)
    for s in (-1,1):
        k.ball(ivory,-.084+s*.152,5.565,.135,.388,.044,.733,ry=-s*.653)
        steam(butter,-.084+s*.311,5.88,-.076,1,.752 if s<0 else .612,1)

    # Enamel espresso machine, dial, portafilters and two small demitasses.
    soft(ink,-1.34,2.379,.047,2.006,.213,1.437)
    soft(pine,-1.34,2.871,-.31,1.96,1.116,.895)
    soft(lagoon,-1.34,3.193,.079,2.046,.635,1.12)
    bar(pine,-1.34,3.222,.626,1.755,.401,.085)
    disk(brass,-1.34,3.223,.701,.388,.115,rx=pi/2)
    disk(chalk,-1.34,3.223,.77,.29,.05,rx=pi/2)
    mini(walnut,-1.31,3.244,.798,.035,.166,.029,rz=-.42)
    for s in (-1,1):
        x=-1.34+s*.516
        dot(gold,x,3.22,.698,.148,.148,.092)
        trim(brass,x,2.853,.409,.309,.194)
        _pin(k,ink,(x,2.846,.42),(x+s*.25,2.847,.951),.104)
        k.part('funnel',ivory,x,2.576,.431,.357,.218,.357)
        trim(walnut,x,2.687,.431,.308,.018)
    _pin(k,brass,(-.417,3.02,.33),(-.133,2.524,.718),.086)
    # A tray of burnished, scored rolls, a sugar jar and takeaway cups.
    bar(ivory,1.442,2.374,.917,1.908,.206,1.196)
    for j in range(3):
        x=.844+j*.59
        dot(wafer,x,2.596,.919,.592,.411,.941)
        for n in (-1,0,1):
            mini(chestnut,x,2.794,.92+n*.192,.284,.047,.064,ry=-.329)
    trim(ivory,.301,2.602,-.555,.557,.674)
    trim(walnut,.301,2.94,-.555,.609,.105)
    dot(gold,.301,3.019,-.555,.142)
    for x in (1.367,1.837,2.307):
        k.part('funnel',ivory,x,2.585,-.522,.424,.609,.424)
        trim(chestnut,x,2.644,-.522,.421,.211)
        trim(pine,x,2.924,-.522,.479,.091)

def _waffle(k):
    # Two tapered reliefs cross like the ridges on a waffle cone. Each is
    # its own closed profile so neither mesh intersects itself.
    ridges = []
    for direction in (-1,1):
        points, faces = [], []
        for i in range(10):
            start = len(points)
            for j in range(9):
                t = .213 + j*.091
                y = t-.5
                a = tau*i/10 + direction*t*1.65
                r = .06 + .44*(y+.46)/.9
                for u,h in ((-.036,-.012),(0,.017),(.036,-.012)):
                    points.append(((r+h)*cos(a+u),y,(r+h)*sin(a+u)))
                if j:
                    for h in range(3):
                        v = start+3*j+h
                        w = start+3*j+(h+1)%3
                        faces.append((v-3,w-3,w,v))
            faces.extend([range(start,start+3),range(start+24,start+27)])
        ridges.append(_profile(k,'pier-waffle-'+('left' if direction < 0 else 'right'),points,faces))
    return ridges

def _gelato(k,scallop):
    """A terrazzo counter with a full-height double scoop and canvas awning."""
    waffle = _waffle(k)
    k.start('gelato')
    bar, soft, disk = k.box, k.round, k.rod
    def mini(*a,**kw): k.part('pier-slat',*a,**kw)
    def dot(*a,**kw): k.part('pier-pip',*a,**kw)
    def trim(*a,**kw): k.part('pier-pin',*a,**kw)

    soft(pine,0,.213,0,5.853,.426,3.424)
    soft(teal,0,.456,0,6.127,.372,3.704)
    soft(lagoon,0,1.206,0,6.16,1.569,3.756)
    soft(mint,0,1.809,0,6.228,.26,3.805)
    soft(chalk,0,1.995,0,6.591,.283,4.007)
    for s in (-1,1):
        for i in range(-3,4):
            mini(teal,s*3.072,1.19,i*.39,.067,.94,.124)
        soft(teal,1.326*s,1.169,-1.871,2.485,.931,.117)
        soft(mint,1.326*s,1.169,-1.938,2.311,.805,.084)
        mini(pine,.362*s,1.18,-2.003,.084,.42,.119)
    # Rounded confectionery sign and little diamond-shaped tiles.
    soft(teal,0,1.184,1.902,4.402,1.306,.141)
    soft(chalk,0,1.194,1.992,4.231,1.144,.117)
    k.label('GELATO',berry,0,1.191,2.061,3.571,.712,.099)
    for s in (-1,1):
        for j in range(3):
            mini(ivory if j!=1 else petal,2.498*s,.799+j*.391,1.76,
                 .267,.267,.125,ry=s*.381,rz=pi/4)
    # Two rear uprights, one at the corner, and a scalloped barrel awning.
    for x,z in ((-.764,-1.623),(2.855,-1.623),(2.855,1.575)):
        top = 4.474 if z < 0 else 4.02
        disk(chalk,x,(top+2.129)/2,z,.175,top-2.129)
        trim(brass,x,2.246,z,.271,.309)
    for x in (-.765,2.855):
        _pin(k,gold,(x,4.36,-1.647),(x,3.882,1.703),.116)
    _pin(k,teal,(-.84,3.882,1.699),(3.14,3.882,1.699),.175)
    for j in range(7):
        scallop(lagoon if not j%2 else chalk,-.614+j*.598,4.244,-.031,.598,1,1)

    # Oversized storefront cone in a socket. Two flavors, chocolate freckles,
    # candy sprinkles, a wafer stick and a cherry on top.
    x = -2.096
    disk(berry,x,2.219,0,1.393,.213)
    k.part('funnel',petal,x,2.443,0,.954,.441,.954)
    k.part('cone',wafer,x,3.158,0,1.877,2.172,1.877,rx=pi)
    for ridge in waffle:
        ridge(chestnut,x,3.158,0,1.877,2.172,1.877)
    disk(wafer,x,4.179,0,1.953,.216)
    k.ball(0x9FDF9B,x,4.522,0,1.969,1.608,1.91)
    k.ball(melon,x+.103,5.29,.011,1.642,1.445,1.618)
    for j in range(9):
        a = tau*j/9
        dot(0x9FDF9B,x+.856*cos(a),4.335+.072*sin(5*a),.849*sin(a),.406,.421,.414)
        dot(melon,x+.104+.603*cos(a),5.003+.059*sin(2*a),.597*sin(a),.451,.381,.434)
        dot(walnut,x+.945*cos(a+.22),4.661+.088*sin(4*a),.918*sin(a+.22),.131)
    for j in range(15):
        a = j*2.39996
        b = .016+j*.079
        mini((chalk,berry,teal,butter)[j%4],x+.103+.809*cos(a)*cos(b),5.29+.711*sin(b),
             .011+.804*sin(a)*cos(b),.092,.235,.091,rx=.568*cos(a),rz=.832*sin(2*a))
    _pin(k,wafer,(x-.468,5.123,-.28),(x-1.043,6.141,-.23),.254)
    for i in range(3):
        p = -.768-.102*i
        y = 5.659+.181*i
        _pin(k,chestnut,(x+p,y,-.25),(x+p-.028,y+.049,-.248),.267)
    k.ball(berry,x+.154,6.024,.038,.426,.391,.436)
    _pin(k,pine,(x+.179,6.169,.043),(x+.285,6.377,.027),.053)
    dot(leaf,x+.117,6.286,.037,.368,.141,.15,rz=-.29)

    # Chilled bins of fruit ice and a row of empty cones in a strawberry rack.
    soft(pine,1.055,2.288,.884,3.29,.331,1.469)
    bar(chalk,1.055,2.424,.884,3.296,.102,1.461)
    for j,flavor in enumerate((melon,butter,0xA2CF80,0xAB79A1)):
        u = -.102+j*.77
        mini(teal,u,2.488,.902,.712,.056,1.218)
        for t in (-1,1):
            dot(flavor,u,2.517,.903+t*.236,.652,.432,.705)
    bar(berry,.393,2.438,-.927,2.087,.196,.629)
    for t in (-1,1):
        trim(gold,.398+t*.888,2.247,-.918,.115,.28)
    for i in range(4):
        u = -.344+i*.49
        k.part('cone',wafer,u,2.738,-.917,.389,.848,.389,rx=pi)
        trim(oak,u,3.152,-.917,.391,.063)
    # Tiny menu board faces the queue.
    soft(ivory,2.159,2.822,-.866,1.002,1.423,.135,rx=-.12)
    bar(pine,2.159,2.839,-.8,.879,1.266,.083,rx=-.12)
    for i in range(3):
        y = 2.557+i*.281
        z = -.724-(y-2.84)*.12
        dot((butter,melon,mint)[i],1.933,y,z,.153,.153,.091)
        mini(chalk,2.271,y,z,.312,.064,.091,rx=-.12)

def _bike(k):
    """Low-step commuter with a wicker flower basket, facing right."""
    k.start('bike')
    def tube(a,b,c=cherry,w=.128): _pin(k,c,a,b,w)
    def pin(*a,**kw): k.part('pier-pin',*a,**kw)
    def dot(*a,**kw): k.part('pier-pip',*a,**kw)
    for x in (-1.32,1.32):
        k.part('ring',ink,x,.795,0,1.59,1.79,1.59,rx=pi/2)
        k.part('hoop',ivory,x,.795,0,1.32,1.323,1.32,rx=pi/2)
        for i in range(5):
            a = pi*i/5
            pin(brass,x,.795,0,.032,1.257,.032,rz=a)
        pin(ink,x,.795,0,.263,.429,rx=pi/2)
        pin(gold,x,.795,0,.164,.489,rx=pi/2)

    # Double down-tube, swept front fork and chain guard.
    pedal = (-.119,.667,0)
    tube((-.577,1.91,0),pedal)
    tube(pedal,(.944,1.731,0),w=.165)
    tube((-.397,1.398,0),(.053,1.245,0))
    tube((.015,1.232,0),(.901,1.883,0))
    tube((.776,2.235,0),(.957,1.73,0),w=.172)
    # Both forks straddle the tyres.
    pin(cherry,.957,1.73,0,.168,.464,rx=pi/2)
    pin(cherry,-.519,1.749,0,.169,.443,rx=pi/2)
    for s in (-1,1):
        tube((.957,1.73,.192*s),(1.328,.79,.192*s),w=.117)
        tube((-1.32,.795,.194*s),(-.519,1.749,.194*s),w=.101)
    tube((-1.32,.795,-.198),(-.12,.673,-.196))
    tube((-1.32,.795,.218),(-.12,.673,.218),ivory,.185)
    pin(pine,-.119,.667,.177,.448,.142,rx=pi/2)
    for s in (-1,1):
        tube((-.119,.667,s*.244),(-.119+.245*s,.667+.169*s,s*.244),brass,.062)
        pin(ink,-.119+.245*s,.667+.169*s,s*.346,.129,.255,rx=pi/2)
    tube((-.568,1.876,0),(-.65,2.119,0),brass)
    k.round(walnut,-.626,2.139,0,.752,.162,.44,rz=-.043)
    tube((.783,2.175,0),(.681,2.47,0),brass,.102)
    tube((.685,2.453,-.52),(.685,2.453,.52),brass,.085)
    for s in (-1,1):
        tube((.686,2.45,.5*s),(.359,2.497,.621*s),walnut,.136)
    tube((-.485,.71,-.198),(-.719,.022,-.553),pine,.075)
    tube((.931,1.704,0),(1.883,1.71,0),brass,.079)
    k.part('funnel',oak,1.508,2.039,0,1.016,.666,.92)
    k.part('rivet',wafer,1.508,2.314,0,1.059,.122,.97)
    pin(chestnut,1.508,2.369,0,.918,.042,.854)
    for i in range(7):
        a = tau*i/7
        dot(leaf,1.508+.28*cos(a),2.456,.254*sin(a),.228,.467,.208,rz=-.76*cos(a),rx=.76*sin(a))
    for x,y,z,c in ((1.277,2.607,.033,butter),(1.547,2.637,-.212,berry),(1.631,2.631,.151,ivory)):
        dot(c,x,y,z,.317,.327,.306)
        dot(gold,x,y+.062,z+.105,.138)
    pin(pine,1.823,1.707,0,.207,.394,rz=pi/2)
    pin(butter,2.024,1.71,0,.176,.089,rz=pi/2)

def _bench(k):
    k.start('bench')
    # Four hardwood seat boards and three raked back boards.
    for i in range(4):
        k.box((oak,0xDB9560)[i%2],0,1.082,-.468+i*.327,5.211,.175,.297)
    for i in range(3):
        y = 1.503+i*.343
        z = -.653-i*.068
        k.box((oak,0xDB9560)[i%2],0,y,z,5.192,.311,.152,rx=-.192)
        for s in (-1,1):
            k.part('pier-pin',brass,2.12*s,y,z+.086,.102,.059,rx=pi/2-.192)
    for x in (-2.12,2.12):
        k.part('pier-slat',pine,x,.908,0,.262,.217,1.51)
        for z in (-.476,.476):
            _pin(k,pine,(x,.931,z*.714),(x,.077,z*1.156),.194)
            k.part('pier-pin',pine,x,.078,z*1.156,.339,.156)
        _pin(k,pine,(x,.91,-.682),(x,2.292,-.967),.184)
        k.part('hoop',pine,x,1.362,-.094,.949,2.772,1.398,rz=pi/2)
        k.round(walnut,x,1.828,-.086,.249,.111,.87)
    k.part('pier-slat',pine,0,.671,-.329,4.19,.147,.153)
    k.part('pier-slat',brass,0,2.197,-.705,.799,.195,.055,rx=-.192)

def _lounger(k):
    # Folded over the crossbars at each end and soft through the middle.
    seam = [(2.584,-1.317),(2.611,-1.217),(2.565,-1.139),
            (1.362,-.558),(.934,-.249),(.752,.026),(.723,.237),
            (.767,.529),(.947,1.205),(.918,1.293),(.818,1.335),
            (.748,1.231),(.739,1.168),(.681,.517),(.64,.218),
            (.677,-.004),(.873,-.302),(1.286,-.609),(2.364,-1.279),(2.457,-1.374)]
    n = len(seam)
    points = [(x,y,z) for x in (-.5,.5) for y,z in seam]
    faces = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    faces.extend([range(n),range(n,2*n)])
    canvas = _profile(k,'pier-canvas',points,faces)
    k.start('lounger')
    for j in range(-4,5):
        canvas(ivory if j%2 else cherry,j*.223,0,0,.223,1,1)
    for x in (-1.075,1.075):
        _pin(k,oak,(x,2.534,-1.252),(x,.046,1.119),.164)
        _pin(k,oak,(x,.065,-1.099),(x,.866,1.249),.172)
        _pin(k,chestnut,(x,.072,-1.111),(x,1.851,-.611),.145)
        for y,z in ((.6,.596),(1.793,-.548),(.858,1.225),(2.518,-1.243)):
            k.part('pier-pin',brass,x,y,z,.198,.248,rz=pi/2)
    for y,z in ((2.51,-1.253),(.854,1.231),(.173,-1.064)):
        _pin(k,oak,(-1.075,y,z),(1.075,y,z),.131)
    k.round(pine,0,2.242,-.936,1.458,.419,.246,rx=-.433)
    for x in (-.541,.541):
        k.box(butter,x,2.245,-.927,.066,.428,.25,rx=-.433)

def _parasol(k):
    count = 8
    profile = [(.045,0),(1.029,-.168),(1.934,-.458),(2.54,-.757),
               (2.932,-1.136),(2.993,-1.223),(2.984,-1.315),
               (2.944,-1.362),(2.886,-1.309),(2.873,-1.212),
               (2.487,-.848),(1.871,-.551),(1.029,-.272),(.045,-.114)]
    n = len(profile)
    points, faces = [], []
    for i in range(9):
        a = (i/8-.5)*tau/count
        for j,(r,y) in enumerate(profile):
            d = sin(pi*i/8)
            if 6 <= j <= 8:
                y -= .374*d
            elif j in (2,3,4,9,10,11):
                y += .071*d
            points.append((r*sin(a),y,r*cos(a)))
            if i:
                u,v = i*n+j,i*n+(j+1)%n
                faces.append((u-n,v-n,v,u))
    faces.extend([range(n),range(8*n,9*n)])
    shade = _profile(k,'pier-shade',points,faces)
    k.start('parasol')
    k.rod(pine,0,.092,0,1.482,.184)
    k.part('funnel',teal,0,.326,0,1.147,.379,1.147,rx=pi)
    k.rod(oak,0,2.946,0,.177,5.846)
    for y in (.517,3.962,5.762):
        k.part('pier-pin',brass,0,y,0,.317,.246)
    for i in range(count):
        shade(ivory if i%2 else gold,0,5.762,0,1,ry=i*tau/count)
        a = (i+.5)*tau/count
        _pin(k,chestnut,(0,3.984,0),(1.87*sin(a),5.227,1.87*cos(a)),.065)
    k.ball(teal,0,5.942,0,.365)

def _scope(k):
    """A brass coin telescope pointing toward the harbor (+Z)."""
    k.start('scope')
    def pin(*a,**kw): k.part('pier-pin',*a,**kw)
    def slab(*a,**kw): k.part('pier-slat',*a,**kw)
    for c,y,w,h in [(pine,.126,1.461,.252),(brass,.284,1.224,.132),
                    (teal,.435,.854,.244),(pine,1.268,.483,1.629),
                    (brass,2.068,.672,.171),(teal,2.236,.971,.214)]:
        k.part('rivet',c,0,y,0,w,h,w)
    # Cast fork, pivot and two small grab handles.
    for s in (-1,1):
        slab(pine,s*.447,2.561,0,.197,.868,.461)
        pin(brass,s*.462,2.943,0,.473,.245,rz=pi/2)
        pin(gold,s*.594,2.943,0,.263,.138,rz=pi/2)
        _pin(k,pine,(s*.473,2.577,0),(s*.612,2.529,-.605),.096)
        _pin(k,oak,(s*.612,2.542,-.601),(s*.612,2.517,-.884),.138)
    k.round(teal,0,1.722,-.281,.523,.536,.243)
    slab(gold,0,1.748,-.403,.359,.243,.085)
    slab(ink,0,1.748,-.449,.256,.069,.052)
    a = .143
    for shape,c,t,w,h in (
            ('rivet',ink,-1.09,.41,.245), ('rivet',brass,-.893,.289,.354),
            ('funnel',gold,-.612,.584,.397), ('rod',pine,0,.719,1.007),
            ('rivet',brass,-.391,.794,.124), ('rivet',brass,.411,.801,.134),
            ('funnel',gold,.804,1.071,.753), ('rod',pine,1.174,1.132,.229),
            ('rod',brass,1.311,1.19,.147), ('rod',ink,1.389,.998,.057),
            ('rod',glass,1.425,.818,.065)):
        k.part(shape,c,0,2.943+t*sin(a),t*cos(a),w,h,w,rx=pi/2-a)
    k.part('pier-pip',mint,-.164,3.321,1.409,.404,.104,.101,rz=.648)
    k.part('pier-pip',ivory,.092,3.41,1.406,.103)

def _gull(k):
    k.start('gull')
    def dot(*a,**kw): k.part('pier-pip',*a,**kw)
    for s in (-1,1):
        dot(0xF79735,.132*s,.05145,.079,.223,.105,.326,ry=.245*s)
        k.part('pier-pin',brass,.133*s,.172,0,.079,.239)
    k.ball(0xFFF8DF,0,.479,-.058,.694,.571,1.053,rx=.134)
    k.ball(chalk,0,.799,.293,.595,.593,.588)
    for s in (-1,1):
        k.ball(ink,.167*s,.866,.519,.088,.116,.099)
        k.ball(0xB8CCDA,.286*s,.512,-.152,.217,.38,.797,rx=.141)
        dot(ink,.222*s,.572,-.533,.184,.128,.423,rx=.235)
    k.ball(0xFFAD39,0,.755,.646,.243,.167,.326,rx=.098)

def _arc(k,key,radius,tube,angle,steps,sides):
    points,faces = [],[]
    for i in range(steps+1):
        a = angle*(i/steps-.5)
        for j in range(sides):
            b = tau*j/sides
            r = radius+tube*cos(b)
            points.append((r*sin(a),r*cos(a),tube*sin(b)))
            if i:
                u = i*sides+j
                v = i*sides+(j+1)%sides
                faces.append((u-sides,v-sides,v,u))
    faces.extend([range(sides),range(steps*sides,(steps+1)*sides)])
    return _profile(k,key,points,faces)

def _buoyrack(k):
    binding = _arc(k,'pier-binding',.38,.13,pi*.151,7,12)
    k.start('buoyrack')
    # Salt-worn post, cap and two pegs for the floating rope.
    k.box(walnut,0,.124,0,1.838,.248,1.021)
    k.box(oak,0,1.584,-.214,.587,2.901,.401)
    k.box(chestnut,0,3.01,-.226,.797,.179,.631)
    k.box(chestnut,0,2.598,-.204,1.781,.293,.357)
    for x in (-.626,.626):
        k.rod(brass,x,2.61,.056,.151,.465,rx=pi/2)
    k.part('hoop',ivory,0,1.881,.103,2.119,1.582,2.12,rx=pi/2)
    k.part('wheel',0xF3562C,0,1.884,.16,1.782,1.795,1.782,rx=pi/2)
    for j in range(4):
        a = j*pi/2+pi/4
        binding(chalk,0,1.884,.16,1.782,rz=a)
        k.part('pier-pin',ivory,.921*sin(a),1.884+.921*cos(a),.123,.081,.307,rz=-a)
    for j in range(3):
        k.part('ring',wafer,0,.407+j*.119,-.214,.889,.991,.632)

def _pixelbot(k):
    """The studio's welcome statue. Its face and joints are clay inlays."""
    arc = _arc(k,'pier-arc',.5,.049,pi,20,8)
    k.start('pixelbot')
    def dot(*a,**kw): k.part('pier-pip',*a,**kw)
    def pin(*a,**kw): k.part('pier-pin',*a,**kw)
    def slab(*a,**kw): k.part('pier-slat',*a,**kw)
    # Game controller plinth.
    k.round(pine,0,.253,0,2.541,.506,1.781)
    k.round(gold,0,.421,0,2.565,.123,1.794)
    for w,h in ((.396,.121),(.123,.357)):
        slab(ivory,-.684,.214,.903,w,h,.061 if w>h else .072)
    for i,c in enumerate((lagoon,berry)):
        pin(c,.461+i*.294,.179+i*.082,.906,.188,.076,rx=pi/2)
    center = -.124
    for s in (-1,1):
        x = center+s*.319
        pin(pine,x,.908,0,.252,.506)
        k.round(cherry,x,.676,.109,.544,.372,.731,ry=s*.159)
        k.round(ivory,x,.548,.124,.564,.145,.746,ry=s*.159)
    k.round(teal,center,1.421,0,1.051,.861,.764)
    k.round(ivory,center,1.479,.303,.957,.663,.266)
    pin(brass,center,1.49,.459,.369,.097,rx=pi/2)
    pin(cherry,center,1.49,.515,.249,.062,rx=pi/2)
    # One arm at rest, the other raised with a mitten in front of the ear.
    _pin(k,pine,(-.58,1.654,0),(-.992,1.243,.141),.239)
    dot(teal,-.751,1.548,.057,.392)
    k.ball(gold,-1.023,1.128,.158,.451)
    _pin(k,pine,(.293,1.584,0),(.842,1.405,.266),.237)
    dot(teal,.514,1.534,.096,.394)
    dot(brass,.823,1.437,.269,.354)
    _pin(k,teal,(.825,1.413,.288),(1.057,2.01,.594),.243)
    k.round(gold,1.068,2.161,.69,.412,.536,.313,rz=-.121)
    dot(gold,.882,2.151,.761,.203,.311,.182,rz=.489)
    for j in range(3):
        dot(gold,.959+j*.136,2.372+.058*(j==1),.701,.159,.284,.242)
    # CRT case, little illuminated face and the earpads.
    k.round(0xF9BE50,center,2.411,-.081,1.622,1.31,.91)
    k.round(ivory,center,2.408,.121,1.684,1.332,.958)
    k.round(ink,center,2.398,.495,1.461,1.087,.369)
    for s in (-1,1):
        k.round(mint,center+s*.336,2.503,.683,.145,.273,.09)
        dot(melon,center+s*.486,2.292,.674,.183,.097,.056)
        k.part('rivet',pine,center+s*.877,2.396,0,.844,.236,.844,rz=pi/2)
        k.part('rivet',cherry,center+s*1.022,2.396,0,.759,.243,.759,rz=pi/2)
        k.part('rivet',gold,center+s*1.151,2.396,0,.384,.105,.384,rz=pi/2)
    arc(mint,center,2.334,.695,.412,.314,.693,rz=pi)
    arc(pine,center,2.41,0,1.949,1.862,3.16)
    # Cooling slots and radio antenna on the back of the monitor.
    for j in (-1,0,1):
        slab(walnut,center,2.417+j*.148,-.541,.799,.077,.054)
    _pin(k,brass,(center,2.981,-.357),(center-.331,3.524,-.419),.086)
    k.ball(cherry,center-.331,3.524,-.419,.306)

def promenade(k):
    steam, scallop = _profiles(k)
    _espresso(k,steam)
    _gelato(k,scallop)
    _bike(k)
    _bench(k)
    _lounger(k)
    _parasol(k)
    _scope(k)
    _gull(k)
    _buoyrack(k)
    _pixelbot(k)
