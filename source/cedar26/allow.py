from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
names=['companion-'+x+'26.blend' for x in ['cedar','linen','maple']]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(s):return json.loads((d/(s+'.json')).read_text())
a,b=load('motion-integrated'),load('legacy-integrated')
assert a['sha256']==b['sha256']==sha(d/names[0])
assert a['summary']['unique_evaluations']==81 and a['summary']['total_failed_samples']==0
assert max(a['summary']['neutral_return_max_error_m'].values())<1e-6
assert b['all']['poses']==28 and b['all']['cage_failed']==b['all']['subdivided_failed']==0
r=load('fibres')
assert r['fixed_uv']==509091 and r['muzzle_combing']==46080 and r['cheek_combing']==47469
assert r['raw_direction_reversals']==r['evaluated_direction_reversals']==0
assert load('transport')['max_root_residual_mm']<.001
q=load('companion-cedar26-clearance')
assert q['controls_below']==[0]*4 and q['midpoints_below'][1:]==[0]*3
assert load('liftcoat')['lowest_adjusted_free_mm']>0
assert len(load('maple')['eyes'])==len(load('linen')['eyes'])==2
file=d/'SHA256SUMS'
txt=''.join(sha(d/n)+'  '+n+'\n' for n in names)
if file.exists():assert file.read_text()==txt
else:file.write_text(txt)
print('Cedar26 master and pose checks PASS')
