"""Regression test for the native near-focus controller. Open the master, then run this file.
Does not save a file. Restores the incoming pose. Uses bpy and Blender's bundled NumPy.
"""
import bpy
import numpy as np

def verify_convergence():
    obs = bpy.data.objects
    skin = obs['Feline skin']
    names = ['GazeX','GazeZ','Daylight','Convergence']
    original = [skin[k] for k in names]
    assert original[-1] == 0.
    rng = skin.id_properties_ui('Convergence').as_dict()
    assert rng['min']==0 and rng['max']==1 and rng['default']==0
    lids = [skin.data.shape_keys.key_blocks['Relax.'+s] for s in 'LR']
    relaxed = [b.value for b in lids]
    trees = [obs['Eye.'+s].data.materials[0].node_tree for s in 'LR']
    values = ['Look | GazeX','Look | GazeZ','Daylight','Look | Near focus']
    def source(n,i):
        assert n.inputs[i].is_linked
        return n.inputs[i].links[0].from_node
    for tree, sign in zip(trees,[1.,-1.]):
        nodes = tree.nodes
        bias = nodes['Look | Vergence offset']
        assert bias.operation=='MULTIPLY_ADD' and not bias.use_clamp
        assert source(bias,0)==nodes['Look | Near focus'] and source(bias,2)==nodes['Look | GazeX']
        assert np.isclose(bias.inputs[1].default_value, -.5*sign)
        xyz = nodes['Look | Direction']
        scale = nodes['Look | UV range']
        assert source(xyz,0)==bias and source(xyz,1)==nodes['Look | GazeZ']
        assert scale.operation=='MULTIPLY' and source(scale,0)==xyz
        assert np.allclose(scale.inputs[1].default_value,(.08,.06,0))
        sample = nodes['Look | Sample']
        assert sample.operation=='SUBTRACT' and source(sample,0)==nodes['Eye plane'] and source(sample,1)==nodes['Focus • Manual to target'] and source(source(sample,1),1)==scale
        assert {link.to_node.name for link in sample.outputs[0].links}=={'Iris | SUBTRACT','Iris | ADD'}
        f = [c for c in tree.animation_data.drivers if 'Look | Near focus' in c.data_path]
        assert len(f)==1 and f[0].driver.type=='AVERAGE'
        target = f[0].driver.variables[0].targets[0]
        assert target.id==skin and target.data_path=='["Convergence"]'

    def apply(parameters):
        for key,val in zip(names,parameters):
            skin[key]=val
        skin.update_tag()
        bpy.context.view_layer.update()
        dx = []
        for tree in trees:
            nodes=tree.nodes
            actual = [nodes[key].outputs[0].default_value for key in values]
            assert np.allclose(actual,parameters,atol=1.e-6)
            assert all(curve.driver.is_valid for curve in tree.animation_data.drivers)
            factor=nodes['Look | Vergence offset'].inputs[1].default_value
            dx.append(.08*(actual[0]+factor*actual[3]))
        assert np.isclose(np.mean(dx), .08*parameters[0])
        assert np.isclose(dx[1]-dx[0], .08*parameters[3])
        if parameters[3]>0:
            assert dx[0]<.08*parameters[0]<dx[1]

    def mesh_state():
        dg=bpy.context.evaluated_depsgraph_get()
        coords=[]
        for obj in [skin]+[obs[p+s] for s in 'LR' for p in ('Eye.','Corneal film.','Tear meniscus.')]:
            ev=obj.evaluated_get(dg)
            a=np.empty(3*len(ev.data.vertices),np.float32)
            ev.data.vertices.foreach_get('co',a)
            coords.extend([a,np.asarray(ev.matrix_world).ravel()])
        return np.concatenate(coords)

    cases = [(0.,0.,0.,0.), (0.,0.,0.,.25), (0.,0.,0.,1.), (-1.,1.,1.,1.),
             (1.,-1.,-1.,1.), (.56,-.46,.22,.64), (.23,-.58,-.62,.29),
             (.46,.73,.28,.64), (0.,0.,0.,0.)]
    try:
        for openings in [(0.,0.),(.74,.63)]:
            for lid,val in zip(lids,openings):
                lid.value=val
            apply(cases[0])
            fixed=mesh_state()
            for case in cases:
                apply(case)
                assert np.allclose(openings,[k.value for k in lids],atol=1.e-6)
                assert np.allclose(fixed,mesh_state(),rtol=0.,atol=1.e-7)
    finally:
        for lid,val in zip(lids,relaxed):
            lid.value=val
        apply(original)
    print('PASS: 18 convergence cases. Opposed horizontal steering, shared vertical axis, day/night, asymmetrical lids, fixed corneal shells, reset.')

verify_convergence()
