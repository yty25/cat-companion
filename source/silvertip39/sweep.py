"""Follow the free coat segments and the lower eyelids through sampled head and neck movement."""
from pathlib import Path
import os,hashlib,json
here=Path(__file__).resolve().parent
exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0])
a=(here/'arc23.py').read_text()
exec(a[a.index('keys=skin.data.shape_keys.key_blocks'):a.index('def smooth_points():')])
set_pose({});sub.show_viewport=True
coat=bpy.data.objects['Combed undercoat and guard hairs']
helpers=(here/'verify_angles.py').read_text()
exec(helpers[helpers.index('def strands():'):helpers.index('# Parameters')])
exec(helpers[helpers.index("scope={"):helpers.index("neutral = strands()")])
base=strands()
ix=np.union1d(np.load(here/'brows.npy'),np.load(here/'ruff.npy'))
part=int(os.environ['PART']);h=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
cases=[('neutral',0,[0.]*7)]
for name,values in targets.items():cases+=[(name,j,controls(values,j/10)) for j in range(1,11)]
records=[]
for path,i,value in cases[part::4]:
    pose(list(value))
    p=strands()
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
    eye_hits=crossings()
    sample=scope['measure']()
    issues=sorted({j for u in eye_hits.values() for j,k in u['contacts']})
    r=dict(path=path,step=i,min_mm=float(dist.min()),below=ix[bad].tolist(),skin_hits=skinhits,eye_hits=issues,missed_sections=int(np.count_nonzero(sample)),max_miss_mm=float(np.max(abs(sample))),params=value)
    print(path,i,r['min_mm'],r['below'][:10],len(skinhits),issues[:12],r['missed_sections'],flush=True)
    records.append(r)
    (here/f'final-{part}.json').write_text(json.dumps(dict(source=h,coat=len(base),ids=len(ix),rows=records),indent=2)+'\n')
pose([0.]*7)
assert np.max(np.linalg.norm(strands()-base,axis=2))<1e-6
print('PASS rest',part,h,flush=True)
