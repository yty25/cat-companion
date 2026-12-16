"""Prevent free points from turning below the muzzle. Roots retain their natural burial."""
from pathlib import Path
import runpy,bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(__file__).resolve().parent
dep=bpy.context.evaluated_depsgraph_get()
get=runpy.run_path(str(d/'furdata.py'))['get']
ob=bpy.data.objects['Combed undercoat and guard hairs']
def evaluate():return get(ob.evaluated_get(dep).data)[0]
raw,_=get(ob.data)
full=evaluate()
x,y,z=full[:,0].T*1000.
region=np.flatnonzero((y<-232)&(z>226)&(z<270)&(abs(x)<35.))
skin=BVHTree.FromObject(bpy.data.objects['Feline skin'],dep)
def nearest(v):
    pt=Vector(v)
    q,n,_,ds=skin.find_nearest(pt)
    return (pt-q).dot(n)*1000.,*n
def query(a):
    return np.array([nearest(v) for v in a.reshape(-1,3)]).reshape(*a.shape[:2],4)
def samples(p):
    return query(np.stack([.5*(p[:,1:]+p[:,:-1]),p[:,1:]],axis=2).reshape(-1,8,3))
def update(a):
    ob.data.attributes['position'].data.foreach_set('vector',a.ravel())
    ob.data.update_tag();ob.update_tag()
    bpy.context.view_layer.update()
def turn(p):
    u=np.diff(p,axis=1)
    return np.min((u[:,1:]*u[:,:-1]).sum(2),axis=1)<=0
test=samples(full[region])
dist=test[:,:,0]
# The first half segment passes under the skin by design. Require each
# subsequent control and midpoint to clear the surface in the rest pose.
ix=region[(dist[:,1:]<.024).any(1)]
print('BELOW',len(ix),dist.min(0),flush=True)
p=full[ix].astype(float)
start=p.copy()
for it in range(6):
    q=samples(p)
    free=q[:,1::2];mids=q[:,2::2]
    offset=np.maximum(.056-free[:,:,0],0)[:,:,None]*free[:,:,1:]
    lift=np.maximum(.044-mids[:,:,0],0)[:,:,None]*mids[:,:,1:]
    offset[:,1:]+=.44*lift;offset[:,:-1]+=.44*lift
    p[:,1:]+=.001*offset
    if it<2:
        p[:,1:-1]=.18*p[:,:-2]+.64*p[:,1:-1]+.18*p[:,2:]
    bad=turn(p)
    if bad.any():
        p[bad,1:-1]=.42*p[bad,:-2]+.16*p[bad,1:-1]+.42*p[bad,2:]
    if not bad.any() and q[:,1:,0].min()>.002:break
assert not turn(p).any(),turn(p).sum()
# The evaluated-to-rest displacement is a per-curve rotation.
jac=[]
for axis in np.eye(3):
    a=raw.copy()
    a[ix,1:]+=.001*axis
    update(a)
    jac.append((evaluate()[ix,1]-start[:,1])*1000.)
J=np.stack(jac,axis=-1)
assert np.linalg.det(J).min()>.98
delta=np.linalg.solve(J,(p-start).transpose(0,2,1)).transpose(0,2,1)
raw[ix,1:]+=delta[:,1:]
update(raw)
done=evaluate()
assert np.array_equal(done[:,0],full[:,0])
err=np.linalg.norm(done[ix]-p,axis=2)*1000
assert err.max()<.001
qc=samples(done[ix])[:,1:,0]
print('NEW RANGE',qc.min(),err.max(),turn(done[ix]).sum(),flush=True)
assert qc.min()>.0
(d/'liftcoat.json').write_text(json.dumps(dict(region=len(region),combed=len(ix),min_free_before_mm=float(dist[:,1:].min()),lowest_adjusted_free_mm=float(qc.min()),maximum_fit_error_mm=float(err.max())),indent=2)+'\n')
