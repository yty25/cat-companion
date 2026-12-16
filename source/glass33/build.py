"""Apply eyes, brows and long chest hairs to neutral Lace 32."""
from pathlib import Path
import bpy,hashlib,runpy,numpy as np,json,struct
d=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='2e55ecd7abbd25302893cf33e2f6ee78a30637d6dd5cdbf6139f55f63b5522cc'
coat=bpy.data.objects['Combed undercoat and guard hairs'].data
get=runpy.run_path(str(d/'furdata.py'))['get']
def fixed():
 h=hashlib.sha256()
 for o in sorted(bpy.data.collections['Feline'].objects,key=lambda x:x.name):
    if o.type!='MESH':continue
    m=o.data
    for v in m.vertices:
        h.update(struct.pack('<Ifff',v.index,*v.co))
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

assert basis=='9aa5a782a1f99b41a9d31d81fd7a6ff4acd855775fea696f5bd6eba9ab9ecc49'
b=runpy.run_path(str(d/'brow.py'))
g=runpy.run_path(str(d/'bib.py'))
runpy.run_path(str(d/'optic.py'))
q,c=get(coat)
report=dict(brows=b['report'],chest=g['report'])
idx=np.flatnonzero(np.any(q!=p,axis=(1,2)))
a=np.flatnonzero(np.any(c!=r,axis=1))
assert np.array_equal(p[:,:2],q[:,:2])
assert np.array_equal(idx,np.union1d(b['ids'],g['ids']))
assert len(idx)==33636
print({**report,'moved':len(idx),'recolored':len(a)},flush=True)
assert basis==fixed()
assert np.isfinite(q).all() and np.isfinite(c).all()
assert np.array_equal(c[:,3],r[:,3])
newp,newc=get(coat)
assert np.array_equal(q,newp) and np.array_equal(c,newc)
assert np.all(np.linalg.norm(np.diff(q[idx],axis=1),axis=-1)>1.e-8)
np.save(d/'brows.npy',idx)
report.update(moved=int(len(idx)),recolored=int(len(a)),total_curves=len(p),mean_tip_shift_mm=float(np.linalg.norm(q[idx,-1]-p[idx,-1],axis=1).mean()*1000.),fixed_head_weights_uv_and_shapes=basis)
(d/'sweep.json').write_text(json.dumps(report,indent=2)+'\n')
s=bpy.context.scene
s.name='Companion | Glass 33'
s.render.filepath='//glass33.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-glass33.blend'),compress=True)
