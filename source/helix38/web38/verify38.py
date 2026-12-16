"""Check neutral geometry, hair and driver graphs before modifying the export session."""
from pathlib import Path
import hashlib
import json
import runpy
import bpy
import numpy as np

def digest(b):
    return hashlib.sha256(b).hexdigest()

def verify(master,manifest):
    here=Path(__file__).resolve().parent
    assert bpy.app.background and bpy.app.version[:3]==(4,5,17)
    assert digest(master.read_bytes())=='c1fe663b3049c942db08ea724a7e7b5340183e499070a7f543dfa99fba805c1f'
    assert bpy.context.scene.name=='Companion | Helix 38'
    assert not bpy.data.libraries and not bpy.data.movieclips and not bpy.data.texts
    assert not bpy.utils.blend_paths(packed=False,absolute=True)
    assert manifest==json.loads((here/'textures.json').read_text()) and len(manifest)==13
    assert digest((here/'textures.json').read_bytes())=='9389cf0dc86b44f6abcbebfb6fa6f1c4a6374a16d2d600cc8c1db026a2bee414'
    runpy.run_path(str(here/'fingerprints.py'))
    result=json.loads((here/'structure.json').read_text())
    signature=digest(json.dumps(result,sort_keys=True,separators=(',',':')).encode())
    print('Geometry, material and rig signature',signature,flush=True)
    assert signature=='870419741a1caeb35e83ab90c1ed6df8b30702623754b4d2b3eae0b7566de9e2'
    count=sum(len(result['iris_'+k]) for k in ('L','R','cornea'))
    assert count==383
    assert all(abs(k.value)<1e-6 for k in bpy.data.objects['Feline skin'].data.shape_keys.key_blocks)
    for side in 'LR':
        keys=bpy.data.objects['Tear meniscus.'+side].data.shape_keys
        assert len(keys.key_blocks)==5 and len(keys.animation_data.drivers)==4
        assert all(abs(k.value)<1e-6 for k in keys.key_blocks)
    coat=bpy.data.objects['Combed undercoat and guard hairs'].data
    raw=np.empty((509091,5,3),np.float32)
    col=np.empty((509091,4),np.float32)
    coat.attributes['position'].data.foreach_get('vector',raw.ravel())
    coat.attributes['root_tint'].data.foreach_get('color',col.ravel())
    assert np.isfinite(raw).all() and np.isfinite(col).all()
    with np.load(here/'neutral.npz',allow_pickle=False) as old:
        assert np.array_equal(raw[:,0],old['raw'][:,0])
        assert np.array_equal(col[:,3],old['col'][:,3])
        moved=np.any(raw!=old['raw'],axis=(1,2))
        recolored=np.any(col!=old['col'],axis=1)
    ids=np.asarray(json.loads((here/'fit.json').read_text())['curve_indices'])
    assert len(ids)==2384
    return dict(neck_checked=len(ids),neck_f32_sha256=digest(raw[ids].astype('<f4').tobytes()),
                iris_nodes_verified=count,source_signature=signature,reference_version=33,
                moved_body_strands=int(moved.sum()),tinted_body_strands=int(recolored.sum()),
                stable_body_roots=True,source_tear_drivers=8)
