"""Replay all interior settings in an independently opened file with script execution disabled."""
import bpy,numpy as np,json
from pathlib import Path
s=bpy.data.objects['Feline skin']
lamp=bpy.data.objects['Area'].data
t=bpy.data.materials['Moist cornea'].node_tree
trees=[bpy.data.objects['Eye.'+n].data.materials[0].node_tree for n in 'LR']
original=s['Dusk'],s['Daylight'],s['GazeX'],s['GazeZ'],s['Convergence'],lamp.color.copy()
def verify(d,day,x,z,v,c):
 s['Dusk']=d;s['Daylight']=day;s['GazeX']=x;s['GazeZ']=z;s['Convergence']=v
 lamp.color=c;s.update_tag();bpy.context.view_layer.update()
 actual=[i.default_value for i in t.nodes['Window light colour'].inputs[:3]]
 assert np.allclose(c,actual,atol=1.e-6)
 assert t.nodes['Window highlight'].inputs[0].links[0].from_node==t.nodes['Window light colour']
 for tr in [t]+trees:assert all(h.driver.is_valid for h in tr.animation_data.drivers)
 for tr in trees:
    got=[tr.nodes[k].outputs[0].default_value for k in ['Interior light','Daylight','Look | GazeX','Look | GazeZ','Look | Near focus']]
    assert np.allclose(got,[d,day,x,z,v],atol=1.e-6)
    for i in ['Base Color','Emission Color']:
        assert tr.nodes['Principled BSDF'].inputs[i].links[0].from_node==tr.nodes['Deep blue grey']
try:
 for d in [0.,.16,.55,.96,1.]:
    for day in [-1.,0.,1.]:
        for c in [(1.,.527,.307),(.609,.751,1.)]:
            verify(d,day,2*d-1.,-day,d,c)
finally:verify(*original)
print('PASS 30 light colours / iris / focus settings plus restore',flush=True)
