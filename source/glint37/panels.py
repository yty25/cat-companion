"""Matched light sweep with the same corneas, camera, pupil and gaze controls."""
import bpy,os
from mathutils import Vector
from pathlib import Path
d=Path(__file__).resolve().parent
s=bpy.context.scene;c=s.camera
s.cycles.samples=96;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.012
s.cycles.denoising_prefilter='ACCURATE';s.render.use_persistent_data=True
s.render.resolution_x=1344;s.render.resolution_y=760;s.render.resolution_percentage=100
c.data.type='ORTHO';c.data.dof.use_dof=False
skin=bpy.data.objects['Feline skin']
for key,l in zip('LR',(.105,.084)):skin.data.shape_keys.key_blocks['Relax.'+key].value=l
skin['Daylight']=.375;skin['Dusk']=.038;skin.update_tag()
window=bpy.data.objects['Area'];position=window.location.copy()
c.data.ortho_scale=.092
target=Vector((.0,-.237,.274))
c.location=target+Vector((0.,-.9,.006));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
if os.getenv('TEST'):
    s.render.resolution_percentage=56;s.cycles.samples=16;s.cycles.adaptive_min_samples=8
for name in ['day','shift','warm']:
 window.location=position.copy()
 if name=='shift':
    window.location.x+=.52
    window.location.z-=.18
 if name=='warm':
    for nm,energy,col in [('Area',8.5,(1.,.65,.341)),('Area.001',2.98,(.97,.87,.74)),('Area.002',1.55,(1.,.51,.18)),('Ivory card',.72,(1.,.75,.414))]:
        o=bpy.data.objects[nm];o.data.energy=energy;o.data.color=col
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.19
    skin['Dusk']=.85;skin['Daylight']=-.24;skin.update_tag()
 bpy.context.view_layer.update()
 s.render.filepath=str(d/(os.environ['TAG']+'-'+name+'.png'))
 bpy.ops.render.render(write_still=True)
