"""Regressions for real glossy-only reflection geometry and pivots, after save and reload."""
import bpy, numpy as np, json
from pathlib import Path
sc=bpy.context.scene;panes=list(bpy.data.collections['Window reflections • glossy only'].objects)
m=bpy.data.materials['Moist cornea']
assert 'Window highlight' in m.node_tree.nodes and len(m.node_tree.animation_data.drivers)==12
assert len(panes)==9
def readings():
    bpy.context.view_layer.update()
    def read(o):
        n=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='EMISSION')
        assert not o.visible_camera and not o.visible_diffuse and o.visible_glossy and not o.visible_shadow
        return np.array([*o.matrix_world.translation, n.inputs[1].default_value,*n.inputs[0].default_value[:3]])
    return np.array([read(o) for o in panes])
r=readings()
objects=bpy.data.objects
stats={}
for lamp in ('Area','Area.001','Ivory card'):
    target=objects[lamp];pos=target.location.copy();base=target.data.energy;color=target.data.color.copy()
    src=np.array([o.constraints[0].target==target for o in panes])
    target.location.x+=.161;target.data.energy=base*.4;target.data.color=(.6,.7,.8)
    new=readings()
    for node in m.node_tree.nodes:
        if node.type=="COMBXYZ":
            obj=bpy.data.objects[node.name]
            assert np.max(abs(np.array(obj.matrix_world.translation)-np.array([i.default_value for i in node.inputs])))<1.e-5
    assert np.max(abs(r[~src]-new[~src]))<1e-5
    assert np.max(abs((new[src,0]-r[src,0])-.134*.161))<1.e-5
    assert np.max(abs(new[src,3]/r[src,3]-.4))<1.e-5
    assert np.max(abs(new[src,4:]-[.6,.7,.8]))<1.e-5
    target.location=pos;target.data.energy=base;target.data.color=color
    assert np.max(abs(readings()-r))<1.e-5
    stats[lamp]=dict(panes=int(src.sum()),horizontal_change_mm=round(float(np.mean(new[src,0]-r[src,0]))*1000,3),energy_factor=.4,restored=True)
print('LIGHT TEST PASS',stats)
(Path(bpy.data.filepath).parent/'gaze14-reflection.json').write_text(json.dumps(stats,indent=2)+'\n')
