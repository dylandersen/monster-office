"""Shared headless clay workshop for Android scene kits and wearables.
Game axes X right, Y up, Z toward camera. One set of geometry per profile.
Run exclusively in Blender background mode from the asset entry points.
"""
import bpy
import math
import bmesh
import json
import sys
import os
from mathutils import Euler, Vector, Matrix
from pathlib import Path

if not bpy.app.background:
    raise RuntimeError("This is a factory-startup background script")
ROOT=Path(__file__).resolve().parent
TAU=math.tau
HALF=math.pi/2
PI=math.pi
scene=None

class Kit:
    def __init__(self,name):
        global scene
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.save_version=0
        scene=bpy.context.scene
        self.name=name
        self.models={}
        self.groups={}
        self.meshes={}
        self.colors={}
        self.sources={}
        # Preserve a lightweight campus mesh. The .blend and proof renders use
        # the dense profiles, which are also supplied to the real-time camera.
        self.detailed=False
        self.clay()
        self.distance=self.meshes
        self.meshes={}
        self.sources={}
        self.detailed=True
        self.clay()
        self.detail=self.meshes.copy()
    def _put(self,key,obj,shade=True):
        obj.name=key
        mesh=obj.data
        mesh.name=key
        if shade:
            for p in mesh.polygons:p.use_smooth=True
        mesh.update()
        mesh.calc_loop_triangles()
        pos=[]
        normal=[]
        idx=[]
        unique={}
        for tri in mesh.loop_triangles:
            assert tri.area>1e-10, (key,"degenerate polygon",tri.index)
            for i in tri.loops:
                v=mesh.vertices[mesh.loops[i].vertex_index].co
                n=mesh.corner_normals[i].vector
                vals=tuple(round(a,6) for a in (v.x,v.z,-v.y,n.x,n.z,-n.y))
                if vals not in unique:
                    unique[vals]=len(unique)
                    pos.extend(vals[:3])
                    normal.extend(vals[3:])
                idx.append(unique[vals])
        assert len(idx) and len(pos)==len(normal) and len(pos)<200000
        self.meshes[key]=[pos,normal,idx]
        self.sources[key]=obj
        for c in list(obj.users_collection):c.objects.unlink(obj)
    def bevel(self,name,width,steps=3,sides=0):
        if sides:
            bpy.ops.mesh.primitive_cylinder_add(vertices=sides,radius=.5,depth=1)
        else:bpy.ops.mesh.primitive_cube_add(size=1)
        ob=bpy.context.object
        mod=ob.modifiers.new('Burnished lip','BEVEL')
        mod.width=width
        mod.segments=steps
        bpy.ops.object.modifier_apply(modifier=mod.name)
        self._put(name,ob)
    def clay(self):
        high=self.detailed
        self.bevel('brick',.064,5 if high else 2)
        self.bevel('plush',.205,7 if high else 3)
        self.bevel('rod',.063,5 if high else 2,72 if high else 32)
        self.bevel('rivet',.08,4 if high else 2,44 if high else 12)
        for name,a,b in ([('egg',56,36),('bead',36,24)] if high else [('egg',24,16),('bead',14,9)]):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=a,ring_count=b,radius=.5)
            self._put(name,bpy.context.object)
        for name,a in [('ring',.059),('hoop',.026),('wheel',.12)]:
            bpy.ops.mesh.primitive_torus_add(major_radius=.5-a,minor_radius=a,major_segments=80 if high else 36,minor_segments=20 if high else 8)
            self._put(name,bpy.context.object)
        self.lathe('funnel',[(.34,-.5),(.37,-.49),(.49,.43),(.5,.49),(.48,.5)])
        self.lathe('shade',[(.48,-.5),(.5,-.45),(.47,-.39),(.18,.4),(.12,.46),(.04,.5)])
        self.lathe('cone',[(.49,-.5),(.5,-.44),(.06,.46),(.025,.5)])
        self.lathe('finial',[(.37,-.5),(.43,-.46),(.35,-.38),(.49,-.31),(.48,-.24),(.23,-.1),(.17,.28),(.34,.32),(.3,.41),(.1,.5)])
        self.lathe('vase',[(.33,-.5),(.44,-.42),(.497,-.25),(.49,.1),(.39,.26),(.23,.31),(.2,.44),(.26,.47),(.26,.5)])
    def lathe(self,name,profile,segments=36,shade=True):
        if self.detailed and segments==36:segments=80
        vertices=[(math.cos(i*TAU/segments)*r,math.sin(i*TAU/segments)*r,z) for r,z in profile for i in range(segments)]
        faces=[]
        for j in range(len(profile)-1):
            for i in range(segments):
                a=i+j*segments
                b=(i+1)%segments+j*segments
                faces.append((a,b,b+segments,a+segments))
        faces.append(tuple(reversed(range(segments))))
        faces.append(tuple(range(len(vertices)-segments,len(vertices))))
        m=bpy.data.meshes.new(name)
        m.from_pydata(vertices,[],faces)
        self._put(name,bpy.data.objects.new(name,m),shade)
    def label(self,text,c,x,y,z,w,h,d=.052,**kwargs):
        key='letters-'+text
        if key not in self.meshes:
            source=json.loads((ROOT/'build'/'letters.json').read_text())
            verts=[];faces=[]
            offset=0
            for ch in text:
                width,points,triangles=source[ch]
                count=len(verts)
                for x0,y0 in points:
                    verts.extend([(x0+offset,-.5,y0),(x0+offset,.5,y0)])
                faces.extend(tuple(v+count for v in face) for face in triangles)
                offset+=width+44
            low=[min(v[i] for v in verts) for i in range(3)]
            high=[max(v[i] for v in verts) for i in range(3)]
            verts=[tuple((v[i]-(low[i]+high[i])*.5)/(high[i]-low[i]) for i in range(3)) for v in verts]
            m=bpy.data.meshes.new(key)
            m.from_pydata(verts,[],faces)
            bm=bmesh.new()
            bm.from_mesh(m)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(m);bm.free()
            self._put(key,bpy.data.objects.new(key,m),False)
        self.part(key,c,x,y,z,w,h,d,**kwargs)
    def start(self,name,spec=None):
        assert name not in self.models
        self.current=name
        self.groups[name]=bpy.data.collections.new(name)
        scene.collection.children.link(self.groups[name])
        self.models[name]=dict(parts=[],spec=spec)
    def part(self,shape,c,x,y,z,w,h=None,d=None,rx=0,ry=0,rz=0,finish=False):
        h=w if h is None else h;d=w if d is None else d
        assert w>0 and h>0 and d>0,(shape,c,x,y,z,w,h,d)
        if isinstance(c,str):c=int(c,16)
        record=[shape,c,*[round(v,5) for v in (x,y,z,w,h,d,rx,ry,rz)],int(finish)]
        self.models[self.current]['parts'].append(record)
        ob=self.sources[shape].copy()
        self.groups[self.current].objects.link(ob)
        ob.location=x,-z,y
        ob.scale=w,d,h
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=(Matrix.Rotation(rx,3,'X')@Matrix.Rotation(ry,3,'Z')@Matrix.Rotation(-rz,3,'Y')).to_quaternion()
        if c not in self.colors:
            m=bpy.data.materials.new('%06x'%c)
            rgb=[((c>>i & 255)/255)**2.2 for i in (16,8,0)]
            m.diffuse_color=rgb+[1]
            m.use_nodes=True
            bsdf=m.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Base Color"].default_value=rgb+[1]
            bsdf.inputs["Roughness"].default_value=.57
            self.colors[c]=m
        if not ob.data.materials:ob.data.materials.append(self.colors[c])
        ob.material_slots[0].link='OBJECT'
        ob.material_slots[0].material=self.colors[c]
        return ob
    def box(self,*args,**kw):return self.part('brick',*args,**kw)
    def round(self,*args,**kw):return self.part('plush',*args,**kw)
    def ball(self,c,x,y,z,w,h=None,d=None,**kw):return self.part('bead' if w<.48 else 'egg',c,x,y,z,w,h,d,**kw)
    def rod(self,c,x,y,z,w,h,d=None,**kw):return self.part('rivet' if w<.3 else 'rod',c,x,y,z,w,h,d,**kw)
    def ring(self,*args,**kw):return self.part('ring',*args,**kw)
    def line(self,c,a,b,r,**kw):
        dx,dy,dz=(b[i]-a[i] for i in range(3))
        length=math.sqrt(dx*dx+dy*dy+dz*dz)
        if length<.0001:return
        # Euler XYZ in the game's Y-up coordinate system.
        self.rod(c,*[(a[i]+b[i])*.5 for i in range(3)],r,length,r,
            rx=math.atan2(dz,dy),rz=math.asin(-dx/length),**kw)
    def save(self):
        art=ROOT/'art'
        art.mkdir(exist_ok=True)
        used={p[0] for m in self.models.values() for p in m['parts']}
        path=art/(self.name+'.json')
        compact={k:self.distance.get(k,m) for k,m in self.meshes.items() if k in used}
        path.write_text(json.dumps(dict(meshes=compact,models=self.models),separators=(',',':'))+'\n')
        # Common profiles are stored once, shared by every set and accessory.
        (art/'closeup.json').write_text(json.dumps(self.detail,separators=(',',':'))+'\n')
        print(path, path.stat().st_size, 'bytes')
        for j,(key,group) in enumerate(self.groups.items()):
            for ob in group.objects:
                ob.location.x+=j%5*22
                ob.location.y+=j//5*19
        bpy.ops.wm.save_as_mainfile(filepath=str(art/(self.name+'.blend')),compress=True)
        for j,group in enumerate(self.groups.values()):
            for ob in group.objects:
                ob.location.x-=j%5*22
                ob.location.y-=j//5*19
    def proofs(self,names=None,dim=380,samples=6):
        if '--renders' not in sys.argv:return
        dest=ROOT/'build'/'proofs'/self.name
        dest.mkdir(parents=True,exist_ok=True)
        if names is None:names=list(self.groups)
        if '--only' in sys.argv:names=[n for n in names if n in sys.argv[sys.argv.index('--only')+1:]]
        scene.render.engine='CYCLES'
        scene.render.threads_mode='FIXED'
        scene.render.threads=8
        scene.cycles.samples=samples
        scene.cycles.max_bounces=3
        scene.cycles.use_denoising=True
        scene.render.resolution_x=dim;scene.render.resolution_y=dim
        scene.render.resolution_percentage=100
        scene.view_settings.view_transform='AgX'
        scene.view_settings.look='AgX - Medium High Contrast'
        scene.render.film_transparent=True
        scene.render.image_settings.file_format='PNG'
        scene.render.image_settings.color_mode='RGBA'
        if not scene.world:scene.world=bpy.data.worlds.new("Window")
        scene.world.use_nodes=True
        scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.63,.74,.86,1)
        scene.world.node_tree.nodes['Background'].inputs[1].default_value=.93
        def sunlight(loc,energy,color):
            bpy.ops.object.light_add(type='SUN',location=loc)
            ob=bpy.context.object
            ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
            ob.data.energy=energy;ob.data.color=color;ob.data.angle=.54
        sunlight((-6,-8,14),3.4,(1,.91,.75))
        sunlight((2,10,8),2.0,(1,.82,.67))
        bpy.ops.object.camera_add(location=(5,-8,4))
        camera=scene.camera=bpy.context.object
        camera.data.type='ORTHO'
        for group in self.groups.values():group.hide_render=True
        for name in names:
            group=self.groups[name]
            group.hide_render=False
            for key,loc in [('card',(5.3,-12,6.3)),('front',(0,-16,1.5)),('back',(-7,11,5.3))]:
                camera.location=Vector(loc)*3
                camera.rotation_euler=(-camera.location).to_track_quat('-Z','Y').to_euler()
                bpy.context.view_layer.update()
                transform=camera.matrix_world.inverted()
                pts=[(transform@ob.matrix_world)@Vector(p) for ob in group.objects for p in ob.bound_box]
                lo=[min(p[i] for p in pts) for i in range(3)]
                hi=[max(p[i] for p in pts) for i in range(3)]
                camera.location+=camera.rotation_euler.to_matrix()@Vector(((hi[0]+lo[0])/2,(hi[1]+lo[1])/2,0))
                camera.data.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.09
                scene.render.filepath=str(dest/(name+'-'+key+'.png'))
                bpy.ops.render.render(write_still=True)
            group.hide_render=True
