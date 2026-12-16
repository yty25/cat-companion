# Use the evaluated deformed cage and the *same* hairs for each pose,
# including strands that bridge the upper eyelid and brow. Bake sparse
# morph deltas for the lightweight WebGL surface. Only the export session
# is modified. The .blend retains editable subdivision and hair curves.
skin=bpy.data.objects['Feline skin']
keys=skin.data.shape_keys.key_blocks
def snapshot():
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    return read(obj.evaluated_get(dep).data.attributes['position'].data,'vector',3).reshape(-1,5,3)
def freeze(o):
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    return bpy.data.meshes.new_from_object(o.evaluated_get(dep),preserve_all_data_layers=True,depsgraph=dep)
assert 'Relax.L' in keys and 'Relax.R' in keys
moving=idx<body_count
def lid_state(a,b):
    keys['Relax.L'].value=a;keys['Relax.R'].value=b
    bpy.context.view_layer.update()
# Single channel, intended to move both upper lids with a subtle offset.
lid_state(.85,.75)
hair_soft=snapshot()
delta=np.zeros_like(p)
delta[moving]=comb_web(hair_soft[idx[moving]])-p[moving]
shift=np.repeat(delta,2,axis=1).reshape(-1,3)
shift[np.linalg.norm(shift,axis=1)<1e-6]=0.
print('Max lock motion',np.linalg.norm(shift,axis=1).max(),flush=True)
assert .00075 < np.linalg.norm(shift,axis=1).max() < .01
skin.modifiers[0].levels=1
def pose_sample():
    bpy.context.view_layer.update()
    return read(skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices,'co',3)
soft=pose_sample()
lid_state(0,0)
flat=freeze(skin)
idle=read(flat.vertices,'co',3)
assert len(soft)==len(idle) and .002<np.linalg.norm(soft-idle,axis=1).max()<.01
skin.modifiers.clear()
skin.data=flat
def key10(o,co):
    o.shape_key_add(name='Basis',from_mix=False)
    key=o.shape_key_add(name='Relax',from_mix=False)
    key.data.foreach_set('co',np.ascontiguousarray(co,dtype=np.float32).ravel())
    key.value=0.
    o.data.update()
key10(skin,soft)
key10(ob,v+shift)
for suffix in 'RL':
    ear=bpy.data.objects['Pinna.'+suffix]
    baked=freeze(ear)
    ear.modifiers.clear()
    ear.data=baked
    ear.data.uv_layers.remove(ear.data.uv_layers['Follicle attachment'])
skin.data.uv_layers.remove(skin.data.uv_layers['Follicle attachment'])
# Three.js performs the same radial deformation on the shader; export
# unwarped pigment and UVs at rest, together with emissive base strength.
for suffix in 'LR':
    tree=bpy.data.objects['Eye.'+suffix].data.materials[0].node_tree
    tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    for port in (tex.inputs['Vector'],bs.inputs['Emission Strength']):
        for edge in list(port.links): tree.links.remove(edge)
    bs.inputs['Emission Strength'].default_value=.151
# Include synchronised supraorbital bristle movement in the same web preset.
brows=bpy.data.objects['Mystacial and brow whiskers']
def brow_state():
    bpy.context.view_layer.update()
    return read(brows.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices,'co',3)
lid_state(.85,.75)
brow_soft=brow_state()
lid_state(0.,0.)
assert .00018<np.max(np.linalg.norm(brow_state()-brow_soft,axis=1))<.001
brows.data=freeze(brows)
key10(brows,brow_soft)
