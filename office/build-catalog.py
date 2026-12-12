"""Render the Items library from the actual fitted assemblies in workroom.blend."""
import bpy, math, base64, json, tempfile
from pathlib import Path
from mathutils import Vector
if not bpy.app.background or not bpy.data.filepath.endswith('workroom.blend'):
    raise RuntimeError("Open the generated project in background mode.")
scene=bpy.context.scene
camera=scene.camera
scene.render.resolution_percentage=100
scene.render.resolution_x=264
scene.render.resolution_y=222
scene.cycles.samples=10
scene.render.film_transparent=True
scene.render.image_settings.file_format='WEBP'
scene.render.image_settings.quality=91
entries={}
with tempfile.TemporaryDirectory() as temp:
    for obj in scene.objects:
        if obj.type!='MESH':continue
        obj.hide_render=True
        parts=obj.name.split()
        if len(parts)==2 and parts[1].isdigit():
            entries.setdefault(parts[0],obj)
    thumbs={}
    for name,obj in entries.items():
        obj.hide_render=False
        original=obj.location.copy()
        obj.location=(0,0,0)
        if name in ('sofa','board'): obj.rotation_euler.z=math.radians(-45 if name=='sofa' else -90)
        camera.location=(6,-13,8)
        camera.rotation_euler=(-camera.location).to_track_quat('-Z','Y').to_euler()
        bpy.context.view_layer.update()
        world=camera.matrix_world.inverted() @ obj.matrix_world
        points=[world@v.co for v in obj.data.vertices]
        lower=Vector([min(p[j] for p in points) for j in range(3)])
        upper=Vector([max(p[j] for p in points) for j in range(3)])
        camera.location+=camera.rotation_euler.to_matrix()@Vector(((lower.x+upper.x)/2,(lower.y+upper.y)/2,0))
        delta=upper-lower
        camera.data.ortho_scale=max(delta.x,delta.y*264/222)*1.13
        dest=Path(temp)/'thumb.webp'
        scene.render.filepath=str(dest)
        bpy.ops.render.render(write_still=True)
        thumbs[name]="data:image/webp;base64,"+base64.b64encode(dest.read_bytes()).decode()
        obj.hide_render=True
        obj.location=original
    print(list(thumbs))
    Path(__file__).with_name('thumbnails.js').write_text("// Blender renders from build-catalog.py\nexport const thumbnails="+json.dumps(thumbs)+";\n")
