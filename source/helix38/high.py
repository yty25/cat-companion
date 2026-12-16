"""Adjust the off-camera light sources in the raised portrait only."""
import bpy,math
from mathutils import Vector
o=bpy.data.objects
skin=o['Feline skin']
skin['Daylight']=.116;skin['Dusk']=.102
skin['Convergence']=.24
skin.update_tag()
for side in 'LR':
    n=o['Eye.'+side].data.materials[0].node_tree.nodes
    n['Glaze | Storm grey'].inputs[1].default_value=.716
    n['Pupil return'].inputs[2].default_value=.0051 if side=="R" else .0087
    n['Pool | Eyelid falloff'].inputs[4].default_value=.633 if side=="L" else .358
    n['Skylight | Iris bounce'].inputs[0].default_value=(.036,.049,.061) if side=='L' else (.007,.011,.018)
    n['Glass | Shadow'].inputs[1].default_value=-.239 if side=="L" else -.404
    n['Scattered light'].inputs[1].default_value=(.878,.893,.901,1.)
    n['Veil colour'].inputs[1].default_value=(1.08,.733,.559,1.)
    n['Pool | Ambient gradient'].inputs[4].default_value=1.05
# The large cool window is separated from the ceiling strip. Light falls off at its rounded rim.
def frost(name,color,power,falloff):
    tr=o[name].data.materials[0].node_tree;n=tr.nodes
    emit=next(c for c in n if c.type=='EMISSION')
    c=n.new('ShaderNodeTexCoord');c.location=(-920,150)
    delta=n.new('ShaderNodeVectorMath');delta.operation='DISTANCE';delta.location=(-730,150);delta.inputs[1].default_value=(.5,.5,.5)
    tr.links.new(c.outputs['Generated'],delta.inputs[0])
    f=n.new('ShaderNodeMapRange');f.interpolation_type='SMOOTHERSTEP';f.location=(-500,150)
    f.inputs[1].default_value=falloff;f.inputs[2].default_value=.664
    f.inputs[3].default_value=power;f.inputs[4].default_value=0.
    tr.links.new(delta.outputs[1],f.inputs[0])
    tr.links.new(f.outputs[0],emit.inputs[1])
    emit.inputs[0].default_value=(*color,1.)
    emit.location=(-230,150)
frost('Window | reflected sky',(.714,.767,.824),1.91,.039)
frost('Wall | reflected warmth',(.86,.401,.218),2.52,.16)
frost('Ceiling | far lamp',(1.,.866,.726),64.,.184)
frost('Ceiling | cove',(.95,.801,.696),86.2,.39)
frost('Ceiling | left',(1.,.88,.72),62.,.17)
film=bpy.data.materials['Moist cornea'].node_tree.nodes
film['MULTIPLY.006'].inputs[1].default_value=(27.8,1.,48.2)
film['MULTIPLY.007'].inputs[1].default_value=.732
film['MULTIPLY.001'].inputs[1].default_value=.028
film['Glossy BSDF'].inputs['Roughness'].default_value=.060
bpy.context.view_layer.update()
# Narrow the key in the pupil and add a warm bounce on the window-facing side.
n=o['Eye.L'].data.materials[0].node_tree.nodes
n['Pool | Ambient gradient'].inputs[3].default_value=1.213
n['Pool | Ambient gradient'].inputs[4].default_value=1.325
n['Dew • Peripheral bounce'].inputs[3].default_value=.885
n['Dew • Peripheral bounce'].inputs[4].default_value=1.55
n['Veil colour'].inputs[1].default_value=(1.04,.84,.77,1.)
film['MULTIPLY.006'].inputs[1].default_value=(22.2,1.,40.)
film['POWER.002'].inputs[1].default_value=3.1
# Strong overhead fill, which reaches the lower iris in this raised head pose.
for side in 'LR':
    n=o['Eye.'+side].data.materials[0].node_tree.nodes
    n['Mist | Sky taper'].inputs[3].default_value=.14 if side=='L' else .12
    n['Mist | Sky taper'].inputs[4].default_value=.05
bpy.context.view_layer.update()
