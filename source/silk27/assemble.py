"""Run once on the neutral Cedar 26 master with script execution disabled."""
from pathlib import Path
import bpy,runpy,hashlib,numpy as np,json
d=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
assert src.name=='companion-cedar26.blend'
get=runpy.run_path(str(d/'furdata.py'))['get']
fur=bpy.data.objects['Combed undercoat and guard hairs']
sk=bpy.data.objects['Feline skin']
v=np.array([p.co[:] for p in sk.data.vertices])
w=lambda:np.array([[g.weight for g in i.groups]+[0.]*(4-len(i.groups)) for i in sk.data.vertices])
wt=w()
r,t=get(fur.data)
for f in ['diffuse','water','locks','weights']:
    runpy.run_path(str(d/(f+'.py')))
p,c=get(fur.data)
assert np.array_equal(v,[i.co[:] for i in sk.data.vertices])
assert np.array_equal(p[:,0],r[:,0]) and np.max(abs(w().sum(1)-wt.sum(1)))<.00001
stats=dict(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),vertices=int(len(v)),changed_weights=int(np.any(w()!=wt,axis=1).sum()),roots_unchanged=len(p),combed=int(np.any(p!=r,axis=(1,2)).sum()),tint_delta_above_005=int((np.max(abs(t-c),axis=1)>.005).sum()))
print(stats,flush=True)
(d/'fibres.json').write_text(json.dumps(stats,indent=2)+'\n')
s=bpy.context.scene;s.name='Companion | Silk 27';s.render.filepath='//silk-portrait.png';s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-silk27.blend'),compress=True)
