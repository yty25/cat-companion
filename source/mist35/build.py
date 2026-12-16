"""Refine iris reflectance and the central crest of the neutral Rose 34 coat."""
from pathlib import Path
import bpy,hashlib,runpy,numpy as np,json,struct
d=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='3af69289bb1a0118188072cc6705882c0770213e49030db49162908eb951f319'
coat=bpy.data.objects['Combed undercoat and guard hairs'].data
get=runpy.run_path(str(d/'furdata.py'))['get']
def fixed(nasal=True):
 h=hashlib.sha256()
 for o in sorted(bpy.data.collections['Feline'].objects,key=lambda x:x.name):
    if o.type!='MESH':continue
    m=o.data
    for v in m.vertices:
        if nasal or o.name!='Nose leather':h.update(struct.pack('<Ifff',v.index,*v.co))
        for a in v.groups:h.update(struct.pack('<If',a.group,a.weight))
    if m.shape_keys:
        for k in m.shape_keys.key_blocks:
            c=np.empty(3*len(k.data),'f')
            k.data.foreach_get('co',c);h.update(c.tobytes())
    for a,key in [(m.loops,'vertex_index'),(m.polygons,'loop_start')]:
        i=np.empty(len(a),'i');a.foreach_get(key,i);h.update(i.tobytes())
 uv=coat.attributes['surface_uv_coordinate'].data
 u=np.empty(2*len(uv),'f');uv.foreach_get('vector',u);h.update(u.tobytes())
 return h.hexdigest()

basis=fixed()
p,r=get(coat)

b=runpy.run_path(str(d/'softer.py'))
h=runpy.run_path(str(d/'plane.py'))
l=runpy.run_path(str(d/'lid.py'))
runpy.run_path(str(d/'drift.py'))
q,c=get(coat)
idx=np.flatnonzero(np.any(q!=p,axis=(1,2)))
a=np.flatnonzero(np.any(c!=r,axis=1))
assert np.array_equal(p[:,0],q[:,0])
assert np.isin(idx,b['ids']).all() and np.isin(a,b['ids']).all()
assert len(idx)>1000
def metrics(points):
    v=np.diff(points[idx],axis=1)
    lengths=np.linalg.norm(v,axis=2)
    dots=np.sum(v[:,1:]*v[:,:-1],axis=2)/(lengths[:,1:]*lengths[:,:-1])
    return np.sum(lengths,axis=1),dots.min(1)
before,old=metrics(p)
after,cur=metrics(q)
delta=(q[idx,-1]-p[idx,-1])*1000.
light=(r[idx,0]>.45)&(p[idx,0,2]>.294)
report=dict(lids=l['report'],lift=h['report'],upper_light_count=int(light.sum()),upper_light_tip_drop_median_mm=float(-np.median(delta[light,2])),max_shift_mm=float(np.linalg.norm(delta,axis=1).max()),min_length_ratio=float(np.min(after/before)),new_folds=int(np.sum((cur<0)&(old>=0))),min_cosine=float(cur.min()))
print(report,flush=True)
assert basis==fixed()
assert report['new_folds']==0
assert np.isfinite(q).all() and np.isfinite(c).all()
assert np.array_equal(c[:,3],r[:,3])
newp,newc=get(coat)
assert np.array_equal(q,newp) and np.array_equal(c,newc)
assert np.all(np.linalg.norm(np.diff(q[idx],axis=1),axis=-1)>1.e-8)
np.save(d/'brows.npy',idx)
report.update(moved=int(len(idx)),recolored=int(len(a)),total_curves=len(p),mean_tip_shift_mm=float(np.linalg.norm(q[idx,-1]-p[idx,-1],axis=1).mean()*1000.),static_mesh_and_attachments=basis)
(d/'sweep.json').write_text(json.dumps(report,indent=2)+'\n')
s=bpy.context.scene
s.name='Companion | Mist 35'
s.render.filepath='//mist35.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-mist35.blend'),compress=True)
