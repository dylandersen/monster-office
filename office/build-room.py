"""Create a Blender 5.3 workroom from the web scene snapshot.
Run node office/snapshot.mjs /tmp/room.json before this background script.
"""
import bpy, bmesh, json, math, sys
from pathlib import Path
from mathutils import Matrix, Vector
from collections import defaultdict

def triples(flat):
    it=iter(flat)
    return zip(it,it,it)

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Start with a fresh background Blender process")
bpy.ops.wm.read_factory_settings(use_empty=True)
args=sys.argv[sys.argv.index("--")+1:]
root=Path(__file__).resolve().parent
scene=bpy.context.scene
scene.name="Monster Office • The loft"
clusters=defaultdict(list)
mat=bpy.data.materials.new("Glazed clay")
mat.use_nodes=True
tree=mat.node_tree
attr=tree.nodes.new('ShaderNodeVertexColor')
attr.layer_name="Pigment"
attr.location=(-380,120)
shader=tree.nodes.get('Principled BSDF')
tree.links.new(attr.outputs[0],shader.inputs['Base Color'])
shader.inputs['Roughness'].default_value=.595
for section in json.loads(Path(args[0]).read_text()):
    for name,matrix,tint in section['instances']:
        clusters[name].append((Matrix(list(zip(*[iter(matrix)]*4))).transposed(),tint,section))
for name,group in clusters.items():
    verts,faces,colors=[],[],[]
    for m,tint,data in group:
        shift=len(verts)
        for v in triples(data["positions"]):
            x,y,z=m@Vector(v)
            verts.append((x,-z,y))
        faces.extend((a+shift,b+shift,c+shift) for a,b,c in triples(data["indices"]))
        if tint: colors.extend([(*tint,1.)]*(len(verts)-shift))
        else:
            it=iter(data['pigment'])
            colors.extend((r/255,g/255,b/255,1.) for r,g,b,_ in zip(it,it,it,it))
    geo=bpy.data.meshes.new(name)
    geo.from_pydata(verts,[],faces)
    attr=geo.color_attributes.new("Pigment",'FLOAT_COLOR','POINT')
    attr.data.foreach_set('color',[c for color in colors for c in color])
    bm=bmesh.new()
    bm.from_mesh(geo)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=0.000001)
    bm.to_mesh(geo)
    bm.free()
    geo.materials.append(mat)
    for f in geo.polygons:f.use_smooth=True
    obj=bpy.data.objects.new(name,geo)
    scene.collection.objects.link(obj)
    if name!='Architecture':
        center=sum((Vector(pt) for pt in obj.bound_box),Vector())/8
        geo.transform(Matrix.Translation(-center))
        obj.location=center

def point(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

def cam(name,loc,target,scale):
    c=bpy.data.cameras.new(name)
    obj=bpy.data.objects.new(name,c)
    scene.collection.objects.link(obj)
    obj.location=loc
    c.type='ORTHO'
    c.ortho_scale=scale
    point(obj,target)
    return obj

camera=cam('Overview',(25,-41,33),(5,0,2),70.5)
detail=cam('Workstations',(1.36,-6.58,5.2),(-1.78,4.59,1.63),9.14)
sofa=cam('Flit',(-5,-5.59,6),(-11.697,4.23,1.42),7.7)
bay=cam("Sunroom",(19.2,-11,10),(17.88,0,2.04),15.89)
chair=cam("Chair",(4.57,-5.2,3.51),(1.78,.943,1.86),4.07)
scene.camera=camera
bpy.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.842))
ground=bpy.context.active_object
ground.name='Paper'
floor=bpy.data.materials.new('Parchment')
floor.diffuse_color=(.715,.83,.76,1)
ground.data.materials.append(floor)
scene.world=bpy.data.worlds.new('Daylight')
scene.world.color=(.54,.61,.71)
for label,pos,power,size,color in [('Sun',(-8,4,22),4700,12,(1,.84,.68)),('Window',(12,-10,16),2200,11,(.82,.91,1)),('Fill',(-8,-15,12),2050,10,(1,.9,.76)),('Sunroom',(22,-4,14),1460,10,(1,.91,.75))]:
    source=bpy.data.lights.new(label,'AREA')
    light=bpy.data.objects.new(label,source)
    scene.collection.objects.link(light)
    light.location=tuple(v*1.42 for v in pos)
    point(light,(0,0,0))
    source.energy=power*2
    source.size=size*1.42
    source.color=color
scene.render.engine="CYCLES"
scene.cycles.samples=int(args[2]) if len(args)>2 else 12
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.resolution_x=1680
scene.render.resolution_y=1176
scene.view_settings.view_transform='Khronos PBR Neutral'
scene.render.image_settings.file_format='PNG'
scene.render.resolution_percentage=int(args[1]) if len(args)>1 else 100
scene.render.filepath='//../preview/loft.png'
bpy.context.preferences.filepaths.save_version=0
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='VERTEX'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'workroom.blend'),compress=True)
for viewpoint in (chair, detail, camera, sofa, bay):
    scene.camera=viewpoint
    scene.render.filepath=str(Path(args[0]).parent/(viewpoint.name+'.png'))
    bpy.ops.render.render(write_still=True)
