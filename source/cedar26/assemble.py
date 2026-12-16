"""Incremental Blender edit on the neutral Opal 25 master, with groom and topology checks."""
import bpy,runpy,numpy as np,hashlib,json,struct
from pathlib import Path
d=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).name=='companion-opal25.blend'
obj=bpy.data.objects['Combed undercoat and guard hairs']
coat=obj.data
get=runpy.run_path(str(d/'furdata.py'))['get']
def attr(k,n):
    items=coat.attributes[k].data
    x=np.empty((len(items),n),'f')
    items.foreach_get('vector',x.ravel())
    return x
def signature():
    h=hashlib.sha256()
    for o in sorted(bpy.data.collections['Feline'].objects,key=lambda u:u.name):
        if o.type!='MESH':continue
        m=o.data
        h.update(str([(g.index,g.name) for g in o.vertex_groups]).encode())
        for v in m.vertices:
            h.update(struct.pack('<II',v.index,len(v.groups)))
            for a in v.groups:h.update(struct.pack('<If',a.group,a.weight))
        for coll,prop in [(m.loops,'vertex_index'),(m.polygons,'loop_start')]:
            x=np.empty(len(coll),'i')
            coll.foreach_get(prop,x);h.update(x.tobytes())
    return h.hexdigest()
def reversals(p):
    u=np.diff(p,axis=1)
    assert np.isfinite(p).all()
    return int((np.sum(u[:,:-1]*u[:,1:],axis=2)<=0).any(1).sum())
initial,tint=get(coat)
fixed=signature();uv=attr('surface_uv_coordinate',2)
def apply(part):runpy.run_path(str(d/(part+'.py')))
apply('roots')
moved,_=get(coat)
apply('velvet')
apply('liftcoat')
centre,_=get(coat)
apply('locks')
apply('lining')
apply('pool')
bpy.context.view_layer.update()
p,c=get(coat)
ev,_=get(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
assert np.array_equal(moved[:,0],p[:,0]) and np.array_equal(uv,attr('surface_uv_coordinate',2))
assert signature()==fixed
report=dict(fixed_uv=len(p),muzzle_combing=int(np.any(centre!=moved,axis=(1,2)).sum()),cheek_combing=int(np.any(p!=centre,axis=(1,2)).sum()),pigment=int(np.any(tint!=c,axis=1).sum()),raw_direction_reversals=reversals(p),evaluated_direction_reversals=reversals(ev),topology_weights_sha256=fixed)
print(report,flush=True)
assert not reversals(p) and not reversals(ev)
(d/'fibres.json').write_text(json.dumps(report,indent=2)+'\n')
s=bpy.context.scene;s.name='Companion | Cedar 26'
s.render.filepath='//cedar-portrait.png';s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-cedar26.blend'),compress=True)
