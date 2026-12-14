"""blender -b office/props.blend --python-exit-code 1 -P office/build-reactions.py"""
import base64
import json
import math
import tempfile
from pathlib import Path

import bpy

if not bpy.app.background or Path(bpy.data.filepath).name != 'props.blend':
    raise RuntimeError('Render in a background copy of props.blend')

scene = bpy.context.scene
camera = scene.camera
studio = bpy.data.collections.new('Clay reactions')
scene.collection.children.link(studio)
for obj in list(scene.objects):
    obj.hide_render = obj != camera

camera.data.type = 'ORTHO'
camera.data.ortho_scale = 2
camera.location = (0, -8, 0)
camera.rotation_euler = (math.pi / 2, 0, 0)
scene.render.resolution_percentage = 100
scene.render.resolution_x = scene.render.resolution_y = 128
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'WEBP'
scene.render.image_settings.quality = 94
scene.cycles.samples = 16
scene.cycles.use_denoising = True

for location, power, tint in [((-3,-4,5), 590, (1,.91,.81)),
                              ((4,-3,1), 265, (.78,.89,1)),
                              ((1,2,4), 500, (1,.84,.65))]:
    bpy.ops.object.light_add(type='AREA', location=location)
    light = bpy.context.object
    light.rotation_euler = (-light.location).to_track_quat('-Z','Y').to_euler()
    light.data.energy, light.data.size, light.data.color = power, 4, tint

def clay(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Roughness'].default_value = .39
    return mat

ink = bpy.data.materials['ink']
white = bpy.data.materials['white']
pink = clay('Berry', (.97,.084,.165))
peach = clay('Blush', (1,.29,.29))
gold = clay('Honey', (1,.48,.028))
lemon = clay('Lemon', (1,.74,.08))
mint = clay('Mint', (.09,.68,.42))
green = clay('Fern', (.24,.66,.075))
sky = clay('Lagoon', (.035,.53,.87))
lilac = clay('Wisteria', (.46,.29,.88))
plum = clay('Plum', (.21,.074,.33))

def finish(obj, mat):
    obj.data.materials.append(mat)
    studio.objects.link(obj)
    return obj

def bead(mat, x, z, rx, rz=None, depth=0, ry=None, tilt=0):
    bpy.ops.mesh.primitive_uv_sphere_add(location=(x,depth,z))
    obj = bpy.context.object
    obj.scale = (rx, ry or rx, rz or rx)
    obj.rotation_euler.y = tilt
    for face in obj.data.polygons:
        face.use_smooth = True
    return finish(obj, mat)

def stroke(mat, coords, width, depth):
    curve = bpy.data.curves.new('Stroke','CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth, curve.bevel_resolution = width, 4
    path = curve.splines.new('BEZIER')
    path.bezier_points.add(len(coords)-1)
    for pt,(x,z) in zip(path.bezier_points,coords):
        pt.co = (x,depth,z)
        pt.handle_left_type = pt.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new('Stroke', curve)
    finish(obj, mat)
    for x,z in (coords[0],coords[-1]):
        bead(mat,x,z,width,depth=depth)

def badge(mat, coords, bevel, depth=0):
    curve = bpy.data.curves.new('Charm','CURVE')
    curve.dimensions = '2D'
    curve.fill_mode = 'BOTH'
    curve.extrude, curve.bevel_depth, curve.bevel_resolution = .035, bevel, 6
    path = curve.splines.new('POLY')
    path.points.add(len(coords)-1)
    path.use_cyclic_u = True
    for pt,(x,z) in zip(path.points,coords):
        pt.co = (x,z,0,1)
    obj = bpy.data.objects.new('Charm',curve)
    obj.rotation_euler.x, obj.location.y = math.pi/2, depth
    finish(obj,mat)

def glint(x,z,r=.14,mat=gold):
    badge(mat, [(x+r*a,z+r*b) for a,b in [
        (0,1),(.25,.24),(.84,0),(.25,-.24),(0,-1),(-.25,-.24),(-.84,0),(-.25,.24)
    ]], .1*r, -.78)

def face(mood, depth=-.53, z=0):
    for side in (-1,1):
        x = side*.245
        bead(peach,side*.41,z-.12,.112,.064,depth+.052,.046)
        if mood in ('joy','sleep') or (mood=='wink' and side==-1):
            stroke(ink,[(x-.083,z+.04),(x,z+(-.015 if mood=='sleep' else .104)),
                        (x+.083,z+.04)],.04,depth-.044)
        else:
            bead(ink,x,z+.05,.069,.104,depth,.065)
            bead(white,x-.013,z+.096,.021,depth=depth-.063)
    if mood in ('joy','wink'):
        bead(ink,0,z-.122,.16,.145,depth-.046,.05)
        bead(pink,0,z-.192,.111,.069,depth-.085,.028)
    elif mood in ('sleep','curious'):
        bead(ink,0,z-.116,.061,.072,depth-.06)
    else:
        stroke(ink,[(-.112,z-.084),(0,z-.153),(.112,z-.084)],.031,depth-.064)

def monster(mood, color):
    for side in (-1,1):
        bead(gold,side*.434,.42,.146,.286,.06,.14,side*.42)
    bead(color,0,-.06,.768,.697,0,.61)
    face(mood,z=-.05)
    if mood=='curious':
        stroke(ink,[(.145,.24),(.23,.304),(.32,.324)],.035,-.51)
        bead(color,.24,-.53,.193,.177,-.46)
    if mood=='sleep':
        for x,z,r in [(.55,.56,.19),(.765,.78,.09)]:
            bead(sky,x,z,r,depth=-.26)
            bead(white,x-.29*r,z+.34*r,.21*r,depth=-.26-.92*r)
    if mood=='joy':
        for side in (-1,1):
            bead(sky,side*.756,-.166,.098,.178,-.24,.093,-side*.84)
    if mood=='happy':
        for side in (-1,1):
            bead(green,.14*side,.69,.108,.226,-.12,.115,side*1.05)

def prop(name, scale, x, z, pitch, yaw=0, roll=0):
    obj = scene.objects['prop_'+name]
    obj.location, obj.scale = (x,0,z), (scale,)*3
    obj.rotation_euler = (pitch,roll,yaw)
    for part in obj.children:
        part.hide_render = False

images = {}
def render(name):
    path = Path(folder)/(name+'.webp')
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    images[name] = 'data:image/webp;base64,' + base64.b64encode(path.read_bytes()).decode()
    for obj in list(studio.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    for obj in scene.objects:
        if obj.parent and obj.parent.name.startswith('prop_'):
            obj.hide_render = True

with tempfile.TemporaryDirectory() as folder:
    for key, model in [('coffee','coffeeMug'),('tea','teaCup')]:
        prop(model,3.7,-.17,-.52,.56,-.14)
        glint(.678,.64)
        render(key)
    prop('wateringCan',1.85,-.3,-.34,.29,1.3,.48)
    bead(sky,.78,-.29,.089,.148)
    render('watering')
    prop('book',2.88,.035,-.57,-.28,-.12,-.1)
    render('pages')
    prop('sketchbook',2.73,-.08,-.61,-.22,-.08,-.08)
    prop('pencil',2.45,.04,-.25,.24,0,.69)
    scene.objects['prop_pencil'].location.y = -.22
    render('drawing')
    prop('record',2.61,-.17,-.58,-.21,.16,.105)
    glint(.61,.59)
    render('album')
    for mood,color in [('curious',sky),('joy',gold),('happy',mint),('sleep',lilac),('wink',peach)]:
        monster(mood,color)
        render(mood)
    bead(lemon,0,.195,.612,.601,0,.59)
    bead(gold,0,-.277,.355,.227)
    for i in range(3):
        bead(ink if i==2 else plum,0,-.486-i*.124,.30-i*.047,.117)
    face('smile',-.534,.18)
    for side in (-1,1):
        for a in (0,.71):
            bead(gold,side*.803*math.cos(a),.16+.84*math.sin(a),.048,.118,tilt=side*(1.57-a))
    render('idea')
    badge(pink,[(0,-.6),(-.546,-.07),(-.656,.176),(-.562,.446),(-.33,.562),
                (-.16,.51),(0,.347),(.16,.51),(.33,.562),(.562,.446),(.656,.176),(.546,-.07)],.17)
    bead(white,-.421,.383,.061,.143,-.209,.032,.555)
    glint(.72,.567)
    glint(.6,-.438,.092)
    render('love')
    badge(gold,[(math.sin(i*math.pi/5)*r, math.cos(i*math.pi/5)*r)
                for i,r in enumerate([.746,.412]*5)],.135)
    face('smile',-.182,-.025)
    glint(.645,.591,.127,lemon)
    render('star')
    for i in range(8):
        a = math.pi*i/4
        bead(peach if i%2 else pink,.535*math.sin(a),.535*math.cos(a),.228,.33,tilt=a)
    bead(lemon,0,0,.436,depth=-.124)
    for x in (-.14,.14):
        bead(ink,x,.025,.046,.075,-.54)
    stroke(ink,[(-.066,-.086),(0,-.125),(.066,-.086)],.019,-.55)
    render('flower')
    stroke(bpy.data.materials['walnut'],[(0,-.49),(-.16,-.14),(.075,.28)],.089,0)
    for x,z,r,c in [(-.43,.139,.402,mint),(.45,.282,.386,green),(-.043,.527,.477,mint)]:
        bead(c,x,z,r,r*.644)
    bead(bpy.data.materials['pine'],0,-.527,.626,.27,0,.334)
    bead(gold,0,-.407,.645,.081,0,.36)
    glint(.658,.66)
    render('bonsai')
    stroke(plum,[(-.69,-.12),(-.57,.466),(0,.755),(.57,.466),(.69,-.12)],.092,0)
    bead(lilac,0,-.108,.684,.637,0,.60)
    face('joy',-.536,-.14)
    for s in (-1,1):
        bead(ink,.651*s,-.12,.211,.369,-.21)
        bead(gold,.773*s,-.102,.143,.294,-.28)
    render('music')
    for i in range(10):
        a = math.pi*i/5
        bead(gold,.766*math.sin(a),.766*math.cos(a),.086,.144,tilt=a)
    bead(lemon,0,0,.582)
    face('smile',-.515)
    render('sun')
    for s in (-1,1):
        bead(mint,s*.435,-.473,.44,.169,tilt=-s*.33)
    for i in (-2,2,-1,1,0):
        bead([peach,pink,lilac][abs(i)],.232*i,.118-.18*abs(i),.235,.604,abs(i)*.186,.26,i*.525)
    glint(.59,.565)
    glint(-.49,.692,.101)
    render('lotus')
    badge(gold,[(-.14,.747),(-.46,.603),(-.668,.32),(-.694,0),(-.51,-.33),
                (-.18,-.48),(.2,-.447),(.49,-.19),(.18,-.17),(-.15,.055),
                (-.266,.347)],.107)
    for x,z,r in [(-.22,-.476,.311),(.5,-.462,.344),(.14,-.304,.451)]:
        bead(sky,x,z,r,r*.831,-.412)
    glint(.424,.455,.269,lemon)
    glint(.73,.131,.112)
    render('dream')
    for i,mat in enumerate([pink,gold,mint,lilac]):
        r = .817-i*.154
        stroke(mat,[(r*math.cos(a*math.pi/8),r*math.sin(a*math.pi/8)-.28)
                    for a in range(9)],.091,0)
    for side in (-1,1):
        for x,z,r in [(.705,-.398,.229),(.387,-.415,.216),(.528,-.291,.241)]:
            bead(sky,side*x,z,r,depth=-.167)
    render('rainbow')
    for x,z,color,depth in [(-.369,.052,mint,0),(.37,-.168,lilac,-.3)]:
        bead(color,x,z,.516,.481,depth,.47)
        for side in (-1,1):
            bead(gold,x+side*.293,z+.377,.086,.2,depth,.09,side*.46)
            bead(ink,x+side*.169,z+.02,.049,.074,depth-.445)
        stroke(ink,[(x-.082,z-.061),(x,z-.118),(x+.082,z-.061)],.024,depth-.47)
    glint(.656,.562)
    render('team')

Path(__file__).with_name('reactions.js').write_text(
    '// Transparent clay renders from build-reactions.py\nexport const reactions = ' +
    json.dumps(images,indent=2) + ';\n')
