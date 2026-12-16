"""Recomb the contact mask in the tangent plane local to each individual follicle."""
from pathlib import Path
import bpy,runpy,json,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
here=Path(__file__).resolve().parent
get=runpy.run_path(str(here/'furdata.py'))['get']
O=bpy.data.objects;ob=O['Combed undercoat and guard hairs']
P,_=get(ob.data)
dep=bpy.context.evaluated_depsgraph_get()
def tree(name):
    o=O[name].evaluated_get(dep)
    return BVHTree.FromPolygons([o.matrix_world@v.co*1000. for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def near(t,q):
    a,n,_,dist=t.find_nearest(Vector(q))
    return np.array(n),np.dot(q-np.array(a),n)
ids=np.array(json.loads((here/'fringe.json').read_text()),int)
def points():return get(ob.evaluated_get(dep).data)[0][ids].astype(float)*1000.
p=points();old=P[ids].astype(float)*1000.
root=p[:,0];x,y,z=root.T
face=tree('Feline skin')
sides={s:[tree(part+'.'+s) for part in ['Corneal film','Eye','Tear meniscus']] for s in 'LR'}
# Sweep upward along the bridge, down and out toward the lower lid.
n=np.array([near(face,q)[0] for q in root])
rng=np.random.default_rng(37137)
perturb=rng.normal(0,.195,(len(P),3))[ids]
f=np.tanh((z-271)*.59)
ori=np.c_[np.sign(x)*(.12-.79*f),-.49*np.ones(len(p)),f]+perturb
tangent=unit(ori-np.sum(ori*n,1)[:,None]*n)
perp=np.cross(n,tangent)
L=np.linalg.norm(np.diff(p,axis=1),axis=2)
length=L.sum(1).clip(1.35,4.12)
seed=rng.uniform(.81,1.,len(P))[ids]
out=p.copy();rounds=[];samples=np.linspace(0,1,4)
def safe(path,trees):
    free=np.zeros((7,3));free[::2]=path[1:];free[1::2]=(path[1:4]+path[2:])*.5
    for q in free:
        if near(face,q)[1]<.067:return False
        for t in trees:
            if near(t,q)[1]<.114:return False
    return True
crease=set(json.loads((here/'difficult.json').read_text()))
def in_crease(i,ts):
    for a in [.19,.084,0.,.29,.38,-.12,.5]:
        for b in [.19,-.13,.0,.36,-.44,.52]:
            for distance in [.79,1.21,1.87,2.6]:
                v=np.array([np.sign(x[i])*a,-1.,b])
                sweep=unit(v+samples[:,None]*np.array([-.082*np.sign(x[i]),0.,.15]))
                steps=np.array([distance,.203,.198,.184])
                path=p[i,0]+np.vstack([np.zeros(3),np.cumsum(sweep*steps[:,None],axis=0)])
                if safe(path,ts):return path
    return None
for i,row in enumerate(p):
    ts=sides['L' if x[i]>0 else 'R']
    if ids[i] in crease:
        special=in_crease(i,ts)
        if special is not None:
            rounds.append(90);out[i]=special;continue
    for index,(angle,gain,scale) in enumerate([(0.,.0,1.),(-.55,.06,.937),(.55,.12,.937),(0.,.36,.9),(-1.,.3,.74),(1.,.3,.79),(0.,.64,.69),(1.9,.28,.79),(-1.9,.35,.78),(2.9,.43,.73),(0.,.89,.77)]+[(a,g,.73) for a in np.arange(-3,3,.29) for g in [.38,.79,1.07]]):
        along=np.cos(angle)*tangent[i]+np.sin(angle)*perp[i]
        elev=.85+gain-.81*samples**.64
        dirs=unit(np.cos(elev[:,None])*along+np.sin(elev[:,None])*n[i]+(.05*np.sin(samples*3.4+i))[:,None]*perp[i])
        steps=np.array([.29,.252,.238,.22])*seed[i]*length[i]*scale
        steps[0]=max(.407 if index<11 else .745,steps[0])
        path=np.vstack([row[0],row[0]+np.cumsum(dirs*steps[:,None],axis=0)])
        if safe(path,ts):break
    else:
        path=in_crease(i,ts)
        assert path is not None,ids[i]
        index=91
    rounds.append(index)
    out[i]=path
# The geometry node deformation uses a separate rest frame at each follicle.
A=p-root[:,None,:];B=old-old[:,:1]
U,_,V=np.linalg.svd(A.transpose(0,2,1)@B)
U[np.linalg.det(U@V)<0,:,-1]*=-1
change=(out-p)@(U@V)
P[ids,1:]=(old[:,1:]+change[:,1:])*.001
ob.data.attributes['position'].data.foreach_set('vector',P.ravel())
ob.data.update_tag();ob.update_tag();bpy.context.view_layer.update()
actual=points()
error=np.linalg.norm(actual-out,axis=2)
print('COMBED',len(ids),np.unique(rounds,return_counts=True),'MAX ERROR',error.max(),'mm',flush=True)
np.save(here/'brows.npy',ids)
