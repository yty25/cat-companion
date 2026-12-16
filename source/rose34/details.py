from pathlib import Path
from mathutils import Vector
import os,bpy
s=bpy.context.scene;c=s.camera;d=Path(__file__).resolve().parent
s.cycles.samples=84;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.011
s.cycles.denoising_prefilter='ACCURATE';s.render.use_persistent_data=True
s.render.resolution_x=1344;s.render.resolution_y=760;s.render.resolution_percentage=100
target=Vector((.0005,-.259,.249))
c.data.type='ORTHO'; c.data.dof.use_dof=False
for name,dx,dz,span in [('pads',.065,.017,.093),('three',.515,-.119,.083),('detail',.006,.077,.043)]:
 c.data.ortho_scale=span
 c.location=target+Vector((dx,-.96,dz));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(d/(os.getenv('TAG','new')+'-'+name+'.png'))
 bpy.ops.render.render(write_still=True)
