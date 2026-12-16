from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;dep=bpy.context.evaluated_depsgraph_get()
o=bpy.data.objects
assert s.name=='Companion | A sound at the door'
assert len(o['Pose study | A sound'].pose.bones)==30
assert s.camera.data.dof.use_dof
assert 'Door | interior' in o and 'Stool | round cushion' in o
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1000,1250,100)
record=json.loads(Path(__file__).with_name('maple.json').read_text())
for b,center in zip('RL',record['eyes']):
 eye=o['Eye.'+b].evaluated_get(dep)
 point=eye.matrix_world@Vector(np.mean([v.co[:] for v in eye.data.vertices],0))
 xy=world_to_camera_view(s,s.camera,point)
 assert np.max(abs(np.array([xy.x*1000,(1-xy.y)*1250])-center))<1.,xy
m=o['Feline skin'].evaluated_get(dep).data
def world(obj):
 ev=obj.evaluated_get(dep)
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[tuple(p.vertices) for p in ev.data.polygons])
t=world(o['Feline skin'])
partners=[(i,j) for i,j in t.overlap(t) if i<j and not set(m.polygons[i].vertices).intersection(m.polygons[j].vertices)]
assert len(partners)==0
print('Checked pose, camera and eyes.')
for ob in bpy.data.collections['Alcove | maple & ochre'].objects:
 if ob.type=='MESH':
    hits=t.overlap(world(ob))
    print('Intersections',ob.name,len(hits),flush=True)
    assert not hits,ob.name
print('No skin intersections with room props.')
