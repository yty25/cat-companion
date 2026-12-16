"""Build Silvertip 39 from the verified Silvertip 39 neutral master. No external image files."""
from pathlib import Path
import bpy,hashlib,runpy,numpy as np,json,struct
d=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='c1fe663b3049c942db08ea724a7e7b5340183e499070a7f543dfa99fba805c1f'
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


runpy.run_path(str(d/'gather.py'))
q,c=get(coat)
assert basis==fixed() and np.array_equal(p[:,:2],q[:,:2]) and np.array_equal(c,r) and np.isfinite(q).all()
idx=np.flatnonzero(np.any(p!=q,axis=(1,2)))
assert np.array_equal(idx,np.load(d/'ruff.npy'))
(d/'ruff.json').write_text(json.dumps(idx.tolist(),separators=(',',':'))+'\n')
length=lambda path:np.linalg.norm(np.diff(path[idx],axis=1),axis=2)
ratio=length(q)/length(p)
change=np.linalg.norm(p[idx,-1]-q[idx,-1],axis=1)*1000
report=dict(moved=len(idx),coat_strands=len(q),skin_and_mesh_signature=basis,primary_position_sha256=hashlib.sha256(q.tobytes()).hexdigest(),fixed_roots_and_tangents=True,unchanged_color=True,tip_displacement_mm_p10_p50_p95_max=np.percentile(change,[10,50,95,100]).tolist(),edge_ratios=[float(ratio.min()),float(ratio.max())])
(d/'recomb.json').write_text(json.dumps(report,indent=2)+'\n')
np.save(d/'brows.npy',np.array(json.loads((d/'fringe.json').read_text()),dtype=int))
print('SILVERTIP39',report)
s=bpy.context.scene;s.name='Companion | Silvertip 39'
s.render.filepath='//silvertip39.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-silvertip39.blend'),compress=True)
