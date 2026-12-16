from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;dep=bpy.context.evaluated_depsgraph_get()
o=bpy.data.objects
assert s.name=='Companion | A rustle of linen'
assert len(o['Pose study | Listening'].pose.bones)==30
assert s.camera.data.dof.use_dof
assert 'Return | warm white' in o and 'Curtain | honey flax' in o
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(960,1120,100)
record=json.loads(Path(__file__).with_name('linen.json').read_text())
for b,center in zip('RL',record['eyes']):
 eye=o['Eye.'+b].evaluated_get(dep)
 point=eye.matrix_world@Vector(np.mean([v.co[:] for v in eye.data.vertices],0))
 xy=world_to_camera_view(s,s.camera,point)
 assert np.max(abs(np.array([xy.x*960,(1-xy.y)*1120])-center))<1.,xy
m=o['Feline skin'].evaluated_get(dep).data
def world(obj):
 ev=obj.evaluated_get(dep)
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[tuple(p.vertices) for p in ev.data.polygons])
t=world(o['Feline skin'])
partners=[(i,j) for i,j in t.overlap(t) if i<j and not set(m.polygons[i].vertices).intersection(m.polygons[j].vertices)]
assert len(partners)==0
for n in ('Return | warm white','Curtain | honey flax'):
 assert not t.overlap(world(o[n]))
print('Checked pose, camera, both eyes, shade and skin.',flush=True)
