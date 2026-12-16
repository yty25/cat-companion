from pathlib import Path
import hashlib,json
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
h=sha('companion-helix38.blend')
rows=[]
for i in range(4):
    data=json.load(open('final-%d.json'%i))
    assert data['source']==h and data['ids']==667 and data['coat']==509091
    assert f'PASS rest {i} {h}' in Path(f'final-{i}.log').read_text()
    rows.extend(data['rows'])
assert len(rows)==len(set((s['path'],s['step']) for s in rows))==81
assert not any(s[k] for s in rows for k in ['below','skin_hits','eye_hits','missed_sections','max_miss_mm'])
m=min(s['min_mm'] for s in rows)
summary=dict(sha256=h,poses=len(rows),corrected=data['ids'],min_mm=m,skin_samples=81*667*7,tear_sections=81*125*2,coat_free_chords=81*3*data['coat'],method='Corrected hairs vs skin, four free points and three midpoints plus three segments. All primary coat strands vs eyes, films and tear lines, three segments after box rejection. Zero radius. Discrete poses. No follicle segment.',rows=sorted(rows,key=lambda s:(s['path'],s['step'])))
Path('distance38.json').write_text(json.dumps(summary,indent=2)+'\n')
print('81 poses',m,summary['skin_samples'],summary['coat_free_chords'])
