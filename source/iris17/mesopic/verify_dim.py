import bpy, numpy as np, json
from pathlib import Path
skin=bpy.data.objects['Feline skin']
def state(v):
    skin['Daylight']=float(v)
    skin.update_tag();bpy.context.view_layer.update()
    for side in "LR":
        mat=bpy.data.objects['Eye.'+side].data.materials[0]
        nodes=mat.node_tree.nodes
        assert abs(nodes['Daylight'].outputs[0].default_value-v)<1.e-5
        assert abs(nodes['Pupil expansion'].inputs[1].default_value-.059)<1e-5
        assert abs(nodes['Dark adaptation'].inputs[1].default_value-.112)<1e-5
        assert len(nodes['Signed pupil shift'].outputs[0].links)==2
        assert len(nodes['Dark room iris energy'].outputs[0].links)==1
    radius=.296+(.13-.296)*max(v,0)-.059*min(v,0)
    return round(radius,4)
x=[-1.,-.78,-.5,0.,.12,.5,1.]
r=[state(t) for t in x]
assert (np.diff(r)<0).all() and r[0]<.423 and r[-1]>0
assert state(0.)==.296
print('BILATERAL CONTROL', list(zip(x,r)))
