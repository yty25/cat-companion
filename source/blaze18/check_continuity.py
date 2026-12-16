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
old=p.parent/'iris17'/'companion-iris17.blend'
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
b,eb,rb,cb=record()
assert a.keys()==b.keys()
for n in a:
    assert a[n][:3]==b[n][:3],n
changes=sorted(k for k in a if a[k][-1]!=b[k][-1])
assert changes==sorted(['Nose leather','Nostril -1','Nostril 1','Philtrum and lip corners'])
assert np.array_equal(ra[:,0],rb[:,0])
error=np.max(np.linalg.norm(ea[:,0]-eb[:,0],axis=-1))
assert error<1.e-6
report=dict(baseline='iris17',revision='blaze18',same_mesh_topology_and_weights=len(a),adjusted_mesh_vertices_in=changes,
            body_curve_roots_unchanged=len(ra),max_evaluated_root_offset_mm=round(float(error)*1000,7),
            body_curves_changed=int(np.sum(np.any(ra!=rb,axis=(1,2)))),body_tints_changed=int(np.sum(np.any(ca!=cb,axis=1))))
print('CONTINUITY',report)
(p/'continuity.json').write_text(json.dumps(report,indent=2)+'\n')
