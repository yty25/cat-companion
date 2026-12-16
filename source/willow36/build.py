"""Refine the short hair fans and long warm fur surrounding the eyes on Mist 35."""
from pathlib import Path
import bpy,hashlib,runpy,numpy as np,json,struct
d=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='3cc6a0bbd341a6b57485ce7cfd23f3deeefe394bb7b8e3621ae9e8331818dc0b'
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

b=runpy.run_path(str(d/'willow.py'))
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
assert np.array_equal(p[:,1],q[:,1])
assert basis=='6ec7b03879c95ed6f645d5d4faf57c985fe851ca9dad691627bc37cdcf7fc1d6'
def inclination(t):
   diff=t[idx,-1]-t[idx,0]
   return np.rad2deg(np.arctan2(diff[:,2],np.abs(diff[:,0])))
X,Y,Z=p[idx,0].T*1000
I=(Z>284)&(Z<295)&(abs(X)>21)&(abs(X)<39)
report=dict(temple_count=int(sum(I)),prior_angle_deg=float(np.median(inclination(p)[I])),angle_deg=float(np.median(inclination(q)[I])),tip_median_mm=float(np.median(np.linalg.norm(delta,axis=1))),max_shift_mm=float(np.linalg.norm(delta,axis=1).max()),min_length_ratio=float(np.min(after/before)),max_length_ratio=float(np.max(after/before)),new_folds=int(np.sum((cur<0)&(old>=0))),min_cosine=float(cur.min()))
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
s.name='Companion | Willow 36'
s.render.filepath='//willow36.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-willow36.blend'),compress=True)
