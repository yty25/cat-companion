"""Compare fingerprints of both masters and check position and shape of all five reflected panes."""
from pathlib import Path
import bpy,os,runpy,json,hashlib,numpy as np
base=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
old=src.stem=='companion-silvertip39'
cache=base/('previous-check.json' if old else 'current-check.json')
os.environ['REPORT']=str(cache)
runpy.run_path(str(base/'fingerprints.py'))
summary=json.loads(cache.read_text())
summary['sha']=hashlib.sha256(src.read_bytes()).hexdigest()
summary['panes']={o.name:[*o.matrix_world.translation,*o.dimensions] for o in bpy.data.collections['Window reflections • glossy only'].objects}
if old:
    assert summary['sha']=='bbbfa86de20863a1673c3ffdd378c962fe13579e0771f772cac8afb202a0d85f'
    cache.write_text(json.dumps(summary))
else:
    previous=json.loads((base/'previous-check.json').read_text())
    compare=set(summary)-{'iris_L','iris_R','iris_cornea','sha','panes'}
    assert set(previous)==set(summary) and all(previous[k]==summary[k] for k in compare)
    for k in ['iris_L','iris_R','iris_cornea']:assert previous[k]!=summary[k]
    assert len(previous['panes'])==len(summary['panes'])==9
    shifted=[]
    for k,v in summary['panes'].items():
        if k.startswith('Window •'):
            np.testing.assert_allclose(np.array(v)-previous['panes'][k],[.039,0,-.135,0,0,0],atol=1.e-6,rtol=0.)
            shifted.append(k)
        else:assert v==previous['panes'][k]
    assert len(shifted)==5
    (base/'match.json').write_text(json.dumps(dict(before=previous['sha'],after=summary['sha'],preserved=sorted(compare),window_panels=sorted(shifted),displacement_m=[.039,0,-.135]),indent=2)+'\n')
    print('Geometry and grooming unchanged. All five window panes followed the same translation.')
