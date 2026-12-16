"""Attachment and clearance sample along the full length of the eight pose tests. No edits saved."""
import bpy, runpy, json
from pathlib import Path
here=Path(__file__).resolve().parent
exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0])
a=(here/'arc23.py').read_text()
exec(a[a.index('keys=skin.data.shape_keys.key_blocks'):a.index('def smooth_points():')])
set_pose({});sub.show_viewport=True
ob=bpy.data.objects['Combed undercoat and guard hairs']
def strands():
    bpy.context.view_layer.update()
    data=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    p=np.empty((len(data.points),3),np.float32)
    data.attributes['position'].data.foreach_get('vector',p.ravel())
    return p.reshape(-1,5,3)
base=strands()
x,y,z=base[:,0].T*1000.
ix=np.flatnonzero((abs(x)>10)&(y<-70)&(y>-206)&(z>154))
import os,hashlib
part=int(os.environ['PART'])
master=Path(bpy.data.filepath)
cases=[('neutral',0,[0.]*7)]
for name,values in targets.items():
    cases+=[(name,j,controls(values,j/10)) for j in range(1,11)]
pop=np.arange(len(ix))
assert len(ix)==87035
face=np.union1d(np.load(here/'changes.npy'),np.setdiff1d(np.load(here/'temples.npy'),ix))
assert not np.intersect1d(ix,face).size
both=np.r_[ix,face]
records=[]
for path,i,value in cases[part::4]:
    pose(list(value))
    ids=both
    pts=strands()[ids]
    assert np.isfinite(pts).all()
    dep=bpy.context.evaluated_depsgraph_get()
    tree=BVHTree.FromObject(skin,dep)
    def distance(v):
        a=Vector(v)
        pt,n,_,dist=tree.find_nearest(a)
        return (a-pt).dot(n)
    free=np.empty((len(pts),7,3),dtype=np.float32)
    free[:,::2]=pts[:,1:]
    free[:,1::2]=.5*(pts[:,1:-1]+pts[:,2:])
    dist=np.array([distance(v) for v in free.reshape(-1,3)]).reshape(-1,7)*1000
    bad=dist.min(1)<0
    records.append(dict(path=path,step=i,count=len(ids),neck=len(ix),face=len(face),neck_min_mm=float(dist[:len(ix)].min()),face_min_mm=float(dist[len(ix):].min()),min_mm=float(dist.min()),below=int(bad.sum()),below_tenth=int((dist.min(1)<-.1).sum()),indices=ids[bad].tolist(),params=value))
    print(path,i,len(ids),round(dist.min(),3),int(bad.sum()),flush=True)
    (here/f'final-{part}.json').write_text(json.dumps(records,indent=2)+'\n')
pose([0.]*7)
diff=np.linalg.norm(strands()-base,axis=2)
print("NEUTRAL peak, neck peak, root peak in mm",float(diff.max()*1000),float(diff[ix].max()*1000),float(diff[:,0].max()*1000),flush=True)
print("Worst rest coordinate",base[np.unravel_index(diff.argmax(),diff.shape)[0],0],"number above 1 micron",np.sum(diff>1e-6),flush=True)
assert np.max(diff)<1e-6
print('PASS rest',part,hashlib.sha256(master.read_bytes()).hexdigest(),flush=True)
