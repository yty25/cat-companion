"""Export-only: force image bytes to match the packed Blender sources exactly."""
import bpy,struct,json,hashlib
from pathlib import Path

def seal(path):
    buf=path.read_bytes()
    magic,ver,total,n,tag=struct.unpack_from('<4sIIII',buf)
    assert magic==b'glTF' and ver==2 and total==len(buf) and tag==0x4E4F534A
    doc=json.loads(buf[20:20+n])
    bindata=buf[28+n:]
    assert len(doc['buffers'])==1 and all('uri' not in i and 'bufferView' in i for i in doc['images'])
    # glTF's export of linked colour + alpha recompresses the single-channel
    # clump mask. The other 12 images are already copied as stored.
    table={'mist-R':'eye-R.png','mist-L':'eye-L.png'}
    exact={}
    for img in doc['images']:
        k=img['name']
        original=table.get(k,k+{'image/png':'.png','image/jpeg':'.jpg'}[img['mimeType']])
        im=bpy.data.images[original]
        assert im.packed_file and not im.is_dirty
        exact[img['bufferView']]=im.packed_file.data
    assert len(exact)==13
    binary=bytearray()
    for index,view in enumerate(doc['bufferViews']):
        assert view['buffer']==0
        start=view.get('byteOffset',0)
        source=bindata[start:start+view['byteLength']]
        data=exact.get(index,source)
        if data!=source:
            print('Restoring packed texture',index,len(source),len(data))
        view['byteOffset']=len(binary)
        view['byteLength']=len(data)
        binary.extend(data)
        binary.extend(bytes(-len(data)%4))
    doc['buffers'][0]['byteLength']=len(binary)
    docstr=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    docstr+=b' '*(-len(docstr)%4)
    buf=struct.pack('<4sIIII',magic,ver,28+len(docstr)+len(binary),len(docstr),tag)+docstr+struct.pack('<I4s',len(binary),b'BIN\0')+binary
    assert all(b not in buf for b in [b'/' + b'Users/',b'/tmp/',b'file://',b'/private/',b'http:',b'https:'])
    path.write_bytes(buf)
    print('Texture provenance confirmed',len(exact),hashlib.sha256(buf).hexdigest())
if __name__=='__main__':seal(Path(__file__).resolve().with_name('companion-cedar26.glb'))
