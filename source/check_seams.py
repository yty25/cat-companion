from mathutils.bvhtree import BVHTree
import bpy,numpy as np,json
from pathlib import Path
dep=bpy.context.evaluated_depsgraph_get()
def bvh(name):
 return BVHTree.FromObject(bpy.data.objects[name],dep)
def positions(name):
 ob=bpy.data.objects[name].evaluated_get(dep)
 return np.array([(ob.matrix_world@v.co)[:] for v in ob.data.vertices])
def gaps(bvh,pts):
 return np.array([bvh.find_nearest(p)[3]*1000 for p in pts])
skin=bvh('Feline skin')
nose=bvh('Nose leather')
report={}
def stats(name,dist,threshold):
 report[name]={'median_mm':round(float(np.median(dist)),4),'max_mm':round(float(np.max(dist)),4)}
 print(name,report[name])
 assert np.max(dist)<threshold
for s in ('1','-1'):
 stats('Nostril '+s,gaps(nose,positions('Nostril '+s)),.15)
pts=positions('Nose leather').reshape(49,97,3)
stats('alar edge',gaps(skin,np.concatenate([pts[0],pts[-1],pts[:,0],pts[:,-1]])),.25)
pts=positions('Philtrum and lip corners').reshape(-1,8,3).mean(axis=1)
stats('lip centreline',gaps(skin,pts),.1)
pts=positions('Mystacial and brow whiskers').reshape(-1,22,5,3)[:,0].mean(axis=1)
stats('bristle roots',gaps(skin,pts),.3)
Path(__file__).with_name('facial-distances.json').write_text(json.dumps(report,indent=2))
