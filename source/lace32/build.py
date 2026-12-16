"""Apply the brow and face groom on a neutral Iris 31."""
from pathlib import Path
import bpy,hashlib,runpy,numpy as np,json,struct
d=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='67c51e7e9adddd28e0490ff4c05634cb01a712c9c0e84c13270c323ebfe7e57a'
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
q,c,report=runpy.run_path(str(d/'filaments.py'))['comb'](p,r)
idx=np.flatnonzero(np.any(q!=p,axis=(1,2)))
a=np.flatnonzero(np.any(c!=r,axis=1))
assert np.array_equal(p[:,:2],q[:,:2])
with np.load(d/'excursions.npz',allow_pickle=False) as f:
    ids,initial,solved=f['ids'],f['orig'],f['new']
    assert len(ids)==1284 and np.isin(ids,idx).all() and np.allclose(q[ids],initial,rtol=0,atol=1e-7)
    q[ids]=solved
def quality(u):
    diff=np.diff(u.astype(float),axis=1)
    n=diff/np.linalg.norm(diff,axis=2)[:,:,None]
    return (n[:,1:]*n[:,:-1]).sum(2).min(1)
kink=idx[quality(q[idx])<.14]
for _ in range(8):
    m=kink[quality(q[kink])<.17]
    if not len(m):break
    q[m,1:-1]=.17*q[m,:-2]+.66*q[m,1:-1]+.17*q[m,2:]
assert quality(q[idx]).min()>.05
assert np.array_equal(p[:,0],q[:,0])
report.update(clearance_adjusted=len(ids),smoothed=len(kink),min_turn_cos=float(quality(q[idx]).min()))
print({**report,'moved':len(idx),'recolored':len(a)},flush=True)
coat.attributes['position'].data.foreach_set('vector',q.flatten())
coat.attributes['root_tint'].data.foreach_set('color',c.flatten())
coat.update_tag()
bpy.context.view_layer.update()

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
s.name='Companion | Lace 32'
s.render.filepath='//lace32.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-lace32.blend'),compress=True)
