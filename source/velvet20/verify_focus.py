"""Check the native gaze controls on a saved neutral master. Does not write any files."""
import bpy
import numpy as np

skin = bpy.data.objects['Feline skin']
controls = ('GazeX','GazeZ','Daylight')
state = [skin[key] for key in controls]
assert state[:2] == [0., 0.]
lids = [skin.data.shape_keys.key_blocks['Relax.' + side] for side in 'LR']
lid_state = [k.value for k in lids]
trees = [bpy.data.objects['Eye.' + side].data.materials[0].node_tree for side in 'LR']
for tree in trees:
    nodes = tree.nodes
    assert {link.to_node.name for link in nodes['Look | Sample'].outputs[0].links} == {'Iris | SUBTRACT','Iris | ADD'}
    assert np.allclose(nodes['Look | UV range'].inputs[1].default_value, (.08,.06,0))
    assert all(curve.driver.type == 'AVERAGE' for curve in tree.animation_data.drivers if 'Look |' in curve.data_path)

def stable_geometry():
    dg = bpy.context.evaluated_depsgraph_get()
    coords = []
    for obj in [skin] + [bpy.data.objects[name+'.'+side] for side in 'LR' for name in ('Eye','Corneal film','Tear meniscus')]:
        ev = obj.evaluated_get(dg)
        a = np.empty(len(ev.data.vertices)*3, dtype=np.float32)
        ev.data.vertices.foreach_get('co',a)
        coords.extend([a,np.asarray(ev.matrix_world).ravel()])
    return np.concatenate(coords)

def set_state(values):
    for key,v in zip(controls,values):
        skin[key] = v
    skin.update_tag()
    bpy.context.view_layer.update()
    for tree in trees:
        actual = [tree.nodes[n].outputs[0].default_value for n in ('Look | GazeX','Look | GazeZ','Daylight')]
        assert np.allclose(values,actual,atol=1e-6), (values,actual)
        assert all(c.driver.is_valid for c in tree.animation_data.drivers)

try:
    for relaxed in (0.,.66):
        for k in lids:
            k.value = relaxed
        set_state([0.,0.,0.])
        fixed = stable_geometry()
        for values in [(-1.,0.,0.), (1.,0.,0.), (0.,1.,0.), (-1.,-1.,-1.),
                        (1.,1.,1.), (.55,-.40,.175), (.30,-.65,-.69), (0.,0.,0.)]:
            set_state(values)
            assert np.allclose(fixed,stable_geometry(),rtol=0,atol=1e-7)
finally:
    for k,v in zip(lids,lid_state):
        k.value = v
    set_state(state)
print('PASS: both iris materials, 16 focus / lid cases. Skin and optical shells stationary. Original values restored.')
