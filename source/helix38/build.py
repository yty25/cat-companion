"""Build Helix 38 from the verified Glint 37 neutral master. No external image files."""
from pathlib import Path
import bpy,hashlib,runpy,numpy as np,json,struct
d=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='d8cc75ac53ef6e276c4c6cf1c1e53f48666d558626c5dce2340224c18e3bfe73'
coat=bpy.data.objects['Combed undercoat and guard hairs'].data
get=runpy.run_path(str(d/'furdata.py'))['get']
def fixed():
    h=hashlib.sha256()
    for o in sorted(bpy.data.collections['Feline'].objects,key=lambda x:x.name):
        if o.type!='MESH':continue
        m=o.data
        ear=o.name.startswith('Pinna.')
        for v in m.vertices:
            if not ear:h.update(struct.pack('<Ifff',v.index,*v.co))
            for a in v.groups:h.update(struct.pack('<If',a.group,a.weight))
        if m.shape_keys and not ear:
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

def velvet(side):
    data=bpy.data.objects['Ear velvet.'+side].data
    return get(data)[0]
before={k:velvet(k) for k in 'LR'}
runpy.run_path(str(d/'helix38.py'))
runpy.run_path(str(d/'dye.py'))
q,c=get(coat)
assert basis==fixed() and np.array_equal(p,q)
assert np.array_equal(c[:,3],r[:,3]) and np.isfinite(c).all() and np.min(c)>=0
idx=np.flatnonzero(np.any(c!=r,axis=1))
assert len(idx)>300
ears={}
for k in 'LR':
 a=before[k]
 b=velvet(k)
 ears[k]=dict(curves=len(b),adjusted=int(np.any(a!=b,axis=(1,2)).sum()),max_raw_tip_mm=float(1000*np.linalg.norm(b[:,-1]-a[:,-1],axis=1).max()))
report=dict(tinted=len(idx),coat_strands=len(q),skin_and_mesh_signature=basis,primary_position_sha256=hashlib.sha256(q.tobytes()).hexdigest(),ears=ears)
(d/'recomb.json').write_text(json.dumps(report,indent=2)+'\n')
np.save(d/'brows.npy',np.array(json.loads((d/'fringe.json').read_text()),dtype=int))
print('HELIX38',report)
s=bpy.context.scene;s.name='Companion | Helix 38'
s.render.filepath='//helix38.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-helix38.blend'),compress=True)
