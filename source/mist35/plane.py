"""Comb the inner corners over the curved orbital ridge. Preserve every embedded root."""
import bpy,numpy as np,runpy
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(__file__).resolve().parent
get=runpy.run_path(str(d/'furdata.py'))['get']
coat=bpy.data.objects['Combed undercoat and guard hairs']
skin=bpy.data.objects['Feline skin']
dep=bpy.context.evaluated_depsgraph_get()
tree=BVHTree.FromObject(skin,dep)
raw,r=get(coat.data)
def live():return get(coat.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)[0]
act=live()
x,y,z=raw[:,0].T*1000
zone=np.flatnonzero((y<-231)&(np.abs(x)<14.)&(z>280.)&(z<305.5))
def gap(p):
    q,n,_,_=tree.find_nearest(Vector(p))
    return (Vector(p)-q).dot(n)*1000.
def sample(S):
    t=np.empty((len(S),7,3));t[:,::2]=S[:,1:];t[:,1::2]=(S[:,1:-1]+S[:,2:])*.5
    return np.array([gap(a) for a in t.reshape(-1,3)]).reshape(len(S),7)
base=sample(act[zone])
bad=base.min(1)<.119
ids=zone[bad]
a=act[ids].astype(float)*1000.
b=raw[ids].astype(float)*1000.
u=a-a[:,:1]
U,_,V=np.linalg.svd(u.transpose(0,2,1)@(b-b[:,:1]))
U[np.linalg.det(U@V)<0,:,-1]*=-1
rot=U@V
N=np.array([tree.find_nearest(Vector(v))[1][:] for v in act[ids,0]])
# Reduce transverse extension near the eye and brush upwards, tangent to the head.
side=np.sign(a[:,0,0]);y=a[:,0,1];z=a[:,0,2]
t=np.linspace(0,1,5)[None,:]
severity=np.clip((.135-base[bad].min(1))/.88,0,1.)
l=np.linalg.norm(np.diff(a,axis=1),axis=2).sum(1)
tan=u-(u*N[:,None]).sum(-1)[:,:,None]*N[:,None]
higher=np.array([0.,0.,1.])-N*N[:,2:3]
higher/=np.maximum(.1,np.linalg.norm(higher,axis=1,keepdims=True))
skew=severity*np.clip((292.-z)*.12,0.,1.)
feather=(.48+.21*np.sin(3.*y-1.5*z+.76*a[:,0,0]))*skew
offset=tan*(1.-.76*skew[:,None,None])+higher[:,None]*(feather[:,None]*l[:,None]*t)[:,:,None]
# Cubic-like, wider initial lift, then lay tips down.
h=np.maximum((u*N[:,None]).sum(-1),(.76+severity[:,None]*.45)*t**.60)
target=a[:,:1]+offset+h[:,:,None]*N[:,None]
def update():
    raw[ids,1:]=((b[:,1:]+(target-a)[:,1:]@rot)*.001).astype('f')
    coat.data.attributes['position'].data.foreach_set('vector',raw.ravel())
    coat.data.update_tag();coat.update_tag();bpy.context.view_layer.update()
    return live()
for turn in range(5):
    result=update()
    err=np.linalg.norm(result[ids]*1000.-target,axis=2)
    s=sample(result[ids])
    print('EVAL',turn,err.max(),s.min(),(s.min(1)<.116).sum(),flush=True)
    if s.min()>=.116:break
    repair=np.flatnonzero(s.min(1)<.116)
    if turn==0:
        for j in repair[::6]:print('DEEP',ids[j],a[j,0].round(2),N[j].round(2),s[j].round(3))
    dN=np.column_stack((-.24*side[repair],-np.ones(len(repair)),.47*np.ones(len(repair))))
    w=t[:,:,None]
    target[repair]=a[repair,:1]+dN[:,None]*(.83+.26*turn)*w**.62+N[repair,None]*w**.61*.55+higher[repair,None]*(.27*l[repair,None,None]*w)
assert np.all(result[:,0]==act[:,0])
report=dict(count=len(ids),zone=int(len(zone)),trial_below=int((base.min(1)<0).sum()),min_before_mm=float(base.min()),after_mm=float(s.min()),max_error_mm=float(err.max()))
print('Lift',report,flush=True)
