import bpy
from pathlib import Path
from mathutils import Vector
dest=Path(__file__).resolve().parent
scene=bpy.context.scene
cam=scene.camera
scene.cycles.samples=156
scene.cycles.adaptive_min_samples=24
scene.cycles.adaptive_threshold=.015
scene.cycles.denoising_prefilter='ACCURATE'
scene.render.use_persistent_data=True
scene.render.resolution_percentage=100
scene.render.resolution_x=960;scene.render.resolution_y=740
def render(name,target,offset,span):
    cam.location=Vector(target)+Vector(offset)
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    scene.render.filepath=str(dest/(name+'.png'))
    bpy.ops.render.render(write_still=True)
sk=bpy.data.objects['Feline skin']
sk['Daylight']=.375;sk['Dusk']=.038
for k,r in zip('LR',(.105,.084)):sk.data.shape_keys.key_blocks['Relax.'+k].value=r
sk.update_tag()
render('front',(.0,-.215,.271),(0,-.9,.006),.24)
render('cheek',(.0,-.221,.272),(.46,-.72,.034),.197)
render('ruff',(.0,-.215,.227),(0,-.9,.006),.247)
