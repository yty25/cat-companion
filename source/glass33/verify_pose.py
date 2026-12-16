"""Open the posed .blend by itself, then verify the saved pose, including the subdivision."""
import bpy, numpy as np, json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sc=bpy.context.scene
o=bpy.data.objects
sk=o['Feline skin']
mod=sk.modifiers['Subdivision | editable cage']
assert mod.show_viewport and mod.show_render
rig=o['Pose study | look up']
assert sk.modifiers[0].object==rig
def overlaps():
    bpy.context.view_layer.update()
    m=sk.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    pts=[p.co[:] for p in m.vertices];faces=[tuple(f.vertices) for f in m.polygons]
    t=BVHTree.FromPolygons(pts,faces)
    return sum(1 for i,j in t.overlap(t) if i<j and set(faces[i]).isdisjoint(faces[j]))
mod.show_viewport=False
cage=overlaps()
mod.show_viewport=True
sm=overlaps()
assert not (sm or cage)
eye_positions=[]
for side in 'RL':
    eye=o['Eye.'+side].evaluated_get(bpy.context.evaluated_depsgraph_get())
    centre=eye.matrix_world@Vector(np.mean([v.co[:] for v in eye.data.vertices],0))
    xy=world_to_camera_view(sc,sc.camera,centre)
    eye_positions.append([round(xy.x*sc.render.resolution_x), round((1-xy.y)*sc.render.resolution_y)])
report=dict(study='Ceiling light',cage_intersections=cage,subdivided_intersections=sm,eye_centres_px=eye_positions,gaze_X=sk['GazeX'],gaze_Z=sk['GazeZ'],Daylight=sk['Daylight'],convergence=sk['Convergence'],pose_bones=len(rig.pose.bones),camera_elevation_deg=round(np.rad2deg(np.arcsin((sc.camera.rotation_euler.to_matrix()@Vector((0,0,1))).z)),3))
print(report)
Path(__file__).with_name('raised-check.json').write_text(json.dumps(report,indent=2)+'\n')
