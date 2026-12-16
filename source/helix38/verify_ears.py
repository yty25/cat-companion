"""From a neutral Glint 37 master, test the tip pass in memory without saving."""
from pathlib import Path
import runpy
import bpy,numpy as np
bpy.context.scene.cycles.device='CPU'
dep=bpy.context.evaluated_depsgraph_get()
def scan(data,key,n):
    a=np.empty((len(data),n),'f');data.foreach_get(key,a.ravel())
    return a
def points(data):return scan(data.vertices,'co',3)*1000.
def hairs(data):return scan(data.attributes['position'].data,'vector',3).reshape(-1,5,3)*1000.
def info(o):
    return o.evaluated_get(dep).data
def ear(side):return bpy.data.objects['Pinna.'+side],bpy.data.objects['Ear velvet.'+side]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def uv_sample(d,u):
    col=d.uv_layers['Follicle attachment']
    a=scan(col.data,'uv',2)
    d.calc_loop_triangles()
    tris=np.array([list(t.loops) for t in d.loop_triangles])
    vids=np.array([list(t.vertices) for t in d.loop_triangles])
    uv3=np.column_stack([a,np.zeros(len(a))])
    surf=BVHTree.FromPolygons(uv3.tolist(),tris.tolist(),all_triangles=True)
    sel=np.array([surf.find_nearest(Vector([c[0],c[1],0]))[2] for c in u])
    tri=a[tris[sel]].astype(float)
    q=np.linalg.solve((tri[:,1:]-tri[:,:1]).transpose(0,2,1),(u-tri[:,0])[:,:,None]).reshape(-1,2)
    bary=np.column_stack([1.-q.sum(1),q])
    start=(points(d)[vids[sel]]*bary[:,:,None]).sum(1)
    return start,bary

def loops(mesh):
    return np.array([tuple(f.vertices) for f in mesh.polygons],dtype=object)
def intersection_count(mesh):
    faces=[tuple(f.vertices) for f in mesh.polygons]
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],faces)
    return sum(a<b and set(faces[a]).isdisjoint(faces[b]) for a,b in tree.overlap(tree))
def checkpoint(side,label):
    mesh,groom=ear(side)
    v=mesh.data
    data=groom.data
    m=info(mesh)
    p=hairs(info(groom))
    attrs=data.attributes
    u=scan(attrs['surface_uv_coordinate'].data,'vector',2)
    dye=scan(attrs['root_tint'].data,'color',4)
    thickness=scan(attrs['radius'].data,'value',1)
    frame=points(m)
    root=p[:,0]
    gap=np.linalg.norm(root-uv_sample(m,u)[0],axis=1)
    rawgap=np.linalg.norm(hairs(data)[:,0]-uv_sample(v,u)[0],axis=1)
    assert np.max(abs(gap-.058))<.0006 and np.max(abs(rawgap-.058))<.0006
    edges=np.array([list(e.vertices) for e in m.edges])
    lengths=np.linalg.norm(frame[edges[:,0]]-frame[edges[:,1]],axis=1)
    seg=np.diff(p,axis=1)
    reg=np.sum(seg[:,:-1]*seg[:,1:],axis=2)
    assert np.isfinite(p).all() and np.isfinite(frame).all() and reg.min()>0
    inter=[intersection_count(d) for d in [v,m]]
    print('EAR',side,label,'self-intersections cage / subD',inter,'uv-correct roots mm',np.round([gap.min(),gap.max()],6),'surface tip',np.round(frame[frame[:,2].argmax()],3),'reversals',int((reg<0).sum()),flush=True)
    topo=[list(f.vertices) for f in v.polygons]
    uv0=[scan(a.data,'uv',2).tobytes() for a in v.uv_layers]
    weights=[[(g.group,g.weight) for g in vv.groups] for vv in v.vertices]
    return dict(p=points(v),root=root,raw=hairs(data),inter=inter,lengths=lengths,check=(topo,weights,uv0,u.tobytes(),dye.tobytes(),thickness.tobytes()))
before={s:checkpoint(s,'base') for s in 'LR'}
runpy.run_path(str(Path(__file__).resolve().with_name('helix38.py')))
after={s:checkpoint(s,'rest') for s in 'LR'}
for s in 'LR':
    a,b=before[s],after[s]
    assert a['check']==b['check']
    assert a['inter']==b['inter']
    assert np.array_equal(a['p'][a['p'][:,2]<305.995],b['p'][a['p'][:,2]<305.995])
    ratio=b['lengths']/a['lengths']
    shift=np.linalg.norm(a['root']-b['root'],axis=1)
    print('VALIDATED',s,'edge ratio',np.round(np.percentile(ratio,[0,50,100]),4),'attached root drift mm',np.round(np.percentile(shift,[0,50,99,100]),5),'moved curves',np.any(a['raw']!=b['raw'],axis=(1,2)).sum())
# Same local ear rotations as the comparison with image 04.
T={}
exec((Path(__file__).resolve().parent/'check_deformation.py').read_text().split('def hair_roots():')[0],T)
T['sub'].show_viewport=True
T['set_pose']({'Ear.R':((.58,1,.07),13.5),'Ear.L':((-.49,1,-.025),-7.6),'Head':((1,0,0),-31)})
for s in 'LR':
    state=checkpoint(s,'posed')
    assert state['check']==after[s]['check']
    assert state['inter']==after[s]['inter']
