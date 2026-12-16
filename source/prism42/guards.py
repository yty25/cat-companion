"""Skin clearance for the re-combed hairs in a saved pose."""
from pathlib import Path
import json,bpy,numpy as np,runpy,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
skin=bpy.data.objects['Feline skin']
next(m for m in skin.modifiers if m.type=='SUBSURF').show_viewport=True
bpy.context.view_layer.update()
coat=bpy.data.objects['Combed undercoat and guard hairs']
dg=bpy.context.evaluated_depsgraph_get()
p=runpy.run_path(str(here/'furdata.py'))['get'](coat.evaluated_get(dg).data)[0]
ids_file=here/'ruff.npy'
ix=np.load(ids_file) if ids_file.exists() else np.asarray(json.loads((here.parent/'window40'/'ruff.json').read_text()),dtype=int)
tree=BVHTree.FromObject(skin,bpy.context.evaluated_depsgraph_get())
def distance(v):
    a=Vector(v);pt,n,_,dist=tree.find_nearest(a)
    return (a-pt).dot(n)
pts=p[ix]
free=np.empty((len(pts),7,3),dtype=np.float32)
free[:,::2]=pts[:,1:]
free[:,1::2]=.5*(pts[:,1:-1]+pts[:,2:])
dist=np.array([distance(v) for v in free.reshape(-1,3)]).reshape(-1,7)*1000
bad=dist.min(1)<0
skinhits=[]
for j,line in zip(ix,pts):
    for k in range(1,4):
        start=Vector(line[k]);edge=Vector(line[k+1])-start
        if tree.ray_cast(start,edge.normalized(),edge.length)[0] is not None:skinhits.append(int(j))
stats=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),sampled=len(ix),min_mm=float(dist.min()),below=ix[bad].tolist(),skin_hits=skinhits)
(here/(src.stem+'-groom.json')).write_text(json.dumps(stats,indent=2)+'\n')
print('Static clearance',len(ix),len(stats['below']),len(skinhits),dist.min())
