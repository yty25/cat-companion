"""Keep cylindrical UVs periodic around the limb, but stop at its ends."""
import json,struct
from pathlib import Path
def polar_edges(name):
    file=Path(name)
    buf=file.read_bytes()
    magic,ver,length,n,tag=struct.unpack_from('<4sIIII',buf,0)
    assert magic==b'glTF' and ver==2 and length==len(buf) and tag==0x4E4F534A
    g=json.loads(buf[20:20+n])
    # Clamp only the longitudinal sampler. Geometry and images stay untouched.
    sampler=dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=33071)
    if sampler not in g['samplers']: g['samplers'].append(sampler)
    index=g['samplers'].index(sampler)
    addressed=[]
    for mat in g['materials']:
        if mat['name'] not in ('fore-left','fore-right','hind-left','hind-right','saddle','brush'):continue
        tex=mat['pbrMetallicRoughness']['baseColorTexture']['index']
        g['textures'][tex]['sampler']=index
        addressed.append(mat['name'])
    assert len(addressed)==6
    # glTF omits the pigment when the source is a procedural noise ramp.
    # Set the mean of the narrow mucosa band explicitly in linear RGB.
    tissue={'lid':[.014,.007,.008,1.], 'Lacrimal margin':[.029,.013,.014,1.]}
    for name,factor in tissue.items():
        item=next(m for m in g['materials'] if m['name']==name)
        item['pbrMetallicRoughness']['baseColorFactor']=factor
    raw=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf8')
    raw+=b' '*(-len(raw)%4)
    out=struct.pack('<4sIIII',magic,ver,length+len(raw)-n,len(raw),tag)+raw+buf[20+n:]
    file.write_bytes(out)
    print('GLB longitudinal wrap',addressed)
if __name__=='__main__':polar_edges(Path(__file__).resolve().parent/'companion-cedar26.glb')
