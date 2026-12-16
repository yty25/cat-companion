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
def brows():
    m=bpy.data.objects['Mystacial and brow whiskers'].data
    return {k.name:get(k.data,'co',3) for k in m.shape_keys.key_blocks}
after,w=local()
brow1=brows()
e=get(bpy.data.objects['Feline skin'].data.edges,'vertices',2,'i')
def length(p):return np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)

old=p.parent/'veil23'/'companion-veil23.blend'
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
b,eb,rb,cb=record()
old_ears=ears()
before,v=local()
assert a.keys()==b.keys() and before.keys()==after.keys()
assert all(np.array_equal(after[k],before[k]) for k in before)
for n in a:assert a[n][:2]==b[n][:2],n
changed_parts=sorted(k for k in a if a[k][-1]!=b[k][-1])
assert changed_parts==['Mystacial and brow whiskers','Pinna.L','Pinna.R'],changed_parts
assert [n for n in a if a[n][2]!=b[n][2]]==['Feline skin']
groups=bpy.data.objects['Feline skin'].vertex_groups
assert {groups[int(j)].name for j in np.argwhere(np.any(w!=v,axis=0)).flat}=={'Neck','Chest'}
assert np.array_equal(v>0,w>0) and np.max(np.abs(v.sum(1)-w.sum(1)))<1.e-6
n=np.any(w!=v,1)
assert n.sum()==237
brow0=brows()
def shafts(a):
 p=a.reshape(52,22,5,3).astype(float)*1000
 return p.mean(2),p[:,0].copy()
def lengths(p):return np.linalg.norm(np.diff(p,axis=1),axis=2).sum(1)
for k in brow0:
 x,r=shafts(brow1[k]);y,s=shafts(brow0[k])
 assert np.array_equal(r,s)
 assert np.max(abs((brow1[k]-brow1['Basis'])-(brow0[k]-brow0['Basis'])))<6.e-8
x,y=[shafts(q['Basis'])[0] for q in (brow1,brow0)]
dl=np.abs(lengths(x)-lengths(y))
assert dl.max()<.001 and np.all(np.linalg.norm(x[:,-1]-y[:,-1],axis=1)>.001)
def reversals(p):
 d=np.diff(p,axis=1)
 return int(((d[:,:-1]*d[:,1:]).sum(2)<0).any(axis=1).sum())
assert not any(reversals(q) for q in (ea,ra,x))
assert np.array_equal(ra[:,0],rb[:,0]) and np.max(np.abs(ea[:,0]-eb[:,0]))<1.e-6
report=dict(baseline='veil23',revision='willow24',unchanged_mesh_topology=len(a),rest_geometry_edits=changed_parts,
    skin_keys_unchanged=True,shoulder_vertices=int(n.sum()),peak_transfer=float(np.max(np.abs(w-v))),
    body_curve_roots_unchanged=len(ra),body_curves_changed=int(np.any(ra!=rb,axis=(1,2)).sum()),
    body_tints_changed=int(np.any(ca!=cb,axis=1).sum()),whisker_length_error_mm=float(dl.max()),whisker_roots_unchanged=len(x),pinnae={})
for side in ('L','R'):
 cur,ev,uvc,dc=new_ears[side]
 oldp,oldr,uvo,do=old_ears[side]
 assert np.array_equal(uvc,uvo) and np.array_equal(dc,do) and not reversals(cur)
 offset=np.linalg.norm(ev-oldr,axis=1)*1000
 assert offset.max()<3.5
 report['pinnae'][side]=dict(fixed_uv=len(cur),max_root_travel_mm=float(offset.max()),reshaped=int(np.any(cur!=oldp,axis=(1,2)).sum()))
print('CONTINUITY',report)
(p/'continuity.json').write_text(json.dumps(report,indent=2)+'\n')
