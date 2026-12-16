"""Offline postflight for the Chin 30 WebGL asset. Python 3, NumPy and Pillow."""
from pathlib import Path
from PIL import Image
import hashlib,io,json,struct,argparse
import numpy as np

D=Path(__file__).resolve().parent
src=D/'companion-chin30.glb'
origin=json.loads((D/'origin.json').read_text())
master_sha='ae980cff352818a2cf0c27943a835704a0173ec1a224fb3ae84ddc46ed939adb'
reference_sha='b512668faf49a5c4cfbcec261357719a72cfd614d450d5896617898f2217edba'
parser=argparse.ArgumentParser()
parser.add_argument('--silk',type=Path,help='Optional local copy of the Silk 27 web GLB for exact compatibility checks')
args=parser.parse_args()
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(file,data):
    (D/file).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
def inspect(path):
    raw=path.read_bytes()
    magic,version,total,n,chunk=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,total,chunk)==(b'glTF',2,len(raw),b'JSON')
    assert struct.unpack_from('<I4s',raw,20+n)==(len(raw)-28-n,b'BIN\0')
    assert not any(s in raw for s in (b'/' + b'Users/',b'/tmp/',b'/private/',b'file:',b'http:',b'https:'))
    doc=json.loads(raw[20:20+n])
    assert all('uri' not in r for r in doc['buffers']+doc['images'])
    assert all('bufferView' in r for r in doc['images'])
    assert all('/' not in r['name'] and '\\' not in r['name'] for key in ('scenes','nodes','meshes','materials','images') for r in doc[key])
    blob=memoryview(raw)[28+n:]
    assert len(doc['buffers'])==1 and len(blob)==doc['buffers'][0]['byteLength']
    assert len(doc['scenes'])==1 and not doc.get('animations') and not doc.get('cameras')
    assert len(doc['nodes'])==len(doc['meshes'])==33
    assert set(doc['scenes'][0]['nodes'])==set(range(33))
    assert all('mesh' in o and 'extras' not in o for o in doc['nodes'])
    assert all(r['buffer']==0 and r['byteOffset']%4==0 and r['byteOffset']+r['byteLength']<=len(blob) for r in doc['bufferViews'])
    def view(i):
        v=doc['bufferViews'][i]
        start=v.get('byteOffset',0)
        return blob[start:start+v['byteLength']]
    def decode(key,width,ctype,count):
        typ={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[ctype]
        start=key.get('byteOffset',0)
        a=np.frombuffer(view(key['bufferView']),offset=start,dtype=typ,count=count*width)
        return a.reshape(count,width)
    def attribute(k):
        item=doc['accessors'][k]
        n=item['count']
        size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[item['type']]
        ty=item['componentType']
        a=decode(item,size,ty,n) if 'bufferView' in item else np.zeros((n,size),np.float32)
        if 'sparse' in item:
            m=item['sparse'];count=m['count']
            ix=decode(m['indices'],1,m['indices']['componentType'],count).ravel()
            assert np.all(ix[1:]>ix[:-1]) and ix.max()<n
            a=a.copy()
            a[ix]=decode(m['values'],size,ty,count)
        assert np.isfinite(a).all()
        return a
    return doc,attribute,view,sha(raw)

assert origin['master_sha256']==master_sha and origin['master']=='companion-chin30.blend'
assert origin['neck_corrected']==2384 and origin['clarity_values_verified']==21
assert origin['all_curves']==546291 and origin['sampled_cards']==36600
known=(D/'textures.json').read_bytes()
assert sha(known)=='9389cf0dc86b44f6abcbebfb6fa6f1c4a6374a16d2d600cc8c1db026a2bee414'
whitelist=json.loads(known)
g,read,view,digest=inspect(src)
assert g['scenes'][0]['name']=='Companion | Chin 30'
assert all(o['mesh']==i for i,o in enumerate(g['nodes']))
for i in range(len(g['accessors'])):
    read(i)
assert len(g['images'])==len(whitelist)==13
embedded={}
for img in g['images']:
    name=img['name']
    source={'mist-R':'eye-R.png','mist-L':'eye-L.png'}.get(name,name+{'image/jpeg':'.jpg','image/png':'.png'}[img['mimeType']])
    data=view(img['bufferView'])
    assert source not in embedded and sha(data)==whitelist[source]
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        assert Image.MIME[im.format]==img['mimeType']
        assert set(im.getexif()).issubset({282,283})
        assert not any(k in im.info for k in ('xmp','comment','XML:com.adobe.xmp'))
        embedded[source]=list(im.size)
assert set(embedded)==set(whitelist)
targets={};triangles=0
for o in g['nodes']:
    mesh=g['meshes'][o['mesh']]
    is_relax=mesh.get('extras',{}).get('targetNames')==['Relax']
    peak=0.
    for part in mesh['primitives']:
        assert part.get('mode',4)==4
        ix=read(part['indices']).ravel()
        assert len(ix)%3==0
        triangles+=len(ix)//3
        attr={name:read(k) for name,k in part['attributes'].items()}
        co=attr['POSITION']
        assert ix.max()<len(co) and all(len(v)==len(co) for v in attr.values())
        assert is_relax==('targets' in part)
        if is_relax:
            assert len(part['targets'])==1
            offset=read(part['targets'][0]['POSITION'])
            assert offset.shape==co.shape
            for v in (-.15,.32,.85,1.):assert np.isfinite(co+v*offset).all()
            peak=max(peak,float(np.max(np.linalg.norm(offset,axis=1))*1000))
        m=g['materials'][part['material']]
        if o['name'] in ['Eye.R','Eye.L']:
            assert m['name']=='Iris from portrait '+o['name'][-1]
            assert g['textures'][m['emissiveTexture']['index']]['source']==g['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
        if o['name']=='Web coat':
            assert m['name']=='Web pigment and fibres' and m['alphaMode']=='BLEND' and m['doubleSided']
            assert len(ix)==36600*12 and 'COLOR_0' in attr
            assert np.array_equal(np.unique(attr['TEXCOORD_0'][:,1]),[0.,.5,1.])
        if m['name'] in ('lid','Lacrimal margin'):assert max(m['pbrMetallicRoughness']['baseColorFactor'][:3])<.04
    if is_relax:targets[o['name']]=round(peak,6)
assert set(targets)=={'Feline skin','Mystacial and brow whiskers','Web coat'} and min(targets.values())>0.
assert triangles==256704
meta=dict(revision=30,pose='neutral standing',dimensions='estimated from photographs; not measured',
    source='Chin 30. Reshaped chin, whisker pads, neck and chest groom. Browser hair cards sample the neutral Blender coat.',
    editable_source='https://github.com/yty25/cat-companion/releases/download/chin30/companion-chin30.blend',
    cage_vertices=7722,cage_quads=7558,triangles=triangles,meshes=len(g['meshes']),embedded_images=len(embedded),
    bytes=src.stat().st_size,sha256=digest,animations=0,scene_count=1,
    deformation_check='source/chin30/deformation-check.json',
    limitations=['Photograph-based proportions and inferred side profile',
                 'Standing pose with partial upper-lid movement. No production rig or action clips.',
                 'Real-time hair cards and viewer shaders approximate the native groom and corneal shading.'],
    blender_strands=origin['all_curves'],web_hair_cards=origin['sampled_cards'],
    controls=['Relax.L','Relax.R','Daylight','GazeX','GazeZ','Convergence'],daylight_range=[-1,1],
    editable_sha256=master_sha,lid_range=[-.15,1],web_presets=['level','alert','relax','daylight','dim'],
    gaze_range=[-1,1],web_gaze=['left','center','right','up'],convergence_range=[0,1])
report=dict(file=src.name,sha256=digest,bytes=meta['bytes'],triangles=triangles,relax_peak_mm=targets,embedded_dimensions=embedded,exact_packed_images=13,external_uris=0)
dump('companion-chin30.json',meta)
dump('audit.json',report)
print('Chin 30',digest,'bytes',meta['bytes'],'triangles',triangles,'morphs',targets)
if args.silk:
    old,oldread,oldview,old_digest=inspect(args.silk)
    assert old_digest==reference_sha
    for k in ('nodes','materials','images'):
        assert [i['name'] for i in g[k]]==[i['name'] for i in old[k]],k
    assert g['textures']==old['textures']
    for image,prev in zip(g['images'],old['images']):
        assert view(image['bufferView'])==oldview(prev['bufferView'])
    def first(doc,i):return doc['meshes'][i]['primitives'][0]
    def f(doc,func,i,name):return func(first(doc,i)['attributes'][name])
    for k in (1,3):
        assert g['nodes'][k]['translation']==old['nodes'][k]['translation']
        assert np.array_equal(f(g,read,k,'TEXCOORD_0'),f(old,oldread,k,'TEXCOORD_0'))
    def ordered(doc,func):
        ix=func(first(doc,32)['indices']).reshape(-1,12)
        return f(doc,func,32,'TEXCOORD_0')[ix]
    assert np.array_equal(ordered(g,read),ordered(old,oldread))
    for i in range(33):
        assert g['meshes'][i].get('extras')==old['meshes'][i].get('extras')
    changes={}
    for i in (0,25,26,27,28,29):
        a=f(g,read,i,'POSITION');b=f(old,oldread,i,'POSITION')
        changes[g['nodes'][i]['name']]=int(np.sum(np.linalg.norm(a-b,axis=1)>1e-6))
    assert changes['Feline skin']>0
    result=dict(sha256=digest,reference_sha256=reference_sha,identical_packed_images=13,identical_eye_uv_and_centres=True,
                identical_hair_uv_draw_order=True,matching_node_material_morph_names=True,changed_vertices_over_1um=changes,
                bytes_vs_silk=meta['bytes']-args.silk.stat().st_size)
    dump('compatibility.json',result)
    print('Silk 27 compatibility',result)
