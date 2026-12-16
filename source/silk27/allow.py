from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
names=['companion-'+x+'27.blend' for x in ['silk','linen','maple']]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(s):return json.loads((d/(s+'.json')).read_text())
a,b=load('motion-integrated'),load('legacy-integrated')
assert a['sha256']==b['sha256']==sha(d/names[0])
assert a['summary']['unique_evaluations']==81 and a['summary']['total_failed_samples']==0
assert max(a['summary']['neutral_return_max_error_m'].values())<1e-6
assert b['all']['poses']==28 and b['all']['cage_failed']==b['all']['subdivided_failed']==0
r=load('fibres')
assert r['roots_unchanged']==509091 and r['combed']==9480 and r['tint_delta_above_005']==13083
assert r['changed_weights']==630 and b['all']['max_ratio']<1.48
assert load('raised-check')['cage_intersections']==load('raised-check')['subdivided_intersections']==0
assert len(load('maple')['eyes'])==len(load('linen')['eyes'])==2
file=d/'SHA256SUMS'
txt=''.join(sha(d/n)+'  '+n+'\n' for n in names)
if file.exists():assert file.read_text()==txt
else:file.write_text(txt)
print('Silk27 master and pose checks PASS')
