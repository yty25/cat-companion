"""Photographic turn study. Camera orbit only. No interpolation of the rendered images."""
from pathlib import Path
import math,bpy
from mathutils import Vector
d=Path(__file__).resolve().parent/'orbit'
s=bpy.context.scene
c=s.camera
o=bpy.data.objects
o['Studio • shadow floor'].visible_camera=False
sk=o['Feline skin'];sk['Daylight']=.115;sk['Dusk']=.058
for side,amount in zip('LR',[.091,.072]):sk.data.shape_keys.key_blocks['Relax.'+side].value=amount
sk.update_tag()
c.data.type='ORTHO';c.data.ortho_scale=.222;c.data.dof.use_dof=False
s.render.use_persistent_data=True
s.render.resolution_x=880;s.render.resolution_y=770;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.cycles.samples=22;s.cycles.adaptive_min_samples=9;s.cycles.adaptive_threshold=.027
s.cycles.denoising_prefilter='ACCURATE'
for i in [0,6,-6,11,-11]+[j for j in range(-11,12) if abs(j) not in (0,6,11)]:
 a=math.radians(7*i)
 t=Vector((.0,-.210-.0035*abs(math.sin(a)),.267))
 c.location=t+Vector((.94*math.sin(a),-.94*math.cos(a),.058))
 c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(d/('%02d.png'%(11+i)))
 bpy.ops.render.render(write_still=True)
