"""Apply the outer cheek groom and upper iris shading on a neutral Chin 30."""
from pathlib import Path
import bpy,hashlib,runpy,numpy as np,json,struct
d=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='ae980cff352818a2cf0c27943a835704a0173ec1a224fb3ae84ddc46ed939adb'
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
# The previous version's two test selections, numeric curve indices only.
with np.load(d/'regions.npz',allow_pickle=False) as sel:
    for name,count in [('changes',44096),('ruff-ids',23797)]:
        v=sel[name]
        assert v.shape==(count,) and v.dtype.kind in 'iu' and v.min()>=0 and v.max()<509091
        np.save(d/(name+'.npy'),v)
basis=fixed()
p,col=get(coat)
temple=runpy.run_path(str(d/'temples.py'))['temple_ids']
runpy.run_path(str(d/'translucency.py'))
a,tint=get(coat)
assert basis==fixed() and np.array_equal(col,tint) and np.array_equal(p[:,0],a[:,0])
assert np.array_equal(np.sort(temple),np.flatnonzero((a!=p).any((1,2))))
assert len(temple)==12962
np.save(d/'temples.npy',temple)
report=dict(unchanged_geometry_weights_shapes_and_uv=basis,all_body_curves=len(p),temples=len(temple),tips_mm=np.percentile(np.linalg.norm(a[temple,-1]-p[temple,-1],axis=1)*1000,[50,95,100]).tolist())
print(report,flush=True)
(d/'sweep.json').write_text(json.dumps(report,indent=2)+'\n')
s=bpy.context.scene
s.name='Companion | Iris 31'
s.render.filepath='//iris31.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-iris31.blend'),compress=True)
