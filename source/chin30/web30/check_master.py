"""Check the final Chin 30 neutral master before preparing the in-memory web copy."""
from pathlib import Path
import hashlib,json
import bpy
import numpy as np

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify(master, manifest):
    folder=Path(__file__).resolve().parent
    assert sha(master.read_bytes())=='ae980cff352818a2cf0c27943a835704a0173ec1a224fb3ae84ddc46ed939adb'
    assert bpy.context.scene.name=='Companion | Chin 30'
    assert all(abs(key.value)<1.e-6 for key in bpy.data.objects['Feline skin'].data.shape_keys.key_blocks)
    assert len(manifest)==13 and manifest==json.loads((folder/'textures.json').read_text())
    assert sha((folder/'textures.json').read_bytes())=='9389cf0dc86b44f6abcbebfb6fa6f1c4a6374a16d2d600cc8c1db026a2bee414'
    def check(nodes,key,i,value):
        assert np.allclose(nodes[key].inputs[i].default_value,value,rtol=0,atol=1.e-6),(key,i)
    for suffix in 'LR':
        n=bpy.data.objects['Eye.'+suffix].data.materials[0].node_tree.nodes
        check(n,'Pupil return',2,.0064 if suffix=='L' else .0058)
        check(n,'Pupil return',1,.007)
        check(n,'Dew • Peripheral bounce',4,1.275)
        check(n,'Pool | Eyelid falloff',4,.307)
        check(n,'Pool | Eyelid falloff',2,.663)
        check(n,'Pool | Collarette',3,.79)
        check(n,'Pool | Collarette',4,.966)
        check(n,'Glaze | Storm grey','Saturation',.852)
        check(n,'Veil colour',1,(.685,.72,.88,1.))
    n=bpy.data.materials['Moist cornea'].node_tree.nodes
    check(n,'Pool | Ambient reflectance',1,.016)
    check(n,'Pool | Ambient reflectance',2,.0014)
    check(n,'Glossy BSDF',0,(.39,.448,.554,1.))
    data=bpy.data.objects['Combed undercoat and guard hairs'].data
    raw=np.empty((len(data.points),3),np.float32)
    data.attributes['position'].data.foreach_get('vector',raw.ravel())
    raw=raw.reshape(-1,5,3)
    proof=json.loads((folder/'fit.json').read_text())
    ids=np.asarray(proof['curve_indices'])
    assert len(ids)==2384 and ids.min()>=0 and ids.max()<len(raw) and np.all(np.diff(ids)>0)
    digest=sha(np.asarray(raw[ids],dtype='<f4').tobytes())
    assert digest==proof['corrected_f32_sha256'],(digest,proof['corrected_f32_sha256'])
    # The original correction packet is optional for a standalone rebuild.
    packet=master.with_name('excursions.npz')
    if packet.exists():
        assert sha(packet.read_bytes())=='98b2b4a3bfd5e52f188587d3ab7816ca29a68da28cd7f244ebccd2ca523b84c6'
        with np.load(packet,allow_pickle=False) as d:
            assert np.array_equal(ids,d['ids'])
            old=d['orig']
            desired=old.copy()
            desired[:,1:]+=d['new'][:,1:]-old[:,1:]
            assert np.all(np.any(old!=desired,axis=(1,2)))
            assert np.array_equal(old[:,0],desired[:,0])
            assert np.max(np.abs(desired-raw[ids]))<2.e-7
            print('Neck controls compared to original fit packet',len(ids))
    print('Chin 30 master: 2384 corrected strands, 21 iris and corneal material values, 13 known textures')
    return dict(neck_corrected=len(ids),neck_f32_sha256=digest,clarity_values_verified=21)
