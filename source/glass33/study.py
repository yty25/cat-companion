import bpy,os
from pathlib import Path
from mathutils import Vector
d=Path(__file__).parent
s=bpy.context.scene;c=s.camera
s.render.resolution_x=920;s.render.resolution_y=398;s.render.resolution_percentage=100
s.cycles.samples=int(os.environ.get('SAMPLES',24));s.cycles.adaptive_min_samples=12
s.cycles.denoising_prefilter='ACCURATE';s.render.use_persistent_data=True
target=Vector((.0,-.236,.2758))
c.data.type='ORTHO';c.data.ortho_scale=.080
c.location=target+Vector((0.,-.9,.006));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.dof.use_dof=False
skin=bpy.data.objects['Feline skin']
for mode in os.environ.get('LIGHTS','studio').split(','):
 if mode=='lamp':
    for nm,energy,col in [('Area',8.5,(1.,.65,.341)),('Area.001',2.98,(.97,.87,.74)),('Area.002',1.55,(1.,.51,.18)),('Ivory card',.72,(1.,.75,.414))]:
        o=bpy.data.objects[nm];o.data.energy=energy;o.data.color=col
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.19
    skin['Dusk']=.85;skin['Daylight']=-.24;skin.update_tag()
 if mode=='curious':
    skin['GazeX']=.4;skin['GazeZ']=.45;skin['Daylight']=.3;skin.update_tag()
 s.render.filepath=str(d/(os.getenv('TAG','before')+'-'+mode+'.png'))
 if os.getenv('MACRO'):s.render.filepath=str(d/'macro.png')
 bpy.ops.render.render(write_still=True)
