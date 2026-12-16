"""Blender 4.5.17 LTS, neutral master. No writes to the input or live site."""
from pathlib import Path
import hashlib
import json
import os
import runpy
import tempfile
import struct

import bpy
import numpy as np

here = Path(__file__).resolve().parent
models = Path(os.environ.get('MODELS', here.parents[2]/'public/models')).resolve()
output = Path(os.environ.get('OUTPUT_DIR', here)).resolve()
source = Path(bpy.data.filepath).resolve()
assert bpy.app.background and bpy.app.version[:3] == (4,5,17)
assert not source.is_relative_to(models) and not output.is_relative_to(models)
assert source.is_file() and source.suffix == '.blend'
assert all(k.value == 0. for k in bpy.data.objects['Feline skin'].data.shape_keys.key_blocks)
assert not bpy.data.objects['Gaze Target']['Follow']
sha = lambda b: hashlib.sha256(b).hexdigest()
dig = sha(source.read_bytes())
assert dig == os.getenv('INPUT_SHA256', dig), 'Unexpected input master'
os.environ['INPUT_SHA256'] = dig
output.mkdir(exist_ok=True, parents=True)
expected = {
    'full.glb':'841727e69b6937227721f3241dbc9555a8936593bc63fb40892673dae8af35c9',
    'fur.bin':'10941865e0f9ca26b62af9ee0730b3e606d9472fbd93384f2b4e449f9c6f000b',
    'motion.bin':'433ac8fbdd595a0b0a88bd430a1090fbb2783096a6c38a32cc24a5bae35e8fd2',
    'light.bin':'6a19b5079df5809c26d61dbdc0b09cf190c3e781f029df37554b941638c2070a',
}

def previous(key):
    data = (models/('companion-window40-' + key)).read_bytes()
    assert sha(data) == expected[key], 'Unexpected reference ' + key
    return data

def compare_fur():
    ref = previous('fur.bin')
    data = Path('companion-prism42-fur.bin').read_bytes()
    record = json.loads(Path('fur.json').read_text())
    n = record['strands']
    start = record['neutral']['strand_linear_rgba_byte_offset']
    assert n == 546291 and start == n * 5 * 16
    assert len(data) == len(ref) == n * 96
    assert record['master_sha256'] == dig and record['neutral']['sha256'] == sha(data)
    # Exposure depends only on point locations. This checks all five samples and radii.
    assert memoryview(data)[:start] == memoryview(ref)[:start], 'Groom geometry changed; regenerate exposure'
    assert len(previous('light.bin')) == n * 4
    old, new = (np.frombuffer(b, '<f4', offset=start).reshape(n, 4) for b in (ref, data))
    assert np.array_equal(old[:,3], new[:,3])
    assert np.all(np.isfinite(new)) and np.min(new) >= 0.
    changed = np.flatnonzero(np.any(old != new, axis=1))
    if len(changed):
        assert changed.max() < 509091, 'Unexpected ear tint edits'
    shifts = Path('companion-prism42-relax.bin').read_bytes()
    assert record['relax']['sha256'] == sha(shifts)
    moved = np.frombuffer(shifts,'<f4').reshape(n, 15)
    indices = np.flatnonzero(np.any(moved != 0, axis=1)).astype('<u4')
    motion = previous('motion.bin')
    assert len(indices) == 32955
    assert indices.tobytes()+moved[indices].tobytes() == motion
    restored = np.zeros_like(moved)
    restored[np.frombuffer(motion,'<u4',len(indices))] = np.frombuffer(
        motion,'<f4',offset=indices.nbytes).reshape(-1,15)
    assert np.array_equal(restored, moved), 'Shared displacement mismatch'
    return dict(strands=n, points=n*5, unchanged_position_radius_sha256=sha(data[:start]),
                changed_tints=int(len(changed)), moved_strands=len(indices),
                sparse_motion_exact=True, exposure_input_unchanged=True)

def streams(data):
    assert struct.unpack_from('<4sII', data, 0) == (b'glTF', 2, len(data))
    size = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20+size])
    packed = memoryview(data)[28+size:]
    assert len(packed) == doc['buffers'][0]['byteLength']
    blocks = {}
    for i, v in enumerate(doc['bufferViews']):
        start = v['byteOffset']
        blocks[i] = sha(packed[start:start+v['byteLength']])
    textures = {im['name']:blocks.pop(im['bufferView']) for im in doc['images']}
    # PNG lengths may differ. Compare each stream independently of offsets.
    layout = {k:v for k,v in doc.items() if k not in ('asset','buffers','bufferViews')}
    for scene in layout['scenes']:
        scene.pop('name')
    return layout, blocks, textures

def compare_mesh():
    ref, streams_ref, old = streams(previous('full.glb'))
    data = Path('companion-prism42-full.glb').read_bytes()
    current, streams_new, new = streams(data)
    info = json.loads(Path('full.json').read_text())
    assert info['master_sha256'] == dig and info['sha256'] == sha(data)
    assert current == ref and streams_ref == streams_new
    assert old.keys() == new.keys() and len(new) == 12
    changed = sorted(k for k in new if new[k] != old[k])
    assert set(changed) <= {'eye-L','eye-R','portrait-mask'}
    return dict(meshes=info['meshes'], triangles=info['triangles'],
                unchanged_non_image_blocks=len(streams_ref), changed_textures=changed)

def build():
    runpy.run_path(str(here/'coat.py'))
    runpy.run_path(str(here/'mesh.py'))
    coat, mesh = compare_fur(), compare_mesh()
    names = ['companion-prism42-full.glb','companion-prism42-fur.bin']
    files = {name:sha(Path(name).read_bytes()) for name in names}
    shared = {'companion-window40-'+k:expected[k] for k in ('light.bin','motion.bin')}
    report = dict(master_sha256=dig, mesh=mesh, coat=coat, exported=files, reused=shared)
    assert sha(source.read_bytes()) == dig
    Path('compatibility.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    for name in names + ['full.json', 'fur.json', 'compatibility.json']:
        Path(name).replace(output / name)
    print('EXPORT_OK', mesh, coat, flush=True)

cwd = Path.cwd()
previous_output = os.environ.get('OUTPUT_DIR')
with tempfile.TemporaryDirectory(dir=output) as tmp:
    os.environ['OUTPUT_DIR'] = tmp
    os.chdir(tmp)
    try:
        build()
    finally:
        os.chdir(cwd)
        if previous_output is None:
            os.environ.pop('OUTPUT_DIR', None)
        else:
            os.environ['OUTPUT_DIR'] = previous_output
