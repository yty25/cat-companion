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
def basis():
    return get(bpy.data.objects['Feline skin'].data.shape_keys.key_blocks['Basis'].data,'co',3)
lid=basis()
old=p.parent/'velvet20'/'companion-velvet20.blend'
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
b,eb,rb,cb=record()
old_ears=ears()
delta=np.linalg.norm(basis()-lid,axis=-1)*1000
assert 0 < delta.max() < 1.35 and 0 < (delta>.001).sum() < 180
assert a.keys()==b.keys()
for n in a:
    assert a[n][:3]==b[n][:3],n
changes=sorted(k for k in a if a[k][-1]!=b[k][-1])
assert changes==sorted(["Nose leather","Mystacial and brow whiskers","Philtrum and lip corners"])
assert np.array_equal(ra[:,0],rb[:,0])
error=np.max(np.linalg.norm(ea[:,0]-eb[:,0],axis=-1))
# Rest coordinates are identical. Evaluated curves follow the new eyelid shape.
shift=np.linalg.norm(ea[:,0]-eb[:,0],axis=-1)
target=eb[shift>1.e-6,0,:]*1e3
print("TARGET",len(target),float(error),target.min(axis=0,initial=999),target.max(axis=0,initial=-999),flush=True)
assert len(target) and np.max(np.abs(target[:,0]))<43 and np.max(target[:,1])<-224
assert np.min(target[:,2])>263 and np.max(target[:,2])<310 and error<.0016
report=dict(baseline='velvet20',revision='focus21',lid_cage_vertices_over_1um=int((delta>.001).sum()),peak_lid_delta_mm=round(float(delta.max()),6),same_mesh_topology_and_weights=len(a),adjusted_mesh_vertices_in=changes,
            body_curve_roots_unchanged=len(ra),evaluated_roots_following_eyelids=len(target),max_evaluated_root_offset_mm=round(float(error)*1000,7),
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
