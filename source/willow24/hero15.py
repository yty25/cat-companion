import bpy
from pathlib import Path
from mathutils import Vector
dest=Path(__file__).resolve().parent
scene=bpy.context.scene
cam=scene.camera
scene.cycles.samples=34
scene.render.use_persistent_data=True
scene.render.resolution_percentage=100
scene.render.resolution_x=960;scene.render.resolution_y=740
def render(name,target,offset,span):
    cam.location=Vector(target)+Vector(offset)
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    scene.render.filepath=str(dest/(name+'.png'))
    bpy.ops.render.render(write_still=True)
bpy.data.objects['Studio • shadow floor'].visible_camera=False
render('side',(.0,-.211,.268),(.85,-.085,.018),.217)
bpy.data.objects['Studio • shadow floor'].visible_camera=True
render('standing',(.042,.055,.183),(.70,-.95,.23),.76)
