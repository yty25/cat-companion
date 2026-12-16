from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
names=['companion-'+x+'25.blend' for x in ['opal','linen','maple']]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(s):return json.loads((d/(s+'.json')).read_text())
a,b=load('motion-integrated'),load('legacy-integrated')
assert a['sha256']==b['sha256']==sha(d/names[0])
assert a['summary']['unique_evaluations']==81 and a['summary']['total_failed_samples']==0
assert max(a['summary']['neutral_return_max_error_m'].values())<1e-6
assert b['all']['poses']==28 and b['all']['cage_failed']==b['all']['subdivided_failed']==0
r=load('fibres')
assert r['fixed_roots_uv']==509091 and r['facial_combing']==8283 and r['chest_combing']==49488
assert r['raw_direction_reversals']==0 and r['mesh_positions_weights_unchanged']
assert len(load('maple')['eyes'])==len(load('linen')['eyes'])==2
file=d/'SHA256SUMS'
txt=''.join(sha(d/n)+'  '+n+'\n' for n in names)
if file.exists():assert file.read_text()==txt
else:file.write_text(txt)
print('Opal25 master and pose checks PASS')
