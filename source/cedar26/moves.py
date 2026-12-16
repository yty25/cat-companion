"""Only the key position varies here. Pose, camera, pupil, room and white balance stay fixed."""
from pathlib import Path
import bpy,math
from mathutils import Vector
sc=bpy.context.scene
dest=Path(__file__).resolve().parent
cam=sc.camera
target=Vector((0,-.237,.2755))
cam.location=target+Vector((0,-.9,.006))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=.079
sc.render.resolution_x=700
sc.render.resolution_y=310
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.cycles.use_adaptive_sampling=True
sc.cycles.samples=32
sc.cycles.adaptive_min_samples=18
sc.cycles.adaptive_threshold=.021
sc.cycles.samples=36
sc.cycles.use_denoising=True
sc.cycles.denoising_prefilter='ACCURATE'
sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
lamp=bpy.data.objects['Area']
lamp.data.energy=25
lamp.data.size=.512
for name,turn in [('west',-63),('north',0),('east',63)]:
    theta=math.radians(turn)
    lamp.location=target+Vector((1.235*math.sin(theta),-1.235*math.cos(theta),.53))
    lamp.rotation_euler=(target-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    print('KEY',name,tuple(lamp.location),'PANE',tuple(bpy.data.objects['Window • opening'].matrix_world.translation),flush=True)
    sc.render.filepath=str(dest/(name+'.png'))
    bpy.ops.render.render(write_still=True)
