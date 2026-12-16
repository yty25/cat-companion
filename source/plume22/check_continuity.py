"""In Blender, compare a loaded neutral master with an adjacent previous neutral master.
Read-only verification. Refuse partial comparisons, including reordered groups or topology.
"""
from pathlib import Path
import bpy, hashlib, json, numpy as np, struct, sys

def digest(buf):
    return hashlib.sha256(buf).hexdigest()
def get(coll,key,n,typ='f'):
    data=np.empty((len(coll),n),typ)
    coll.foreach_get(key,data.ravel())
    return data
def ears():
    result={}
    for side in ('L','R'):
        ob=bpy.data.objects['Ear velvet.'+side]
        dep=bpy.context.evaluated_depsgraph_get()
        m=ob.data
        n=len(m.curves)
        assert n==18600
        p=get(m.attributes['position'].data,'vector',3).reshape(n,5,3)
        ev=get(ob.evaluated_get(dep).data.attributes['position'].data,'vector',3).reshape(n,5,3)
        radius=get(m.attributes['radius'].data,'value',1)
        uv=get(m.attributes['surface_uv_coordinate'].data,'vector',2)
        assert np.all(np.isfinite(p)) and np.all(np.isfinite(radius))
        assert np.min(radius)>=0.
        result[side]=(p,ev[:,0],uv,radius)
    return result
def record():
    c=bpy.data.collections['Feline']
    coat=bpy.data.objects['Combed undercoat and guard hairs']
    def roots(data):
        pos=get(data.attributes['position'].data,'vector',3)
        assert len(pos)==5*len(data.curves)
        return pos.reshape(-1,5,3)
    evaluated=roots(coat.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    raw=roots(coat.data)
    out={}
    for ob in c.objects:
        if ob.type!='MESH': continue
        m=ob.data
        topo=digest(get(m.loops,'vertex_index',1,'i').tobytes()+get(m.polygons,'loop_start',1,'i').tobytes())
        groups=[g.name for g in ob.vertex_groups]
        weights=bytearray()
        for v in m.vertices:
            weights.extend(struct.pack('<I',len(v.groups)))
            for g in v.groups:weights.extend(struct.pack('<If',g.group,g.weight))
        out[ob.name]=(topo,groups,digest(weights),digest(get(m.vertices,'co',3).tobytes()))
    return out,evaluated,raw,get(coat.data.attributes['root_tint'].data,'color',4)
p=Path(bpy.data.filepath).parent
a,ea,ra,ca=record()
new_ears=ears()
def local():
    skin=bpy.data.objects['Feline skin']
    keys=skin.data.shape_keys.key_blocks
    w=np.zeros((len(skin.data.vertices),len(skin.vertex_groups)),np.float64)
    for v in skin.data.vertices:
        for g in v.groups:w[v.index,g.group]=g.weight
    return {k.name:get(k.data,'co',3) for k in keys},w
after,w=local()
old=p.parent/'focus21'/'companion-focus21.blend'
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
b,eb,rb,cb=record()
old_ears=ears()
before,v=local()
assert a.keys()==b.keys() and before.keys()==after.keys()
for n in a:
    assert a[n][:2]==b[n][:2] and a[n][-1]==b[n][-1],n
    if n!='Feline skin':assert a[n][2]==b[n][2],n
mask=np.any(v!=w,axis=1)
x,y,z=before['Basis'][mask].T*1e3
assert mask.sum()==754 and min(abs(x))>5.6 and z.min()>151.5 and z.max()<321 and y.min()>-202.5 and y.max()<-58.2
assert np.all(np.count_nonzero(w[mask],axis=1)<=4) and np.max(abs(w[mask].sum(axis=1)-1))<1e-6
poses={}
for key in after:
    if key not in ['Relax.L','Relax.R']:
        assert np.array_equal(before[key],after[key]),key
        continue
    delta=np.linalg.norm(after[key]-before[key],axis=-1)*1e3
    changed=delta>0
    x,y,z=before['Basis'][changed].T*1e3
    if key=='Relax.R':x=-x
    assert 0<changed.sum()<330 and x.min()>5.7 and x.max()<34.6 and y.max()<-219 and delta.max()<1.6
    poses[key]=dict(vertices=int(changed.sum()),max_movement_mm=round(float(delta.max()),6))
assert len(poses)==2
assert np.array_equal(ra[:,0],rb[:,0])
error=np.max(np.linalg.norm(ea[:,0]-eb[:,0],axis=-1))
assert error<1.e-6
report=dict(baseline='focus21',revision='plume22',relax_targets=poses,changed_neck_weights=int(mask.sum()),unchanged_mesh_topology_and_rest_positions=len(a),
            body_curve_roots_unchanged=len(ra),max_evaluated_root_offset_mm=round(float(error)*1000,7),
            body_curves_changed=int(np.sum(np.any(ra!=rb,axis=(1,2)))),body_tints_changed=int(np.sum(np.any(ca!=cb,axis=1))))
report['pinnae']={}
for side in ('L','R'):
    cur,rc,uvc,dc=new_ears[side]
    oldp,ro,uvo,do=old_ears[side]
    assert np.array_equal(cur[:,0],oldp[:,0]) and np.array_equal(uvc,uvo)
    offset=np.max(np.linalg.norm(rc-ro,axis=-1))
    assert offset<1.e-6
    report['pinnae'][side]=dict(fixed_roots=len(cur),max_evaluated_root_offset_mm=round(float(offset)*1000.,7),unchanged_uv=True,
              reshaped=int(np.any(cur!=oldp,axis=(1,2)).sum()),radius_changes=int((dc!=do).sum()))
print('CONTINUITY',report)
(p/'continuity.json').write_text(json.dumps(report,indent=2)+'\n')
