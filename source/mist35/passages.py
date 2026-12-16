"""Extra check. Cast all three free chords against five evaluated surfaces in each of 81 poses."""
from pathlib import Path
here=Path(__file__).resolve().parent
exec((here/'validate.py').read_text().split('records=[]')[0].replace("int(os.environ['PART'])","0"))
coat=ob;ids=ix;poses={f'{path}-{i}':list(val) for path,i,val in cases};apply=pose
def pose(name):apply(poses[name])
s=(here/'through.py').read_text()
exec(s[s.index('def hit('):s.index('set_pose({})')])
assert len(report['poses'])==81
(here/'passages.json').write_text(json.dumps(report,indent=2)+'\n')
assert not any(v for tests in report['poses'].values() for v in tests.values())
print('CLEAR',len(poses),len(ids),len(ids)*3*81)
