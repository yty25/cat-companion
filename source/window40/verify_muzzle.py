from pathlib import Path
import bpy, numpy as np,json,hashlib,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
skin=bpy.data.objects['Feline skin']
coat=bpy.data.objects['Combed undercoat and guard hairs']
dep=bpy.context.evaluated_depsgraph_get()
def field(c,key,n):
    a=np.empty((len(c),n),np.float32)
    c.foreach_get(key,a.ravel())
    return a
def asmesh(ob):return ob.evaluated_get(dep).data
def co(c): return field(c,'co',3).astype(float)*1000.
def array(me):return co(me.vertices)
def fingerprint(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def wc(o):
    return hashlib.sha256(str([(v.index,[(g.group,g.weight) for g in v.groups]) for v in o.data.vertices]).encode()).hexdigest()
O=bpy.data.objects
names=['Feline skin','Nose leather','Nostril -1','Nostril 1','Philtrum and lip corners','Mystacial and brow whiskers']
raw=array(skin.data);x,y,z=raw.T
H=skin.vertex_groups['Head'].index
weights=np.array([sum(g.weight for g in v.groups if g.group==H) for v in skin.data.vertices])
shk=skin.data.shape_keys.key_blocks
delta=np.array([co(k.data)-co(shk['Basis'].data) for k in shk])
moved=np.max(np.linalg.norm(delta,axis=2),axis=0)
zone=(abs(x)<36.)&(y<-230.)&(z>221.)&(z<263.)
def span(a):return np.round(np.stack([np.min(a,axis=0),np.max(a,axis=0)]),3).tolist()
def hairs(c):return field(c.attributes['position'].data,'vector',3).reshape(-1,5,3).astype(float)*1000.
def digest(ob):
    m=ob.data
    return [wc(ob),fingerprint(np.array([e.vertices[:] for e in m.edges])),fingerprint(np.array([f.vertex_index for f in m.loops])),[(l.name,fingerprint(field(l.data,'uv',2))) for l in m.uv_layers]]

arg=sys.argv[sys.argv.index('--')+1:]
assert len(arg)==1 and arg[0] in {'baseline','compare'}
baseline=arg[0]=='baseline'
anchor=path/'attachments.npz'
assert all(abs(k.value)<1.e-6 for k in list(shk)[1:])
assert coat.data.surface==skin and coat.data.surface_uv_map=='Follicle attachment'
assert skin.modifiers.get('Subdivision | editable cage').levels==2
def cv(ob):return field(ob.data.attributes['surface_uv_coordinate'].data,'vector',2)
signatures={name:digest(O[name]) for name in names}
signatures['hair_uv']=fingerprint(cv(coat))
facets=asmesh(skin);facets.calc_loop_triangles()
tri=np.empty((len(facets.loop_triangles),3),np.int32)
facets.loop_triangles.foreach_get('vertices',tri.ravel())
P=array(facets)
tree=BVHTree.FromPolygons(P.tolist(),tri.tolist(),all_triangles=True)
def signed(x):
    q=Vector(x)
    v,n,_,_=tree.find_nearest(q)
    return (q-v).dot(n)
def stats(a):return np.round(np.quantile(a,[0,.01,.5,.99,1]),6).tolist()
def shape(ob):
    blocks=ob.data.shape_keys.key_blocks
    return np.array([co(k.data)-co(blocks[0].data) for k in blocks])
def projection(a):
    near=np.array([(*pt[:],face) for pt,n,face,d in map(tree.find_nearest,a)])
    trip=tri[near[:,3].astype(int)]
    v0,v1,v2=P[trip].transpose(1,0,2)
    n=np.cross(v1-v0,v2-v0)
    n/=np.einsum('ij,ij->i',n,n)[:,None]
    b=np.einsum('ij,ij->i',n,np.cross(near[:,:3]-v0,v2-v0))
    c=np.einsum('ij,ij->i',n,np.cross(v1-v0,near[:,:3]-v0))
    return trip,np.column_stack([1.-b-c,b,c])
def shift(p,t,w):return np.einsum('ij,ijk->ik',w,p[t])
live=hairs(asmesh(coat))
raw_hair=hairs(coat.data)
x,y,z=live[:,0].T
m=(abs(x)<36.)&(y<-230.)&(z>221.)&(z<263.)
if baseline:ids=np.flatnonzero(m)
else:
    data=np.load(anchor)
    ids=data['ids']
p=live[ids]
free=np.empty((len(p),7,3))
free[:,::2]=p[:,1:]
free[:,1::2]=.5*(p[:,1:-1]+p[:,2:])
dist=np.array([signed(q) for q in free.reshape(-1,3)]).reshape(-1,7)
vf=np.diff(p,axis=1)
gaps=np.array([signed(q) for q in p[:,0]])
whisk=O[names[-1]]
roots=array(asmesh(whisk)).reshape(-1,22,5,3)[:,0].mean(1)
wdepth=np.array([signed(q) for q in roots])
lip=array(asmesh(O[names[-2]])).reshape(-1,8,3).mean(1)
lgap=np.array([signed(q) for q in lip])
nose=array(asmesh(O['Nose leather'])).reshape(49,97,3)
rim=np.concatenate([nose[0],nose[-1],nose[:,0],nose[:,-1]])
rimdist=np.array([signed(q) for q in rim])
stats0=dict(master=Path(bpy.data.filepath).name,static_cage_points=int(zone.sum()),min_head=float(weights[zone].min()),max_shape_delta_mm=float(moved[zone].max()),hair_count=len(live),region_count=len(ids),root_signed_mm=stats(gaps),lip_signed_mm=stats(lgap),alar_signed_mm=stats(rimdist),whisker_signed_mm=stats(wdepth),free_min_mm=dist.min(0).tolist(),below_control_or_midpoint=(dist<0).sum(0).tolist(),folded=int(((vf[:,1:]*vf[:,:-1]).sum(2)<=0.).any(1).sum()))
sig=json.dumps(signatures)
full=np.vstack((p[:,0],roots,lip,rim))
if baseline:
    ti,bary=projection(full)
    np.savez(anchor,ti=ti,bary=bary,full=full,ids=ids,P=P,raw=raw,sig=sig,d=delta,wd=shape(whisk),dist=dist,depth=gaps,raw_roots=raw_hair[ids,0])
else:
    expected=data['full']+shift(P-data['P'],data['ti'],data['bary'])
    err=np.linalg.norm(expected-full,axis=1)
    n=len(ids)
    diff=np.linalg.norm(raw-data['raw'],axis=1)
    touched=diff>.0001
    stats0.update(
        memberships_uv_topology_exact=bool(data['sig']==sig),
        changed_cage=int(touched.sum()),
        moved_non_head=int(np.sum(touched&(weights<.99999))),
        key_transfer_error_mm=float(abs(delta-data['d']).max()),
        brow_transfer_error_mm=float(abs(shape(whisk)-data['wd']).max()),
        new_free_below=int(((data['dist']>=0)&(dist<0)).sum()),
        signed_depth_drift_mm=stats(abs(data['depth']-gaps)),
        root_transport_error_mm=stats(err[:n]),
        bristle_transport_error_mm=stats(err[n:n+52]),
        lip_transport_error_mm=stats(err[n+52:n+52+len(lip)]),
        rim_transport_error_mm=stats(err[-len(rim):]),
        moved_raw_follicles=int((np.linalg.norm(raw_hair[ids,0]-data['raw_roots'],axis=1)>.0001).sum()))
print(json.dumps(stats0,indent=2),flush=True)
(path/(arg[0]+'.json')).write_text(json.dumps(stats0,indent=2))
if not baseline:
    assert stats0['memberships_uv_topology_exact']
    assert stats0['key_transfer_error_mm']<.0001 and stats0['brow_transfer_error_mm']<.0001
    assert stats0['moved_non_head']==0 and stats0['new_free_below']==0 and stats0['folded']==0
    assert err[:n].max()<.001 and err[n:n+52].max()<.012
    assert max(abs(lgap))<.1 and max(abs(rimdist))<.25 and wdepth.min()>-.30 and wdepth.max()<-.055
print('PASS',arg[0],flush=True)
