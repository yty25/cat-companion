"""Light the two corneas from a single pair of glossy ceiling strips."""
from pathlib import Path
import runpy,bpy
helpers=runpy.run_path(str(Path(__file__).with_name('cove.py')))
strips=helpers['strips'];optical=helpers['optical']
o=bpy.data.objects
film=helpers['film']
a=o['Feline skin']
a['GazeX']=.55;a['GazeZ']=-.56;a['Convergence']=.35
for ob in o:
    if ob.name.startswith(('Window •','Bounce •','Side light •','Reading lamp •','Ceiling | small spot','Window |','Wall |','Ceiling | far lamp')):
        ob.visible_glossy=False
film['MULTIPLY.001'].inputs[1].default_value=0
film['MULTIPLY.004'].inputs[1].default_value=0
film['POWER.002'].inputs[1].default_value=3.7
a['Daylight']=.376
a.update_tag()
strips((-1.485,-.265,1.85),-40,.209,17.,.424)
optical(.36,.076,.0082,1.16,.20)
for side in 'LR':
    n=o['Eye.'+side].data.materials[0].node_tree.nodes
    n['Window | Shallow return'].inputs[1].default_value=.0019 if side=='R' else .0032
    n['Window | Arc'].inputs[1].default_value=.083
    n['Window | Sky transmission'].inputs[1].default_value=.12
    n['Pupil | MULTIPLY.002'].inputs[1].default_value=.19
    n['Pool | Eyelid falloff'].inputs[4].default_value=.57 if side=='L' else .34
    if side=='L':
        n['Veil colour'].inputs[1].default_value=(1.245,.767,.674,1.)
        n['Dusk attenuation'].inputs[2].default_value=.68
    else:
        n['Window | Arc'].inputs[2].default_value=.321
        n['Pool | Side light'].inputs[4].default_value=1.086
bpy.context.view_layer.update()
