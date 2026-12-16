"""Export the complete render meshes of Window 40, with their evaluated lid pose."""
import hashlib
import json
from pathlib import Path
import struct

import bpy
import numpy as np

DEST = Path(__file__).resolve().parent
MASTER = 'eb272515fbb7e1809e8c8af6772c029a12c5a38a076d337e3262963ac3783dac'
RELAX = {'Relax.L': .85, 'Relax.R': .75}
FILE = 'companion-window40-full.glb'
sha = lambda data: hashlib.sha256(data).hexdigest()
assert bpy.app.background and bpy.app.version[:3] == (4, 5, 17)
assert sha(Path(bpy.data.filepath).read_bytes()) == MASTER
assert not (bpy.data.libraries or bpy.data.texts or bpy.data.movieclips)
assert not bpy.utils.blend_paths(packed=False, absolute=True)
cat = bpy.data.collections['Feline']
parts = [o for o in cat.objects if o.type == 'MESH' and not o.hide_render]
assert len(parts) == 34 and all(o.visible_get() for o in parts)
assert all(o.name != 'Directional guard coat' for o in parts)
levels = {}
for o in parts:
    for mod in o.modifiers:
        mod.show_viewport = mod.show_render
        if mod.type == 'SUBSURF':
            mod.levels = mod.render_levels
            levels[o.name] = mod.render_levels
assert levels == {'Pinna.R': 2, 'Pinna.L': 2, 'Feline skin': 2}
keys = cat.objects['Feline skin'].data.shape_keys.key_blocks

def values(collection, key, size, dtype='<f4'):
    out = np.empty((len(collection), size), dtype=dtype)
    collection.foreach_get(key, out.ravel())
    return out

def axes(a):
    return np.ascontiguousarray(a[..., [0, 2, 1]] * np.array([1, 1, -1], '<f4'))

def capture(soft):
    for name, amount in RELAX.items():
        keys[name].value = amount if soft else 0.
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    result = {}
    for o in parts:
        ev = o.evaluated_get(deps)
        m = ev.data
        p = axes(values(m.vertices, 'co', 3))
        n = axes(values(m.corner_normals, 'vector', 3))
        vi = values(m.loops, 'vertex_index', 1, '<i4').ravel()
        assert len(vi) == len(n)
        assert np.array_equal(np.unique(vi), np.arange(len(p)))
        assert np.max(abs(np.linalg.norm(n, axis=1)-1)) < .0001
        record = dict(pos=p, normal=n, vi=vi)
        if not soft:
            mat = np.asarray(ev.matrix_world, dtype='<f4')
            assert np.allclose(mat[:3, :3], np.eye(3))
            record['offset'] = axes(mat[:3, 3])
            record['uv'] = {}
            for layer in m.uv_layers:
                uv = values(layer.data, 'uv', 2)
                uv[:, 1] = 1 - uv[:, 1]
                record['uv'][layer.name] = uv
            record['color'] = {}
            for layer in m.color_attributes:
                assert layer.domain == 'POINT'
                record['color'][layer.name] = values(layer.data, 'color', 4)
            record['tri'] = values(m.loop_triangles, 'loops', 3, '<i4')
            record['slots'] = values(m.loop_triangles, 'material_index', 1, '<i4').ravel()
            record['mats'] = [mat.name for mat in m.materials]
        result[o.name] = record
    return result

base, posed = capture(False), capture(True)
print('Captured', sum(len(s['tri']) for s in base.values()), 'triangles')
for name, rest in base.items():
    assert np.array_equal(rest['vi'], posed[name]['vi'])
    diff = np.linalg.norm(rest['pos']-posed[name]['pos'], axis=1).max()
    if diff:
        print('Pose', name, diff)

# The viewer computes the eye response. Reflectance constants follow the
# existing viewer materials. Source images remain byte-for-byte native.
doc = dict(asset=dict(version='2.0', generator='Cat Companion / Window 40',
                      extras=dict(revision=40, source='Window 40', renderMeshes=True)),
           scene=0, scenes=[dict(name=bpy.context.scene.name, nodes=list(range(len(parts))))],
           extensionsUsed=['KHR_materials_specular', 'KHR_materials_clearcoat'],
           buffers=[], bufferViews=[], accessors=[], meshes=[], materials=[], textures=[],
           nodes=[], images=[], samplers=[
               dict(minFilter=9987, magFilter=9729, wrapS=s, wrapT=t)
               for s, t in [(10497,10497), (33071,33071), (10497,33071)]])
binary = bytearray()
def attach(data, **fields):
    doc['bufferViews'].append(dict(buffer=0, byteOffset=len(binary), byteLength=len(data), **fields))
    binary.extend(data)
    binary.extend(bytes(-len(data) % 4))
    return len(doc['bufferViews']) - 1

def attribute(a, bounds=False):
    indices = a.ndim == 1
    a = np.ascontiguousarray(a, dtype=('<u4' if a.max() >= 65535 else '<u2') if indices else '<f4')
    assert np.isfinite(a).all()
    view = attach(a.tobytes(), target=34963 if indices else 34962)
    meta = dict(bufferView=view, count=len(a), type='SCALAR' if indices else 'VEC'+str(a.shape[1]),
                componentType={np.dtype('<u4'):5125,np.dtype('<u2'):5123,np.dtype('<f4'):5126}[a.dtype])
    if bounds:
        meta.update(min=a.min(axis=0).tolist(), max=a.max(axis=0).tolist())
    doc['accessors'].append(meta)
    return len(doc['accessors'])-1

imgs = {}
def material(name, rough, spec, color=None, image=None, sampler=0, coat=None, iris=False):
    pbr = dict(metallicFactor=0, roughnessFactor=rough)
    ext = dict(KHR_materials_specular=dict(specularFactor=spec))
    mat = dict(name=name, pbrMetallicRoughness=pbr, doubleSided=True, extensions=ext)
    if image:
        im = bpy.data.images[image]
        assert im.packed_file and not im.is_dirty and image not in imgs
        data = im.packed_file.data
        imgs[image] = sha(data)
        idx = len(doc['textures'])
        doc['images'].append(dict(name=Path(image).stem, bufferView=attach(data),
                                  mimeType='image/png' if image.endswith('.png') else 'image/jpeg'))
        doc['textures'].append(dict(source=idx, sampler=sampler))
        pbr['baseColorTexture'] = dict(index=idx)
        if iris:
            mat.update(emissiveTexture=dict(index=idx), emissiveFactor=[.151]*3)
    if coat:
        ext['KHR_materials_clearcoat'] = dict(clearcoatFactor=coat[0], clearcoatRoughnessFactor=coat[1])
    if color:
        pbr['baseColorFactor'] = list(color)
        if color[-1] < 1:
            mat.update(alphaMode='BLEND', doubleSided=False)
    doc['materials'].append(mat)

material('mask', .91, .38, image='portrait-mask.png')
material('lid', .53, .34, (.014,.007,.008,1))
material('saddle', .91, .38, image='saddle-fit.png', sampler=2)
for name in ('fore-left','stockings','hind-left','fore-right','hind-right','brush'):
    material(name, .91, .38, image=name+'.jpg', sampler=0 if name=='stockings' else 2)
for side, tag in [('R','right'), ('L','left')]:
    material('Iris from portrait '+side, .64, .012, image='eye-'+side+'.png',
             sampler=1, iris=True, coat=(.012,.26))
    material('pinna-'+tag, .91, .38, image='pinna-'+tag+'.png')
material('ear shadow', .86, .38, (.054,.023,.018,1))
material('toe pads', .84, .38, (.40,.22,.20,1))
material('nose leather', 1, .78)
material('naris', .59, .40, (.172,.045,.053,1))
material('lip line', .845, .20)
material('vibrissae', .72, .29, (.396,.367,.333,1))
material('Lacrimal margin', .108, .98, (.029,.013,.014,1), coat=(.95,.052))
material('Moist cornea', .075, .95, (.04,.06,.08,.014))
mat_ids = {m['name']:i for i,m in enumerate(doc['materials'])}
assert set(imgs) == set(bpy.data.images.keys()) - {'strand.png'}

report = {}
proof = []
for name, r in base.items():
    soft = posed[name]
    pos, normal = r['pos'], r['normal']
    delta = soft['pos']-pos
    dn = soft['normal']-normal
    moving = np.any(delta)
    obj = dict(name=name, primitives=[])
    if moving:
        obj.update(weights=[0.], extras=dict(targetNames=['Relax']))
    faces = r['tri']
    stats = dict(render_vertices=len(pos), triangles=len(faces), gltf_vertices=0,
                 materials={}, uv_layers=list(r['uv']), color_layers=list(r['color']))
    if moving:
        stats.update(relax_max_mm=float(np.linalg.norm(delta,axis=1).max()*1000))
    for slot, label in enumerate(r['mats']):
        corners = faces[r['slots']==slot].ravel()
        if not len(corners):
            continue
        # Points may be shared only across identical corner attributes.
        # Use local indices per material. The skin has separate UV islands.
        signature = np.column_stack([r['vi'].astype('<f4'), normal, dn, *r['uv'].values()])[corners]
        packed = signature.view(np.dtype('V'+str(signature.strides[0]))).ravel()
        _, unique, indices = np.unique(packed, return_index=True, return_inverse=True)
        indices = indices.ravel()
        loops = corners[unique]
        verts = r['vi'][loops]
        original = r['vi'][corners]
        assert np.array_equal(verts[indices], original)
        assert np.array_equal(signature[unique][indices], signature)
        stats['gltf_vertices'] += len(verts)
        stats['materials'][label] = len(corners)//3
        attrs = dict(POSITION=attribute(pos[verts], True), NORMAL=attribute(normal[loops]))
        for i, uv in enumerate(r['uv'].values()):
            attrs['TEXCOORD_'+str(i)] = attribute(uv[loops])
        for i, color in enumerate(r['color'].values()):
            attrs['COLOR_'+str(i)] = attribute(color[verts])
        prim = dict(attributes=attrs, indices=attribute(indices), material=mat_ids[label])
        if moving:
            prim['targets'] = [dict(POSITION=attribute(delta[verts], True), NORMAL=attribute(dn[loops]))]
        obj['primitives'].append(prim)
        proof.append((name, corners))
    assert sum(stats['materials'].values())==len(faces)
    report[name] = stats
    node = dict(name=name, mesh=len(doc['meshes']))
    if np.any(r['offset']):
        node.update(translation=r['offset'].tolist())
    doc['nodes'].append(node)
    doc['meshes'].append(obj)

doc['buffers'].append(dict(byteLength=len(binary)))
header = json.dumps(doc, ensure_ascii=False, allow_nan=False, separators=(',',':')).encode()
header += b' ' * (-len(header) % 4)
buf = (struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(binary),len(header),b'JSON')+header+
       struct.pack('<I4s',len(binary),b'BIN\0')+binary)
assert len(buf) < 90000000
assert all(s not in buf for s in [b'/' + b'Users/', b'/' + b'tmp/', b'file://', b'/private/', b'http:', b'https:'])
print('GLB',len(buf),len(proof),sha(buf))

# Read the actual serialized streams and compare each triangle corner with
# Blender's evaluation, including the two independent sets of UVs.
n = struct.unpack_from('<I', buf, 12)[0]
gl = json.loads(buf[20:20+n])
bin_view = memoryview(buf)[n+28:]
def unpack(i):
    a = gl['accessors'][i]
    v = gl['bufferViews'][a['bufferView']]
    typ = {5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    w = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    arr = np.frombuffer(bin_view, typ, count=w*a['count'], offset=v['byteOffset'])
    assert arr.nbytes == v['byteLength']
    return arr.reshape(a['count'],w)

assert len(gl['images'])==12 and not any('uri' in v for v in gl['buffers']+gl['images'])
for image in gl['images']:
    view = gl['bufferViews'][image['bufferView']]
    a = view['byteOffset']
    k = image['name'] + ('.jpg' if image['mimeType']=='image/jpeg' else '.png')
    assert sha(bin_view[a:a+view['byteLength']]) == imgs[k]
triangles = 0
morph_primitives = 0
for (name, loops), (mesh, prim) in zip(proof, ((m,p) for m in gl['meshes'] for p in m['primitives'])):
    assert mesh['name'] == name
    ref = base[name]
    vi = ref['vi'][loops]
    ix = unpack(prim['indices']).ravel()
    actual = {key: unpack(v)[ix] for key, v in prim['attributes'].items()}
    xyz = actual['POSITION']
    assert np.array_equal(xyz, ref['pos'][vi])
    assert np.array_equal(actual['NORMAL'], ref['normal'][loops])
    for i, uv in enumerate(ref['uv'].values()):
        assert np.array_equal(actual['TEXCOORD_'+str(i)],uv[loops])
    for i, colors in enumerate(ref['color'].values()):
        assert np.array_equal(actual['COLOR_'+str(i)],colors[vi])
    if 'targets' in prim:
        morph_primitives += 1
        target = prim['targets'][0]
        assert np.max(abs(xyz + unpack(target['POSITION'])[ix] - posed[name]['pos'][vi])) < 1e-7
        assert np.max(abs(actual['NORMAL'] + unpack(target['NORMAL'])[ix] - posed[name]['normal'][loops])) < 1e-6
    triangles += len(ix)//3
assert triangles == 304440 and morph_primitives == 12
summary = dict(file=FILE, sha256=sha(buf), bytes=len(buf), master_sha256=MASTER,
               blender=bpy.app.version_string, coordinates='metres, Blender (X,Z,-Y), no recentering',
               meshes=len(report), triangles=triangles, primitives=len(proof), images=len(imgs),
               texture_sha256=imgs, render_levels=levels, relax=RELAX,
               morph_primitives=morph_primitives, corners_verified=triangles*3, objects=report)
assert sha(Path(bpy.data.filepath).read_bytes())==MASTER
(DEST/FILE).write_bytes(buf)
(DEST/'full.json').write_text(json.dumps(summary, allow_nan=False, indent=2)+'\n')
print('Verified',triangles*3,'corners, both poses and twelve embedded source textures')
