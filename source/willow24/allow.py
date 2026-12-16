from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
names=['companion-'+x+'24.blend' for x in ['willow','linen','ceiling','seat']]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(s):return json.loads((d/(s+'.json')).read_text())
a,b=load('motion-trial'),load('legacy-integrated')
assert a['sha256']==b['sha256']==sha(d/names[0])
assert a['summary']['unique_evaluations']==81 and a['summary']['total_failed_samples']==0
assert max(a['summary']['neutral_return_max_error_m'].values())<1e-6
assert b['all']['poses']==28 and b['all']['cage_failed']==b['all']['subdivided_failed']==0
r=load('continuity')
assert r['body_curves_changed']==2410 and r['shoulder_vertices']==237 and r['whisker_roots_unchanged']==52
assert sum(z['fixed_uv'] for z in r['pinnae'].values())==37200
file=d/'SHA256SUMS'
txt=''.join(sha(d/n)+'  '+n+'\n' for n in names)
if file.exists():assert file.read_text()==txt
else:file.write_text(txt)
print('Willow24 master and pose checks PASS')
