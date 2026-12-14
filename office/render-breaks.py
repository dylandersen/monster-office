"""Render two short takes from sampled loft routes in the generated workroom."""
import bpy, json, math, sys
from mathutils import Vector
from pathlib import Path

folder = Path(sys.argv[-1])
scene = bpy.context.scene
scene.render.resolution_x = 1280
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.fps = 24
camera = scene.camera
scene.render.filepath = str(folder/'bonsai.png')
camera.location = (17,-7,5.9)
camera.rotation_euler = (Vector((14.13,2.33,2.3))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale = 8.25
scene.cycles.samples = 28
bpy.ops.render.render(write_still=True)
scene.render.resolution_percentage = 60
scene.cycles.samples = 7
# Reuse the browser's transparent reaction renders on an ivory speech balloon.
paper = bpy.data.materials.new('Speech')
paper.diffuse_color = (1,.99,.92,1)
paper.use_nodes = True
nodes = paper.node_tree.nodes
emission = nodes.new('ShaderNodeEmission')
emission.inputs['Color'].default_value = paper.diffuse_color
output = next(node for node in nodes if node.type == 'OUTPUT_MATERIAL')
paper.node_tree.links.new(emission.outputs[0],output.inputs['Surface'])
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.43,depth=.055)
balloon = bpy.context.object
balloon.data.materials.append(paper)
edge = balloon.modifiers.new('Rounded rim','BEVEL')
edge.width = .022
edge.segments = 3
mesh = bpy.data.meshes.new('Tail')
mesh.from_pydata([(-.12,-.36,0),(-.09,-.55,0),(.13,-.36,0)],[],[(0,1,2)])
tail = bpy.data.objects.new('Tail',mesh)
scene.collection.objects.link(tail)
mesh.materials.append(paper)
tail.parent = balloon
bpy.ops.mesh.primitive_plane_add(size=.59)
bubble = bpy.context.object
bubble.parent = balloon
bubble.location = (0,0,.033)
art = paper.copy()
bubble.data.materials.append(art)
nodes = art.node_tree.nodes
links = art.node_tree.links
texture = nodes.new('ShaderNodeTexImage')
mix = nodes.new('ShaderNodeMixRGB')
mix.inputs[1].default_value = paper.diffuse_color
links.new(texture.outputs['Alpha'],mix.inputs[0])
links.new(texture.outputs['Color'],mix.inputs[2])
links.new(mix.outputs[0],next(n for n in nodes if n.type=='EMISSION').inputs['Color'])
for take in json.loads((folder/'takes.json').read_text()):
    actor = scene.objects[take['id']]
    partner = scene.objects.get(take.get("partner",""))
    if partner:
        rest = partner.matrix_world.copy()
    initial = actor.matrix_world.copy()
    seat = take['home']
    base = actor.dimensions.z/2
    texture.image = bpy.data.images.load(str(folder/take['image']))
    camera.data.ortho_scale = 7.9
    for i,p in enumerate(take['samples']):
        actor.location = (p['x'],-p['z'],p['y']+base+.015)
        actor.rotation_euler.z = p['yaw']-seat['yaw']
        actor.rotation_euler.y = .075*math.sin(i*.4)
        phase = p.get('phase',0)
        weight = min(1,phase*2)
        if partner:
            partner.rotation_euler.z = -2.1*weight
            partner.rotation_euler.x = weight*.12*math.sin(phase*9)
        else:
            actor.location.z += weight*.26*abs(math.sin(phase*7))
            actor.rotation_euler.y += weight*.24*math.sin(phase*7)
        target = actor.location + Vector((0,0,.53))
        camera.location = target+Vector((2,-8,5.4))
        camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
        balloon.location = actor.location+Vector((0,0,1.85+.06*math.sin(i*.3)))
        balloon.rotation_euler = camera.rotation_euler
        balloon.hide_render = tail.hide_render = bubble.hide_render = not p.get('atStop')
        scene.render.filepath = str(folder/f"{take['name']}-{i:03}.png")
        bpy.ops.render.render(write_still=True)
    if partner:
        partner.matrix_world = rest
    actor.matrix_world = initial
