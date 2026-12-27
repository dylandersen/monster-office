"""Headless Blender kit. Instances use the game's Y-up axes, in office units."""
import bpy, bmesh, json, math, base64, struct
from pathlib import Path
from mathutils import Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
root=Path(__file__).parent
meshes={}
parts={}
def primitive(name,kind):
    if kind=='box':
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob=bpy.context.object
        mod=ob.modifiers.new("Rolled edges","BEVEL")
        mod.width=.085
        mod.segments=3
        bpy.ops.object.modifier_apply(modifier=mod.name)
    elif kind=='ring':
        bpy.ops.mesh.primitive_torus_add(major_radius=.396,minor_radius=.104,major_segments=32,minor_segments=10)
    elif kind=='ball':
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=12,radius=.5)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=36,radius=.5,depth=1)
        ob=bpy.context.object
        mod=ob.modifiers.new("Lip","BEVEL")
        mod.width=.053
        mod.segments=3
        bpy.ops.object.modifier_apply(modifier=mod.name)
    obj=bpy.context.object
    obj.name=name
    mesh=obj.data
    mesh.calc_loop_triangles()
    pts=[round(c*20000) for v in mesh.vertices for c in (v.co.x,v.co.z,-v.co.y)]
    idx=[i for t in mesh.loop_triangles for i in t.vertices]
    def encode(a):return base64.b64encode(struct.pack('<%dh'%len(a),*a)).decode()
    meshes[name]=[encode(pts),encode(idx)]
    for poly in mesh.polygons:poly.use_smooth=True
    bpy.context.scene.collection.objects.unlink(obj)
    return obj
templates={s:primitive(s,s) for s in ('box','ring','ball','drum')}
materials={}
def start(name):
    global group
    group=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    parts[name]=[]
def add(kind,c,x,y,z,w,h=None,d=None,rx=0,ry=0,rz=0):
    h=h or w
    d=d or w
    parts[group.name].append([kind,int(c,16),*[round(q,4) for q in (x,y,z,w,h,d,rx,ry,rz)]])
    ob=templates[kind].copy()
    group.objects.link(ob)
    ob.location=x,-z,y
    ob.scale=w,d,h
    ob.rotation_euler=Euler((rx,-rz,ry),'XZY')
    if c not in materials:
        m=bpy.data.materials.new(c)
        m.diffuse_color=[(int(c[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
        materials[c]=m
    if not ob.data.materials:ob.data.materials.append(materials[c])
    ob.material_slots[0].link='OBJECT'
    ob.material_slots[0].material=materials[c]
def box(*a,**kw):add('box',*a,**kw)
def ball(*a,**kw):add('ball',*a,**kw)
def drum(*a,**kw):add('drum',*a,**kw)
def ring(*a,**kw):add('ring',*a,**kw)
pine='174849'; mint='87c6ac'; cream='fff0cc'; red='db624c'; gold='e6a748'; ink='303841'; brown='75432f'; pink='f3a2ae'; white='fff8ea'
pi=math.pi
start('patisserie')
# A striped awning, scalloped valance, pastry trays and gilded pastry case.
box(pine,0,1,0,9.8,2,3.8)
box(gold,0,.23,0,9.9,.11,3.9)
for i in range(-13,14):
    box('327268',i*.345,1,1.91,.16,1.27,.082)
box(cream,0,2,0,10.1,.31,4)
for s in (-1,1):
    drum(gold,s*4.6,3.65,-1.56,.19,5.6)
    ball(gold,s*4.6,6.51,-1.56,.39)
for i in range(-6,7):
    c=cream if i%2 else red
    box(c,.804*i,5.77,0,.817,.24,4.4,rx=.23)
    ball(c,.804*i,5.21,2.09,.842,.86,.28)
    box(c,.804*i,5.37,2.09,.8,.44,.26)
for x in (-3,0,3):
    box(brown,x,2.22,.34,2.62,.21,2.55)
    box(white,x,2.34,.34,2.48,.1,2.39)
    for s in (-1,1):
        for z in (-.18,.9):
            a=x+s*.58
            if x==0:
                ring('da8747',a,2.57,z,.953,.94,.95)
                ring(pink if s<0 else brown,a,2.69,z,.91,.71,.91)
                for k in range(7):
                    ball([cream,red,mint][k%3],a+.34*math.sin(k),2.76,z+.34*math.cos(k),.1,.07,.076)
            elif x<0:
                for j in range(-2,3):
                    ball('dd954c' if j%2 else 'f2b760',a+j*.171,2.56,z+j*j*.067,.36,.51-.055*abs(j),.69-.08*abs(j),ry=j*.22)
            else:
                drum(red,a,2.56,z,.82,.45,.82)
                for k in range(5):ball(white,a+.21*math.sin(k*1.257),2.86,z+.21*math.cos(k*1.257),.38,.35,.38)
                ball(red,a,3.06,z,.27)
for s in (-1,1):
    for z in (-1.35,1.67):drum(gold,s*4.32,3,z,.073,1.67)
box(mint,0,3.89,.16,8.86,.085,3.26)
# Oversized porcelain coffee cup and three coffee beans.
drum(gold,0,6.35,-.5,3.45,.16)
drum(cream,0,6.98,-.5,2.36,1.34)
ring(cream,1.13,7,-.5,1.29,1,1.13,rx=pi/2)
drum(brown,0,7.655,-.5,2,.05)
for j in (-1,0,1):
    ball(brown,j*.55,7,.65,.33,.56,.11,rz=-.35)
start('lift')
box(pine,0,-.35,0,5.24,.7,5)
box(pine,0,2.61,-2.37,5.11,5.42,.27)
box('efae66',0,2.61,-2.18,4.52,4.86,.2)
for s in (-1,1):
    for z in (-2.1,2.12):drum(gold,s*2.27,2.72,z,.25,5.46)
    box(pine,s*2.25,2.5,2.25,.53,5,.45)
    ball(cream,s*2.22,2.8,2.55,.24)
box(pine,0,5.1,0,5.35,.77,5.13)
box(gold,0,5.47,0,5.39,.1,5.21)
box(ink,0,5.1,2.56,1.96,.54,.08)
start('stairs')
for i in range(22):
    x=1.16 if i>=11 else -1.16
    z=5.5-min(21-i,i)*.97
    box(brown,x,.6*i+.19,z,2.32,.4,1.04)
    box(gold,x,.6*i+.42,z,2.32,.09,1.07)
    if i%2==0:drum(pine,x*1.91,.6*i+1.1,z,.125,1.62)
for s in (-1,1):
    box(pine,s*2.22,4.71+(s+1)*3.3,.65,.16,.18,12.23,rx=-s*.554)
box(brown,0,6.48,-5.31,4.64,.24,1.31)
# More collections below are exported using the same four sculpted profiles.
(root/'headquarters-data.js').write_text('export const profiles='+json.dumps(meshes,separators=(',',':'))+';\nexport const sets='+json.dumps(parts,separators=(',',':'))+';\n')
for i,collection in enumerate(bpy.context.scene.collection.children):
    for ob in collection.objects:ob.location.x+=14*i
bpy.ops.wm.save_as_mainfile(filepath=str(root/'headquarters.blend'),compress=True)
