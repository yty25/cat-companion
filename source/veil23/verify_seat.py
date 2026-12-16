from pathlib import Path
import bpy,math,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
assert s.name=='Companion | Window seat'
rig=bpy.data.objects['Pose study | Close portrait']
assert len(rig.pose.bones)==30 and s.camera.data.type=='PERSP'
assert s.camera.data.dof.use_dof and abs(s.camera.data.lens-31.55)<.0001
skin=bpy.data.objects['Feline skin']
assert skin.modifiers[0].object==rig
sub=skin.modifiers['Subdivision | editable cage']
for flag in [False,True]:
    sub.show_viewport=flag
    bpy.context.view_layer.update()
    m=skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    faces=[list(f.vertices) for f in m.polygons]
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],faces)
    pairs=sum(i<j and not set(faces[i]).intersection(faces[j]) for i,j in tree.overlap(tree))
    assert not pairs
res=[]
for eye in ['Eye.R','Eye.L']:
 ob=bpy.data.objects[eye].evaluated_get(bpy.context.evaluated_depsgraph_get())
 v=min(ob.data.vertices,key=lambda v:(ob.matrix_world@v.co-s.camera.location).length)
 pt=world_to_camera_view(s,s.camera,ob.matrix_world@v.co)
 res.append([round(pt.x*900),round(1200*(1.-pt.y))])
assert all(0<x<900 and 0<y<1200 for x,y in res)
print('Nook verified',len(rig.pose.bones),res)
for name in ['Side window','Side window, mullion','Light wall','Shade','Transom','Lower light']:
 pane=bpy.data.objects[name]
 assert pane.visible_glossy and not (pane.visible_camera or pane.visible_diffuse or pane.visible_shadow or pane.visible_transmission or pane.visible_volume_scatter)
 assert any(k.type=='EMISSION' and k.inputs[1].default_value>0 for k in pane.data.materials[0].node_tree.nodes)
print('Seat: camera and self-intersection checks passed; 6 new glossy reflectors.')
