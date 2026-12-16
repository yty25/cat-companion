"""Response to the amount of ambient light, separate from pupil dilation."""
import bpy
scene=bpy.context.scene;O=bpy.data.objects
film=bpy.data.materials['Moist cornea'].node_tree.nodes
for s in 'LR':
 n=O['Eye.'+s].data.materials[0].node_tree.nodes
 # Preserve the low ambient fill in the overhead test.
 rest=n['Pupil return'].inputs[2].default_value
 n['Pupil return'].inputs[2].default_value= .0205 if rest>.005 else rest
 n['Pupil return'].inputs[1].default_value=.0101
 n['Pool | Ambient gradient'].inputs[3].default_value=.835
 n['Pool | Ambient gradient'].inputs[4].default_value=1.17
 n['Pupil edge'].inputs[2].default_value=.372
 n['Silvery fibres'].inputs[1].default_value=.896
 n['Dusk attenuation'].inputs[1].default_value=-.622
 n['Pupil | MULTIPLY.002'].inputs[1].default_value= .419
 if 'Ceiling | far lamp' in O:
    n['Pupil | MULTIPLY.002'].inputs[1].default_value=.488
    n['Dusk attenuation'].inputs[2].default_value=.923
    n['Pupil return'].inputs[2].default_value=.00412
 if 'Door | interior' in O:
    n['Pupil return'].inputs[2].default_value= .0175
    n['Dusk attenuation'].inputs[2].default_value=1.43
    n['Pupil | MULTIPLY.002'].inputs[1].default_value= .594
 if 'Curtain | honey flax' in O:
    n['Dusk attenuation'].inputs[2].default_value=1.006
if 'Door | interior' in O:
 film['MULTIPLY.001'].inputs[1].default_value=2.3
 film['MULTIPLY.004'].inputs[1].default_value=.248
if 'Curtain | honey flax' in O:film['MULTIPLY.001'].inputs[1].default_value=.38
bpy.context.view_layer.update()
if 'Ceiling | far lamp' in O:
    skin=O['Feline skin']
    skin['GazeX']=.305
    skin['GazeZ']=-.218
    skin['Daylight']=.075
    skin['Convergence']=.31
    skin.update_tag()
    film['MULTIPLY.007'].inputs[1].default_value=1.11
    bpy.context.view_layer.update()
