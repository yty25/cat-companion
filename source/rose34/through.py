"""Intersect each edited free span against evaluated geometry in six head poses."""
from pathlib import Path
here=Path(__file__).resolve().parent
exec((here/'verify_angles.py').read_text().split('def distances(points):')[0])
def hit(tree,a,b):
    direction=b-a
    length=direction.length
    if length<1.e-9:return False
    return tree.ray_cast(a,direction.normalized(),length)[0] is not None
dg=bpy.context.evaluated_depsgraph_get()
data=coat.evaluated_get(dg).data
kind=data.attributes.get('curve_type')
report={'sha256':hashlib.sha256(master.read_bytes()).hexdigest(),'per_pose':int(len(ids)),'free_spans':3,'poses':{},'sample':'Intervals between the four free controls. Excludes the follicle span. Straight chords, no radius. Evaluated surfaces.'}
if kind:
 attr=np.empty(len(data.curves),np.int32)
 kind.data.foreach_get('value',attr)
 report['types']=np.unique(attr[ids]).tolist()
for name in poses:
 pose(name)
 pts=strands()[ids]
 dg=bpy.context.evaluated_depsgraph_get()
 meshes={nm:BVHTree.FromObject(bpy.data.objects[nm],dg) for nm in ['Feline skin','Nose leather','Nostril 1','Nostril -1','Philtrum and lip corners']}
 hits={k:[] for k in meshes}
 for cid,line in zip(ids,pts):
    line=[Vector(v) for v in line[1:]]
    for j in range(3):
        for k,tree in meshes.items():
            if hit(tree,line[j],line[j+1]):hits[k].append([int(cid),j+1])
 report['poses'][name]=hits
 print(name,{k:len(v) for k,v in hits.items()},flush=True)
set_pose({});lids(initial_lids)
assert np.max(np.linalg.norm(strands()-neutral,axis=2))<1.e-6
(here/'through.json').write_text(json.dumps(report,indent=2)+'\n')
