"""Generate independent views of the neutral master with moving and fixed targets."""
import bpy
from pathlib import Path
from mathutils import Vector
dest=Path(__file__).resolve().parent
s=bpy.context.scene
cam=s.camera
o=bpy.data.objects
skin=o['Feline skin']
t=o['Gaze Target']
s.cycles.samples=74;s.cycles.adaptive_min_samples=19;s.cycles.adaptive_threshold=.016
s.render.use_persistent_data=True
s.render.resolution_percentage=100;s.render.resolution_x=960;s.render.resolution_y=740
def render(name,subject,offset,span):
    cam.location=Vector(subject)+Vector(offset)
    cam.rotation_euler=(Vector(subject)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    s.render.filepath=str(dest/(name+'.png'))
    bpy.ops.render.render(write_still=True)
centre=(o['Eye.L'].location+o['Eye.R'].location)*.5
def move(x,y,z):
    t['Follow']=1.
    t.location=centre+Vector((x,y,z))
    t.update_tag();bpy.context.view_layer.update()
skin['Daylight']=.375;skin['Dusk']=.038
for k,r in zip('LR',(.105,.084)):skin.data.shape_keys.key_blocks['Relax.'+k].value=r
skin.update_tag()
def face(name):render(name,(0.,-.215,.271),(0.,-.9,.006),.24)
face('front')
for label,x,z in [('left',-.097,.026),('right',.097,.026),('top',.009,.075),('near',.005,.007)]:
    move(x,-.69 if label!='near' else -.178,z)
    face(label)
move(.085,-.719,.033)
render('cheek',(.0,-.221,.272),(.46,-.72,.034),.197)
o['Studio • shadow floor'].visible_camera=False
render('side',(.0,-.211,.268),(.85,-.085,.018),.217)
o['Studio • shadow floor'].visible_camera=True
s.cycles.samples=46
render('standing',(.042,.055,.183),(.70,-.95,.23),.76)
skin['Daylight']=-.34;skin['Dusk']=.75;skin.update_tag()
for key in ['Area','Area.001','Area.002']:
    o[key].data.energy*=.42
    o[key].data.color=(1.,.76,.55)
s.world.node_tree.nodes['Background'].inputs[1].default_value*=.61
move(-.075,-.692,-.021)
face('dusk')
