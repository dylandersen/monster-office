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
        m.use_nodes=True
        m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=m.diffuse_color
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
# The cab travels in an open shaft. Keep the lintel, landing and sill
# outside the envelope of its brass-trimmed car.
for s in (-1,1):
    box(pine,2.39*s,-.35,0,.46,.7,5)
    box(pine,0,-.35,2.31*s,4.38,.7,.38)
    box(gold,0,0,2.31*s,4.38,.06,.39)
    box(pine,2.4*s,5.1,0,.52,.77,5.13)
    box(gold,2.4*s,5.47,0,.56,.1,5.21)
    box(pine,0,5.1,2.34*s,4.37,.77,.44)
    box(gold,0,5.47,2.34*s,4.37,.1,.52)
box(brown,0,-.37,3.32,5.18,.7,1.7)
for i in range(5):box(gold,-1.56+i*.78,-.015,3.3,.033,.036,1.55)
box(pine,0,2.61,-2.37,5.11,5.42,.27)
box('efae66',0,2.61,-2.18,4.52,4.86,.2)
for s in (-1,1):
    for z in (-2.1,2.12):drum(gold,s*2.27,2.72,z,.25,5.46)
    box(pine,s*2.25,2.5,2.25,.53,5,.45)
    ball(cream,s*2.22,2.8,2.55,.24)
for s in (-1,1):
    box(ink,s*2.26,2.17,2.52,.34,1.28,.12)
    for i in range(2):ball(gold if i else cream,s*2.26,1.93+i*.43,2.63,.19)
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
start('automaton')
# Articulated testing stand, opposing grippers and a big tin wind-up bot.
drum(ink,0,.18,0,8.4,.36,6.6)
drum(gold,0,.39,0,8,.12,6.25)
drum('688e94',0,.53,0,7.7,.19,6.1)
for s in (-1,1):
    box(ink,s*.96,.92,.19,1.52,.6,2.02)
    drum(mint,s*.96,1.5,0,.86,1.37)
    ball(red,s*2.03,3.84,0,1.32)
    for j in range(5):
        drum(ink if j%2 else cream,s*(2.44+j*.19),3.59-j*.24,.05,.81,.32,.81,rz=s*.65)
    ring(gold,s*3.4,2.27,.08,1.44,1.1,1.46,rx=pi/2)
box(cream,0,3,0,3.76,2.68,2.35)
box(pine,0,3,1.16,2.87,1.71,.21)
for i in range(5):
    box([red,gold,mint,cream,red][i],-1+i*.5,2.58+.11*(i%3),1.3,.29,.38+.22*(i%3),.1)
drum(ink,0,4.44,0,1.37,.43)
box(mint,0,5.85,0,5.15,2.56,2.86)
box(pine,0,5.85,1.36,4.38,1.98,.42)
for s in (-1,1):
    drum(red,s*2.62,5.85,0,1.65,.65,rz=pi/2)
    ball(cream,s*1.05,5.95,1.61,.5,.8,.15)
    ball(red,s*1.46,5.56,1.61,.37,.16,.1)
for i in range(7):ball(gold,(i-3)*.108,5.43+.013*(i-3)**2,1.6,.135,.12,.1)
drum(ink,0,7.46,0,.16,.9)
ball(red,0,8,0,.65)
start('printer')
box(pine,0,.62,0,5.55,1.24,4.18)
box(mint,0,1.32,0,5.3,.22,4)
for s in (-1,1):
    for z in (-1,1):box(ink,s*2.42,2.99,z*1.81,.25,3.52,.25)
    box(gold,s*2.41,4.72,0,.32,.28,3.98)
    box(cream,0,4.73,s*1.75,5,.28,.29)
    drum(ink,s*2.2,3.79,0,.135,3.6,rx=pi/2)
drum(ink,0,1.51,0,3.59,.16)
drum(red,0,1.91,0,1.85,.71)
ring(cream,0,2.22,0,1.8,1,1.8)
for i in range(3):ball([mint,gold,red][i],1.34+i*.43,.59,2.12,.25)
box(ink,-.88,.62,2.15,2.14,.79,.12)
box(mint,-.91,.61,2.23,1.68,.37,.06)
start('lagoon')
# Oval tiled pool, stone surround and brass ladder with little white footholds.
drum(pine,0,.43,0,14.8,.86,9.8)
drum('96c7b9',0,.81,0,14.7,.42,9.7)
drum('50b9be',0,1,0,13.83,.24,8.86)
for i in range(38):
    a=i*2*pi/38
    box(cream if i%2 else 'e8d6b6',7.08*math.sin(a),1.14,4.51*math.cos(a),.76+.39*abs(math.cos(a)),.37,.79,ry=math.atan2(4.51*math.sin(a),7.08*math.cos(a)))
for s in (-1,1):
    ring(gold,1.6+s*.76,1.38,4.12,1.68,.62,1.84,rz=pi/2)
    drum(gold,1.6+s*.76,.82,5,.121,1.59)
for i in range(3):box(brown,1.6,.19+i*.36,5.03,1.66,.13,.57)
for x,z in [(-3,1),(-4,-1),(3,-2),(-2,-2)]:
    drum('437e5b',x,1.15,z,1.45,.1,1.12)
    for i in range(6):
        ball(pink,x+.23*math.sin(i*pi/3),1.31,z+.23*math.cos(i*pi/3),.41,.42,.38)
    ball(gold,x,1.53,z,.33)
start('plumtree')
drum('955b49',0,.56,0,4.26,1.12)
ring(gold,0,1.08,0,4.5,.89,4.5)
drum('5f8757',0,1.13,0,3.9,.4)
drum(brown,0,3,0,.79,4.31,rz=.11)
for i in range(10):
    a=i*2.4
    y=3.44+i*.36
    x,z=math.sin(a),math.cos(a)
    drum(brown,.81*x,y-.34,.81*z,.28,2.66,rx=.91*z,rz=-.91*x)
    for j in range(6):
        b=j*2.4
        ball([pink,'dc7488','ffcbc0'][(i+j)%3],1.78*x+math.sin(b)*.76,y+.83+.21*(j%3),1.78*z+math.cos(b)*.76,2.17,1.56,2.03)
    for j in range(4):
        b=j*1.57
        ball(white,x*3.08+math.sin(b)*.16,y+1.22+math.cos(b)*.16,z*3.08,.31)
start('scope')
drum(pine,0,.27,0,7,.54)
drum(gold,0,.56,0,6.83,.12)
for i in range(3):
    a=i*2*pi/3
    drum(brown,math.sin(a),2.4,math.cos(a),.44,4.21,rx=-.54*math.cos(a),rz=.54*math.sin(a))
ball(gold,0,4.35,0,2.17)
# Brass refractor with flared dew shield, glass, finder and focus knobs.
for x,w,d,c in [(0,5.6,1.84,cream),(-3,.84,1.25,pine),(-3.7,1.1,.61,gold),(-4.23,.35,.96,ink),(2.56,1.34,2.38,pine),(3.26,.23,2.46,gold),(3.41,.18,2.04,'4985a4'),(-1.9,.23,1.97,gold),(1.54,.23,1.98,gold)]:
    drum(c,x*.87,5.45+x*.493,0,d,w,rz=-1.055)
drum(pine,-.69,6.49,0,.48,2.24,rz=-1.055)
for s in (-1,1):drum(gold,0,5.1,s*1.01,1.24,.39,rx=pi/2)
start('booth')
box(pine,0,1.08,0,7.22,2.16,3.1)
box(brown,0,2.1,0,7.42,.3,3.3)
for x in (-2,2):
    box(ink,x,2.36,0,2.65,.26,2.65)
    drum('222537',x,2.55,0,2.39,.13)
    drum(red,x,2.64,0,.84,.09)
    box(cream,x+.73,2.72,-.25,.08,.12,1.41,ry=-.36)
    for y in (.7,1.52):
        drum(ink,x,y,1.58,1.11,.13,rx=pi/2)
        drum(gold,x,y,1.66,.51,.08,rx=pi/2)
for i in range(4):
    box(ink,-.42+i*.28,2.29,0,.08,.08,1.84)
    box([cream,red,gold,mint][i],-.42+i*.28,2.39,math.sin(i*5)*.48,.21,.15,.35)

(root/'headquarters-data.js').write_text('export const profiles='+json.dumps(meshes,separators=(',',':'))+';\nexport const sets='+json.dumps(parts,separators=(',',':'))+';\n')
for i,collection in enumerate(bpy.context.scene.collection.children):
    for ob in collection.objects:ob.location.x+=14*i
bpy.ops.wm.save_as_mainfile(filepath=str(root/'headquarters.blend'),compress=True)
