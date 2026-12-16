from pathlib import Path
import bpy,numpy as np, json,hashlib
from mathutils.bvhtree import BVHTree
src=Path(bpy.data.filepath);d=Path(__file__).resolve().parent
dg=bpy.context.evaluated_depsgraph_get()
skin=bpy.data.objects['Feline skin'];sub=next(m for m in skin.modifiers if m.type=='SUBSURF')
sub.show_viewport=True;bpy.context.view_layer.update()
def surf(o):
    return BVHTree.FromObject(o,dg)
st=surf(skin)
rows={}
for s in 'LR':
 o=bpy.data.objects['Pinna.'+s]
 ev=o.evaluated_get(dg)
 depths=[]
 for v in ev.data.vertices:
    p=skin.matrix_world.inverted()@ev.matrix_world@v.co
    q,n,_,dist=st.find_nearest(p)
    depths.append(float((p-q).dot(n)*1000))
 ds=np.array(depths)
 stats=dict(inside=int((ds<0).sum()),outside=int((ds>=0).sum()),max_depth_mm=-float(ds.min()),max_relief_mm=float(ds.max()))
 print(src.stem,s,stats)
 rows[s]=stats
 assert stats['inside']>5 and stats['max_depth_mm']>1.
(d/(src.stem+'-socket.json')).write_text(json.dumps(dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),sides=rows),indent=2)+'\n')
