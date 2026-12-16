"""Local checks on the Glass 33 master before simplifying its materials."""
from pathlib import Path
import hashlib, json
import bpy
import numpy as np

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify(master,manifest):
    folder=Path(__file__).resolve().parent
    assert sha(master.read_bytes())=='050122927706794c68abef3813111953948984789df078c65ad6747665b8d3b7'
    assert bpy.context.scene.name=='Companion | Glass 33'
    assert all(abs(k.value)<1e-6 for k in bpy.data.objects['Feline skin'].data.shape_keys.key_blocks)
    assert len(manifest)==13 and manifest==json.loads((folder/'textures.json').read_text())
    assert sha((folder/'textures.json').read_bytes())=='9389cf0dc86b44f6abcbebfb6fa6f1c4a6374a16d2d600cc8c1db026a2bee414'
    checked=[]
    def check(key,i,value):
        assert np.allclose(n[key].inputs[i].default_value,value,rtol=0,atol=1e-6),(key,i)
        checked.append(key)
    for suffix in 'LR':
        n=bpy.data.objects['Eye.'+suffix].data.materials[0].node_tree.nodes
        left=suffix=='L'
        check('Pupil return',2,.0075 if left else .0079)
        check('Pupil return',1,.007)
        check('Dew • Peripheral bounce',4,1.275)
        check('Pool | Eyelid falloff',4,.683 if left else .738)
        check('Pool | Eyelid falloff',2,.71)
        check('Pool | Collarette',3,.79)
        check('Pool | Collarette',4,.966)
        check('Glaze | Storm grey','Saturation',.785)
        check('Veil colour',1,(.685,.72,.88,1.))
        check('Skylight | Iris bounce',0,(.040,.052,.069) if left else (.045,.056,.071))
        check('Glass | Shear',3,.136 if left else .154)
        check('Glass | Striae','W',.438 if left else 1.347)
        check('Glass | Striae','Scale',16.7)
        check('Glass | Scattered',1,.179 if left else .208)
        check('Glass | Shadow',1,-.198 if left else -.225)
        check('Dew • Stromal blur',1,.245)
        assert n['Deep blue grey'].inputs[0].links[0].from_node==n['Glass | Rim falloff']
        assert n['Glass | Rim falloff'].inputs[0].links[0].from_node==n['Skylight | Transmission']
    n=bpy.data.materials['Moist cornea'].node_tree.nodes
    check('Pool | Ambient reflectance',1,.016)
    check('Pool | Ambient reflectance',2,.0014)
    check('Glossy BSDF',0,(.39,.448,.554,1.))
    check('Glossy BSDF','Roughness',.054)
    check('POWER',1,5.7)
    check('POWER.002',1,3.48)
    check('Pool | Angled glass',3,.324)
    check('Pool | Angled glass',4,1.19)
    check('MULTIPLY',1,(11.35,1.,26.6))
    check('MULTIPLY.006',1,(36.,1.,64.))
    check('MULTIPLY.007',1,.0091)
    check('MULTIPLY.001',1,.142)
    assert len(checked)==44
    coat=bpy.data.objects['Combed undercoat and guard hairs'].data
    raw=np.empty((509091,5,3),np.float32)
    col=np.empty((509091,4),np.float32)
    coat.attributes['position'].data.foreach_get('vector',raw.ravel())
    coat.attributes['root_tint'].data.foreach_get('color',col.ravel())
    assert np.isfinite(raw).all() and np.isfinite(col).all()
    with np.load(folder/'neutral.npz',allow_pickle=False) as prev:
        old=prev['raw']
        oldcol=prev['col']
        assert np.array_equal(raw[:,:2],old[:,:2]) and np.array_equal(col[:,3],oldcol[:,3])
        moved=np.any(raw!=old,axis=(1,2))
        # Brow guards change the third control. Chest hairs only change the two tips.
        brows=np.any(raw[:,2]!=old[:,2],axis=1)
        chest=moved & ~brows
        obj=bpy.data.objects['Combed undercoat and guard hairs']
        world=np.empty_like(raw)
        obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.attributes['position'].data.foreach_get('vector',world.ravel())
        print('Regions',moved.sum(),brows.sum(),chest.sum(),world[chest,0,2].max(),flush=True)
        assert np.min(raw[brows,0,2])>.285 and np.max(world[chest,0,2])<.228
        recolored=np.any(col!=oldcol,axis=1)
        assert np.array_equal(moved,brows|chest) and moved.sum()==33636
        ids=np.flatnonzero(moved)
        assert sha(ids.astype('<i8').tobytes())=='6026647bda8a6ed7ef15c18b9bc8f7be83128f81eecad2fce1c63bd8b2266f4b'
        assert chest[[415074,100355,309599]].all()
        if (folder/'brows.npy').is_file():
            assert np.array_equal(np.load(folder/'brows.npy',allow_pickle=False),ids)
        assert brows.sum()==67 and chest.sum()==33569 and recolored.sum()==9233
        assert np.array_equal(raw[chest,:3],old[chest,:3])
        assert np.min(raw[recolored,0,2])>.282 and np.all(col[recolored,:3]<=oldcol[recolored,:3])
        idx=np.load(folder/'selection.npz',allow_pickle=False)['ids']
        def selected(mask):
            return np.isin(idx,np.flatnonzero(mask))
        np.savez(folder/'regions.npz',brows=selected(brows),chest=selected(chest),color=selected(recolored))
    ids=np.asarray(json.loads((folder/'fit.json').read_text())['curve_indices'])
    assert len(ids)==2384 and np.array_equal(raw[ids,0],old[ids,0])
    return dict(neck_checked=len(ids),neck_f32_sha256=sha(raw[ids].astype('<f4').tobytes()),
                clarity_values_verified=len(checked),moved=int(moved.sum()),brow_guards=int(brows.sum()),
                chest=int(chest.sum()),recolored=int(recolored.sum()),stable_root_and_first_control=True)
