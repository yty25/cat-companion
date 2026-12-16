from pathlib import Path
from hashlib import sha256
import json
master=Path('companion-chin30.blend')
digest=sha256(master.read_bytes()).hexdigest()
rows=[]
for n in range(4):
 p=Path(f'final-{n}')
 m=json.loads(p.with_suffix('.json').read_text());rows.extend(m)
 print(n,len(m),min(t['min_mm'] for t in m),sum(t['below'] for t in m))
if len(rows)!=81:raise SystemExit('pending')
assert len({(t['path'],t['step']) for t in rows})==81
for n in range(4):assert f'PASS rest {n} {digest}' in Path(f'final-{n}.log').read_text()
import numpy as np
n=len(np.load('changes.npy'))
assert all((t['count'],t['face'],t['neck'])==((87035+n),n,87035) for t in rows)
v=dict(sha256=digest,poses=81,curves_per_pose=(87035+n),neck=87035,lower_face=n,checks=81*(87035+n)*7,below=sum(t['below'] for t in rows),min_neck_mm=min(t['neck_min_mm'] for t in rows),min_face_mm=min(t['face_min_mm'] for t in rows),scope="Signed distance along the closest triangle normal for four free controls and three chord midpoints per fibre. Root and first segment excluded. No claim on the continuous spline, movement between poses, or collisions between fibres.",samples=sorted(rows,key=lambda t:(t['path'],t['step'])))
print({k:m for k,m in v.items() if k!='samples'})
assert v['below']==0
Path('distance30.json').write_text(json.dumps(v,indent=2)+'\n')
