"""Reconstruct and check every byte of the new coat from the previous full buffer and 1,845 colour records."""
import numpy as np, hashlib, json, os
from pathlib import Path
d=Path(__file__).resolve().parent
models=Path(os.getenv('MODELS',d.parents[2]/'public/models'))
out=Path(os.getenv('OUTPUT_DIR',d))
src=models/'companion-window40-fur.bin'
dst=out/'companion-prism42-fur.bin'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='10941865e0f9ca26b62af9ee0730b3e606d9472fbd93384f2b4e449f9c6f000b'
table=json.loads((out/'compatibility.json').read_text())
n=table['coat']['strands']
old=bytearray(src.read_bytes())
colors=np.frombuffer(old,dtype='<f4',offset=n*80).reshape(n,4)
fresh=np.fromfile(dst,dtype='<f4',offset=n*80).reshape(n,4)
idx=np.flatnonzero(np.any(colors!=fresh,axis=1))
assert len(idx)==table['coat']['changed_tints']==1845
assert np.array_equal(fresh[:,3],colors[:,3])
a=np.zeros(len(idx),dtype=[('id','<u4'),('rgb','<f4',(3,))])
a['id']=idx;a['rgb']=fresh[idx,:3]
target=out/'companion-prism42-tints.bin'
target.write_bytes(a.tobytes())
b=np.fromfile(target,dtype=a.dtype)
colors[b['id'],:3]=b['rgb']
assert old==dst.read_bytes()
assert hashlib.sha256(old).hexdigest()==table['exported'][dst.name]
print('RESTORED',len(a),target.stat().st_size,hashlib.sha256(old).hexdigest())
