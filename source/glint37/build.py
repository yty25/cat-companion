"""Build Glint 37 from the verified Willow 36 neutral master. No external image files."""
from pathlib import Path
import bpy,hashlib,runpy,numpy as np,json,struct
d=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='48700e2e4ce42a9e4a090983648c8a3a2df9dc18e35849766faeecc762e1a020'
coat=bpy.data.objects['Combed undercoat and guard hairs'].data
get=runpy.run_path(str(d/'furdata.py'))['get']
def fixed():
    h=hashlib.sha256()
    for o in sorted(bpy.data.collections['Feline'].objects,key=lambda x:x.name):
        if o.type!='MESH':continue
        m=o.data
        tear=o.name.startswith('Tear meniscus.')
        for v in m.vertices:
            if not tear:h.update(struct.pack('<Ifff',v.index,*v.co))
            for a in v.groups:h.update(struct.pack('<If',a.group,a.weight))
        if m.shape_keys and not tear:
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
for file in ['meniscus','fringe','glint']:
    runpy.run_path(str(d/(file+'.py')))
q,c=get(coat)
idx=np.flatnonzero(np.any(q!=p,axis=(1,2)))
assert basis==fixed() and np.array_equal(p[:,0],q[:,0]) and np.array_equal(c,r)
assert np.array_equal(idx,np.load(d/'brows.npy')) and np.isfinite(q).all()
v=np.diff(q[idx],axis=1)
L=np.linalg.norm(v,axis=2)
dots=np.sum(v[:,1:]*v[:,:-1],axis=2)/(L[:,1:]*L[:,:-1])
assert L.min()>1.e-6 and np.min(dots)>0
delta=np.linalg.norm(q[idx,-1]-p[idx,-1],axis=1)*1000
report=dict(moved=len(idx),coat_strands=len(q),root_uv_mesh_weights_except_tear_shape=basis,tip_motion_mm=[float(z) for z in np.quantile(delta,[0,.5,1])],min_cosine=float(dots.min()))
(d/'recomb.json').write_text(json.dumps(report,indent=2)+'\n')
for mat in [bpy.data.materials['Moist cornea']]+[bpy.data.objects['Eye.'+s].data.materials[0] for s in 'LR']:
    for l in mat.node_tree.links:
        if l.to_node.name.startswith('Glint |') or l.from_node.name.startswith('Glint |'):
            assert l.is_valid and l.from_socket.enabled and l.to_socket.enabled,(mat,l.from_node.name,l.to_node.name)
s=bpy.context.scene;s.name='Companion | Glint 37'
s.render.filepath='//glint37.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-glint37.blend'),compress=True)
