from pathlib import Path
import json,hashlib,numpy as np
def load(x):
    return json.loads(Path(x+'.json').read_text())
h=hashlib.sha256(Path('companion-willow36.blend').read_bytes()).hexdigest()
rows=[]
for j in range(4):
    assert f'PASS rest {j} {h}' in Path('final-%s.log'%j).read_text()
    for row in load(f'final-{j}'):
        rows.append({k:v for k,v in row.items() if k in ['path','step','count','min_mm','below','below_tenth','indices','params']})
assert len(rows)==len(set((v['step'],v['path']) for v in rows))==81
assert all(v['count']==int(np.load('brows.npy').size) for v in rows)
b=load('angles')
assert b['sha256']==h and len(b['poses'])==6 and b['count_per_pose']==int(np.load('brows.npy').size)
summary=dict(sha256=h,poses=81,curves_per_pose=int(np.load('brows.npy').size),checks=81*7*int(np.load('brows.npy').size),below=sum(s['below'] for s in rows),min_mm=min(s['min_mm'] for s in rows),scope='Position edits on temple and cheek fur. Signed distances at four free control points and three midpoints, excluding follicle and first segment. No continuous-motion or strand-strand claim.')
print(summary,flush=True)
assert summary['below']==0 and b['all_clear']
summary['samples']=sorted(rows,key=lambda v:(v['path'],v['step']))
Path('distance36.json').write_text(json.dumps(summary,indent=2)+'\n')
