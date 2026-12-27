"""Headless collection thumbnails and three-angle proofs of the new assemblies."""
import bpy, math, tempfile, base64, json
from mathutils import Vector
from pathlib import Path
if not bpy.app.background or not bpy.data.filepath.endswith('headquarters.blend'):
    raise RuntimeError('Open headquarters.blend in background mode.')
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=6
scene.render.resolution_percentage=100
scene.render.resolution_x=300
scene.render.resolution_y=252
scene.render.film_transparent=True
scene.render.image_settings.file_format='WEBP'
scene.render.image_settings.quality=90
scene.world=bpy.data.worlds.new('Paper')
scene.world.color=(.57,.59,.62)
bpy.ops.object.camera_add()
camera=scene.camera=bpy.context.object
camera.data.type='ORTHO'
bpy.ops.object.light_add(type='SUN',location=(-6,-8,12))
light=bpy.context.object
light.rotation_euler=(-light.location).to_track_quat('-Z','Y').to_euler()
light.data.energy=2.3
light.data.angle=.33
images={}
groups=list(scene.collection.children)
for group in groups:group.hide_render=True
for group in groups:
    group.hide_render=False
    for i,vector in enumerate([(7,-16,9),(-15,-6,6),(9,15,11)]):
        camera.location=Vector(vector)*5
        camera.rotation_euler=(-camera.location).to_track_quat('-Z','Y').to_euler()
        bpy.context.view_layer.update()
        vertices=[camera.matrix_world.inverted()@obj.matrix_world@Vector(p) for obj in group.objects for p in obj.bound_box]
        lo,hi=[Vector([fn(v[k] for v in vertices) for k in range(3)]) for fn in (min,max)]
        camera.location+=camera.rotation_euler.to_matrix()@Vector(((lo.x+hi.x)*.5,(lo.y+hi.y)*.5,0))
        camera.data.ortho_scale=max(hi.x-lo.x,(hi.y-lo.y)*300/252)*1.12
        path=Path(tempfile.gettempdir())/f'hq-{group.name}-{i}.webp'
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        if i==0:images[group.name]='data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode()
    group.hide_render=True
Path(__file__).with_name('headquarters-thumbs.js').write_text('export const extras='+json.dumps(images)+';\n')
