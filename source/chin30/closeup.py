from pathlib import Path
from mathutils import Vector
import bpy,os,math
s=bpy.context.scene
s.render.use_persistent_data=True
s.cycles.samples=int(os.getenv("DETAIL",88));s.cycles.adaptive_min_samples=16;s.cycles.adaptive_threshold=.016
s.cycles.denoising_prefilter='ACCURATE'
cam=s.camera;cam.data.type='ORTHO';cam.data.dof.use_dof=False
s.render.resolution_percentage=100;s.render.resolution_x=920;s.render.resolution_y=620
d=Path(__file__).resolve().parent
for key,pivot,deg,span,tilt in [('mouth',(0.,-.248,.246),0.,.093,2.2),('jaw',(.009,-.244,.246),53.,.098,-5.1)]:
    a=math.radians(deg)
    cam.location=Vector(pivot)+Vector((math.sin(a),-math.cos(a),math.tan(math.radians(tilt))))
    cam.rotation_euler=(Vector(pivot)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    s.render.filepath=str(d/(key+os.getenv('TAG','')+'.png'))
    bpy.ops.render.render(write_still=True)
