"""Offline QA on a copy in memory. Pass the Blender asset QA scripts directory
after -- or via BLENDER_ASSET_QA. Never writes to the open file or user session.
"""
import bpy
import json, sys, os
from pathlib import Path
from mathutils import Matrix
if not bpy.app.background:raise RuntimeError("Background only")
path=Path(bpy.data.filepath)
sys.path.insert(0,sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else os.environ['BLENDER_ASSET_QA'])
import qa_check

reports={}
out=path.parents[1]/'build'/'proofs'/path.stem
out.mkdir(parents=True,exist_ok=True)
for group in bpy.context.scene.collection.children:
    if not group.objects:continue
    # Runtime instances use this full matrix. Bake the object scale for topology
    # checks, leaving the shared profiles in the saved kit as instances.
    names=[]
    for i,ob in enumerate(group.objects):
        ob.name=f'{group.name}-{i:03d}-{ob.data.name}'
        ob.data=ob.data.copy()
        ob.data.transform(Matrix.Diagonal((*ob.scale,1)))
        ob.scale=(1,1,1)
        names.append(ob.name)
    # All clay profiles are solid-pigment meshes. No image UVs or skin weights.
    result=qa_check.run(objects=names,profile='game',uv=False,tol=.006,eps=.00035)
    reports[group.name]=result
    assert result['ok'] and not result['skipped']
    print('QA',group.name,'errors',len(result['errors']),'warnings',len(result['warnings']),'triangles',
        sum(d['tris'] for d in result['objects'].values()),flush=True)
(out/'qa.json').write_text(json.dumps(reports,indent=1)+'\n')
