"""Measure the visible corneal opening, strand motion and mesh integrity."""
import bpy, os, json
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
skin=bpy.data.objects['Feline skin']
keys=skin.data.shape_keys.key_blocks
dg=bpy.context.evaluated_depsgraph_get()
def points(a,property='co'):
    p=np.empty((len(a),3),np.float32)
    a.foreach_get(property,p.ravel())
    return p
def look(name):
    obj=bpy.data.objects[name].evaluated_get(dg)
    return BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],[tuple(p.vertices) for p in obj.data.polygons])
def depth(tree,x,z):
    d=tree.ray_cast((x,-.36,z),(0,1,0))[3]
    return 1. if d is None else d
def tree(mesh,coords):
    faces=[tuple(p.vertices) for p in mesh.polygons]
    t=BVHTree.FromPolygons(coords,faces)
    pairs=[(a,b) for a,b in t.overlap(t) if a<b and not set(faces[a]).intersection(faces[b])]
    return t,pairs
def groom():
    m=bpy.data.objects['Combed undercoat and guard hairs'].evaluated_get(dg).data
    return points(m.attributes['position'].data,'vector')[::5].copy()
tests={}
rest=groom()
angles=np.linspace(0.,2*np.pi,960,endpoint=False)[:,None]
radii=np.arange(0.,10.401,.05)
oculus={}
for s,side in [(1,'L'),(-1,'R')]:
    x=s*.0193+.001*radii*np.cos(angles)
    z=.2758+.001*radii*np.sin(angles)
    xy=list(zip(x.ravel(),z.ravel()))
    def sample(t,xy=xy):return np.array([depth(t,a,b) for a,b in xy]).reshape(x.shape)
    oculus[side]=(xy,sample(look('Corneal film.'+side)),sample(look('Eye.'+side)))
for L,R in [(1.,1.),(.95,.95),(.85,.85)]:
    keys['Relax.L'].value=L;keys['Relax.R'].value=R
    bpy.context.view_layer.update()
    m=skin.evaluated_get(dg).data
    t,pairs=tree(m,points(m.vertices))
    cage=points(keys[0].data)
    for side,a in [('L',L),('R',R)]:
        cage+=(points(keys['Relax.'+side].data)-points(keys[0].data))*a
    t0,p0=tree(skin.data,cage)
    print('pose',L,R,'self intersections',p0[:5],pairs[:5],flush=True)
    test={'cage_intersections':len(p0),'smooth_intersections':len(pairs)}
    delta=np.linalg.norm(groom()-rest,axis=1)*1000
    for s,side,a in [(1,'L',L),(-1,'R',R)]:
        xy,dome,iris=oculus[side]
        src=sample(t,xy)
        region=(s*rest[:,0]>.008)&(s*rest[:,0]<.032)&(rest[:,1]<-.216)&(rest[:,2]>.277)&(rest[:,2]<.295)
        motion=float(delta[region].max())
        vals={'max_hair_motion_mm':round(motion,4)}
        for label,dist in [('dome',dome),('iris',iris)]:
            vis=(dist<src).astype(int)
            changed=np.diff(vis,axis=1)
            gaps=np.count_nonzero(changed==1)
            print('GAP',side,label,np.round(np.rad2deg(angles[np.nonzero(changed==1)[0]]).ravel(),2),flush=True) if gaps else None
            opening=(vis.sum(axis=1)-1)*.05
            vals[label]={'gaps':int(gaps),'min_mm':round(float(opening.min()),2),'upper_centre_mm':round(float(opening[240]),2),'lower_centre_mm':round(float(opening[720]),2)}
            print(side,label,vals[label], 'hair',motion,flush=True)
        test[side]=vals
    tests[f'L{L:.2f}_R{R:.2f}']=test
(D/'dense.json').write_text(json.dumps(tests,indent=2))
for key,test in tests.items():
    assert test['smooth_intersections']==test['cage_intersections']==0,key
    for side in 'LR':
        pose=float(key.split(side)[1].split('_')[0])
        data=test[side]
        assert data['dome']['gaps']==data['iris']['gaps']==0,key
        assert min(data['dome']['min_mm'],data['iris']['min_mm'])>.7,key
        assert data['max_hair_motion_mm']>.1 if pose else data['max_hair_motion_mm']<.01,key
print('PASS')
