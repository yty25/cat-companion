"""Window 40: check both Blender masters, carry the certified GLB geometry forward."""
from pathlib import Path
import argparse, hashlib, json, os, runpy, struct, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parent
GLB = '2d75785b034c194e22f1848e3cebbe6d47bdef2fd10d366cc3d492aad305be01'
SILVERTIP = 'bbbfa86de20863a1673c3ffdd378c962fe13579e0771f772cac8afb202a0d85f'
WINDOW = 'eb272515fbb7e1809e8c8af6772c029a12c5a38a076d337e3262963ac3783dac'
FINGERPRINTS = HERE.parent / 'fingerprints.py'
NAME = 'companion-window40'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def checked(path, digest):
    data = path.read_bytes()
    assert sha(data) == digest, path.name
    return data

def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')

def point_set(points):
    # Compare local positions, removing any duplicated UV and normal seams.
    return sha(b''.join(sorted(set(struct.pack('<3f',*(v+0.0 for v in point)) for point in points))))

def extract():
    import bpy
    assert bpy.app.background and bpy.app.version[:3] == (4,5,17)
    assert not (bpy.data.libraries or bpy.data.texts or bpy.data.movieclips)
    assert not bpy.utils.blend_paths(packed=False,absolute=True)
    checked(FINGERPRINTS,'d3d82f5fd3fd18f45b053bd5a8de97c968a09176f4c4dbf016241e9b02d4e7f2')
    runpy.run_path(str(FINGERPRINTS))
    panes = bpy.data.collections['Window reflections • glossy only']
    data = dict(scene=bpy.context.scene.name, blender=bpy.app.version_string,
                panes=sorted(o.name for o in panes.objects if o.name.startswith('Window •')),
                locations={o.name:list(o.location) for o in bpy.data.objects},
                images={i.name:sha(i.packed_file.data) for i in bpy.data.images})
    dep=bpy.context.evaluated_depsgraph_get()
    data['meshes']={}
    for obj in bpy.data.collections['Feline'].objects:
        if obj.type!='MESH' or obj.hide_render:
            continue
        m=obj.evaluated_get(dep).data
        m.calc_loop_triangles()
        points=((v.co.x,v.co.z,-v.co.y) for v in m.vertices)
        data['meshes'][obj.name]=[len(m.loop_triangles),point_set(points)]
    if data['scene'] == 'Companion | Window 40':
        n = bpy.data.materials['Moist cornea'].node_tree.nodes
        def value(name, index):
            return round(n[name].inputs[index].default_value,6)
        def ramp(name):
            return [value(name,i) for i in (1,2)]
        eye = dict(window_scale=[round(v,5) for v in n['MULTIPLY'].inputs[1].default_value],
                   reflection_energy=value('MULTIPLY.001',1), ambient=value('Pool | Ambient reflectance',2),
                   shade_plane=value('Glint | Shade plane',0), fold=value('Glint | Fold',1),
                   penumbra=ramp('Glint | Penumbra'), floor=value('Glint | Penumbra',3))
        for side in 'LR':
            n = bpy.data.objects['Eye.'+side].data.materials[0].node_tree.nodes
            eye[side] = dict(daylight=ramp('Window | Open sky'), interior=ramp('Window | Curtain light'),
                             return_gain=value('Window | Shallow return',1), arc_gain=value('Window | Arc',1),
                             sky_gain=value('Window | Sky transmission',1))
        data['eyes'] = eye
        runpy.run_path(str(HERE/'fur.py'))
    write(Path('session.json'),data)

def inspect_blend(path, digest, tmp):
    checked(path,digest)
    subprocess.run([os.getenv('BLENDER','blender'),'-b','--factory-startup','--disable-autoexec','-t','2',
                    str(path.resolve()),'--python-exit-code','1','-P',str(HERE/'build.py'),'--','--extract'],
                   cwd=tmp,check=True,env=dict(os.environ,REPORT='structure.json',TMPDIR=str(tmp),
                                               PYTHONDONTWRITEBYTECODE='1'))
    checked(path,digest)
    return (json.loads((tmp/'session.json').read_text()),json.loads((tmp/'structure.json').read_text()))

def compare(old, new):
    a, b = old[0], new[0]
    assert a['scene']=='Companion | Silvertip 39' and b['scene']=='Companion | Window 40'
    assert a['meshes']==b['meshes']
    assert a['images']==b['images'] and len(a['images'])==13
    assert a['panes']==b['panes'] and len(a['panes'])==5
    assert a['locations'].keys()==b['locations'].keys()
    for name,pos in a['locations'].items():
        change=[round(1000*(y-x),2) for x,y in zip(pos,b['locations'][name])]
        assert change==([39,0,-135] if name in a['panes'] else [0,0,0]),(name,change)
    left,right=old[1],new[1]
    changed=sorted(k for k in left if left[k]!=right[k])
    assert left.keys()==right.keys() and changed==['iris_L','iris_R','iris_cornea']
    def signature(d):
        return sha(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
    assert signature(left)=='3ea66f88ba8e6a4345b6d8c7894485b6d54fb6d55d94654feb80c6249801d383'
    assert signature(right)=='5b8ca95aa698b35c6e419c01abbd6de6b2d9f6e0e99d2f343f0b50f12c27615e'
    b['eyes'].update(panes=5,pane_translation_mm=[39,0,-135])
    return dict(master=NAME+'.blend',master_sha256=WINDOW,reference_version=39,
                reference_master_sha256=SILVERTIP,blender=b['blender'],changed_fingerprints=changed,
                source_signature=signature(right),iris_nodes_verified=sum(len(right[k]) for k in changed),
                packed_images=13,blender_eyes=b['eyes'])

def parse(raw):
    magic,version,size,n,kind=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,size,kind)==(b'glTF',2,len(raw),b'JSON')
    assert struct.unpack_from('<I4s',raw,20+n)==(len(raw)-28-n,b'BIN\0')
    assert not any(s in raw for s in (b'file:',b'http:',b'https:'))
    doc=json.loads(raw[20:20+n])
    assert len(doc['buffers'])==1 and len(doc['images'])==13
    assert all('uri' not in r for r in doc['buffers']+doc['images'])
    return doc,raw[20+n:]

def compare_meshes(doc,chunk,native):
    def vertices(part):
        a=doc['accessors'][part['attributes']['POSITION']]
        view=doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and view.get('byteStride',12)==12
        start=8+view.get('byteOffset',0)+a.get('byteOffset',0)
        return struct.iter_unpack('<3f',chunk[start:start+12*a['count']])
    lite={}
    for node in doc['nodes']:
        if node['name']=='Web coat':
            continue
        parts=doc['meshes'][node['mesh']]['primitives']
        count=sum(doc['accessors'][p['indices']]['count']//3 for p in parts)
        lite[node['name']]=[count,point_set(x for p in parts for x in vertices(p))]
    missing=sorted(native.keys()-lite.keys())
    changed=sorted(k for k in lite if lite[k]!=native[k])
    assert missing==['Corneal film.L','Corneal film.R'] and changed==['Feline skin'],(missing,changed)
    return dict(matching_local_point_sets_and_triangle_counts=len(lite)-len(changed),
                omitted_from_lite=missing,lite_skin_triangles=lite['Feline skin'][0],
                native_skin_triangles=native['Feline skin'][0])

def export(raw, native, origin):
    doc,chunk=parse(raw)
    assert 'extras' not in doc['asset'] and len(doc['scenes'])==1
    doc['asset']['extras']=dict(revision=40,source='Window 40',blender_eyes=origin['blender_eyes'],
        note='Native eye parameters for viewer use. Standard glTF materials are unchanged from Silvertip 39.')
    doc['scenes'][0]['name']=native['scene']
    buf=json.dumps(doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    buf+=b' '*(-len(buf)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,20+len(buf)+len(chunk),len(buf),b'JSON')+buf+chunk
    final,actual=parse(data)
    previous,expected=parse(raw)
    assert final==doc and actual==expected
    del final['asset']['extras']
    final['scenes'][0]['name']=previous['scenes'][0]['name']
    assert final==previous
    hashes=set()
    for image in final['images']:
        view=final['bufferViews'][image['bufferView']]
        offset=8+view.get('byteOffset',0)
        hashes.add(sha(actual[offset:offset+view['byteLength']]))
    assert hashes==set(native['images'].values())
    return data,dict(sha256=sha(data),reference_sha256=GLB,identical_bin_chunk=True,
                     native_comparison=compare_meshes(final,actual,native['meshes']),
                     bin_payload_sha256=sha(actual[8:]),identical_meshes=len(final['meshes']),
                     identical_materials=len(final['materials']),identical_packed_images=13,
                     identical_relax_position_channels=sum('weights' in m for m in final['meshes']),
                     changed_fields=['asset.extras','scenes[0].name'],bytes_vs_silvertip39=len(data)-len(raw))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',type=Path,default=HERE.parents[2],help='site root')
    parser.add_argument('--previous',type=Path,default=Path('companion-silvertip39.blend'))
    parser.add_argument('--master',type=Path,default=Path(NAME+'.blend'))
    args=parser.parse_args()
    model=args.base/'public/models/companion-silvertip39'
    meta=json.loads(checked(model.with_suffix('.json'),'12bb7e87f8dc4fdc34d96bf22d3c209a949a4727aaf4fb5d86d482f80056fea1'))
    audit=json.loads(checked(args.base/'source/silvertip39/web39/audit.json',
        '0f91e84e0de62c6fae4e27ad736a57fd07c7a0bcd75b0aa82adb3d2b208f0bd6'))
    assert meta['sha256']==audit['sha256']==GLB and meta['editable_sha256']==SILVERTIP
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        tmp=Path(temp)
        old=inspect_blend(args.previous,SILVERTIP,tmp)
        new=inspect_blend(args.master,WINDOW,tmp)
        origin=compare(old,new)
        data,report=export(checked(model.with_suffix('.glb'),GLB),new[0],origin)
        audit.update(file=NAME+'.glb',bytes=len(data),sha256=sha(data),geometry_audit_from=GLB)
        meta.update(revision=40,source='Window 40. Optional lightweight preview. Native cornea and iris changes are described in asset.extras. The website supplies a separate eye shader.',
                    editable_source=meta['editable_source'].replace('silvertip39','window40'),
                    deformation_check='source/window40/deformation-check.json',
                    bytes=len(data),sha256=sha(data),editable_sha256=WINDOW)
        (tmp/(NAME+'.glb')).write_bytes(data)
        for file,value in [(NAME,meta),('audit',audit),('origin',origin),('compatibility',report)]:
            write(tmp/(file+'.json'),value)
        for file in (NAME+'.glb',NAME+'.json','origin.json','audit.json','compatibility.json',
                     NAME+'-fur.bin',NAME+'-relax.bin','fur.json'):
            (tmp/file).replace(HERE/file)
        print('Verified Window 40',report)

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    if '--extract' in sys.argv:
        extract()
    else:
        main()
