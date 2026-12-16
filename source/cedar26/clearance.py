"""At rest, measure signed distance at the first four free controls and segment midpoints."""
from pathlib import Path
import bpy,runpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(__file__).resolve().parent
dep=bpy.context.evaluated_depsgraph_get()
get=runpy.run_path(str(d/'furdata.py'))['get']
ob=bpy.data.objects['Combed undercoat and guard hairs']
coat=ob.evaluated_get(dep).data
p,_=get(coat)
x,y,z=p[:,0].T*1000.
i=np.flatnonzero((y<-232)&(z>226)&(z<270)&(abs(x)<35.))
skin=BVHTree.FromObject(bpy.data.objects['Feline skin'],dep)
def sample(v):
    pt=Vector(v)
    q,n,_,ds=skin.find_nearest(pt)
    return (pt-q).dot(n)*1000.
def read(a):
    return np.asarray([sample(v) for v in a.reshape(-1,3)]).reshape(a.shape[:2])
pts=p[i]
free=read(pts[:,1:])
mids=read((pts[:,1:]+pts[:,:-1])*.5)
root=read(pts[:,:1])
report={'sampled_fibres':len(i),'controls_below':(free<0).sum(0).tolist(),'midpoints_below':(mids<0).sum(0).tolist(),'min_clearance_mm':float(min(free.min(),mids.min())),'root_signed_mm':np.percentile(root,[0,1,50,99,100]).tolist()}
print('CLEARANCE',report,flush=True)
(d/(Path(bpy.data.filepath).stem+'-clearance.json')).write_text(json.dumps(report,indent=2)+'\n')
