"""Run on a neutral or posed .blend with ./run.sh -P tear_check.py.
Only the two Relax values change temporarily. No mesh, camera or rig edits.
Outputs <project>-tear.json beside this script. Coordinates are world mm.
"""
from pathlib import Path
import hashlib
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
SRC = Path(bpy.data.filepath)
assert bpy.app.background and SRC.is_file()
O = bpy.data.objects
skin = O['Feline skin']
keys = [skin.data.shape_keys.key_blocks['Relax.'+s] for s in 'LR']
start = tuple(k.value for k in keys)
digest = hashlib.sha256(SRC.read_bytes()).hexdigest()


def world(ob):
    xyz = np.empty((len(ob.data.vertices), 3), np.float32)
    ob.data.vertices.foreach_get('co', xyz.ravel())
    m = np.array(ob.matrix_world)
    return (np.einsum('ij,kj->ik',xyz,m[:3,:3]) + m[:3,3])*1000.


def tree(ob):
    # Distances below assume metres with no object scale.
    m = ob.matrix_world.copy()
    assert np.allclose(np.array(m.to_3x3()).T @ np.array(m.to_3x3()), np.eye(3), atol=1e-6)
    return BVHTree.FromObject(ob.original, bpy.context.evaluated_depsgraph_get()), m.inverted()


def contact(target, rings):
    bvh, inv = target
    m = np.array(inv)
    local = np.einsum('ijl,kl->ijk',rings,m[:3,:3]) * .001 + m[:3,3]
    gaps = []
    for ring in local:
        vectors = [Vector(p) for p in ring]
        closest = None
        # Edges of the rendered cross-section can touch between vertices.
        for a,b in zip(vectors, vectors[1:]+vectors[:1]):
            e = b-a
            if e.length and bvh.ray_cast(a,e.normalized(),e.length)[0] is not None:
                closest = 0.
                break
        if closest is None:
            # Identify the side of the surface. On the closed skin, a tube
            # entirely under the lid must not be mislabelled a floating tube.
            def sample_at(v):
                q,n,_,d=bvh.find_nearest(v)
                return d * (1000. if (v-q).dot(n)>=0 else -1000.)
            closest=min((sample_at(a.lerp(b,f/16.)) for a,b in
                         zip(vectors,vectors[1:]+vectors[:1]) for f in range(16)),key=abs)
        gaps.append(closest)
    return np.array(gaps)

def measure():
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    face=tree(skin.evaluated_get(dg))
    obs={}
    for side in 'LR':
        tear=O['Tear meniscus.'+side].evaluated_get(dg)
        cornea=O['Corneal film.'+side].evaluated_get(dg)
        assert len(tear.data.vertices)==1250, 'Expected rings of ten vertices on the tear tube.'
        # Fail explicitly on a changed vertex ordering or a missing ring edge.
        edges={tuple(sorted(e.vertices)) for e in tear.data.edges}
        assert all(tuple(sorted((i,i-i%10+(i+1)%10))) in edges for i in range(1250))
        pts=world(tear).reshape(125,10,3)
        obs[side] = np.column_stack((contact(face,pts),contact(tree(cornea),pts)))
    return np.stack([obs[s] for s in 'LR'])


def set_values(values):
    for k,x in zip(keys,values):
        k.value=x
    bpy.context.view_layer.update()
    assert np.allclose(values, [k.value for k in keys], atol=1e-6)


def sample():
    states={'saved':start, 'neutral':(0.,0.)}
    for i in (0,1):
        lo, hi=keys[i].slider_min,keys[i].slider_max
        for j,x in zip(('min','25','50','75','max'),(lo,.25,.5,.75,hi)):
            states['LR'[i]+'_'+j] = (0.,x) if i else (x,0.)
            if i==0:
                states['both_'+j] = (x,x)
    states['opposed_L']=(keys[0].slider_max,keys[1].slider_min)
    states['opposed_R']=(keys[0].slider_min,keys[1].slider_max)
    result={}
    try:
        for name,values in states.items():
            if name!='saved':
                set_values(values)
            a=measure()
            assert np.isfinite(a).all()
            result[name]=(values,a)
    finally:
        set_values(start)
    restored=measure()
    assert np.max(abs(restored-result['saved'][1]))<.0002
    assert tuple(k.value for k in keys)==start
    assert hashlib.sha256(SRC.read_bytes()).hexdigest()==digest
    return result

states=sample()

def mm(x):
    return round(float(x),5) or 0.0


def runs(a):
    indices=np.flatnonzero(a)
    if not len(indices):
        return []
    groups=np.split(indices,np.flatnonzero(np.diff(indices)>1)+1)
    return [[int(g[0]),int(g[-1])] for g in groups]


def eye(values):
    lid,film=values.T
    return [int((lid==0.).sum()), int((film==0.).sum()),
            mm(lid.max(initial=0)), mm(-lid.min(initial=0)),
            mm(np.abs(film).max()), runs(lid>0), runs(lid<0), runs(film!=0)]


def peak(data):
    i,j=np.unravel_index(data.argmax(),data.shape)
    if data[i,j]<=0:
        return None
    return dict(mm=mm(data[i,j]),case=list(states)[i],ring=int(j))


a=np.stack([item[1] for item in states.values()])
summary={}
for i,s in enumerate('LR'):
    lid,film=a[:,i,:,0],a[:,i,:,1]
    summary[s]=dict(max_outside_skin=peak(lid),max_under_skin=peak(-lid),
                    max_cornea_miss=peak(abs(film)))

max_gap=mm(a[:,:,:,0].max(initial=0))
max_hidden=mm(-a[:,:,:,0].min(initial=0))
film_misses=int(np.count_nonzero(a[:,:,:,1]))
conclusion=(f"{len(states)} 组测量中，角膜未相交的截面累计 {film_misses} 个。"
            f"泪线截面距眼睑表面的最大外离为 {max_gap:.5f} 毫米，"
            f"整圈埋入眼睑时的最大间距为 {max_hidden:.5f} 毫米。")
report=dict(source=SRC.name,sha256=digest,blender=bpy.app.version_string,
            states=len(states),rings_per_eye=125,conclusion=conclusion,
            restored=True,source_unchanged=True,
            method="Evaluated mesh. 10 perimeter edges per ring. A ray crossing counts as contact. Otherwise use nearest of 160 perimeter samples and target normal. Index ranges inclusive, 0 medial, 124 lateral. Discrete positions only. No tolerance imposed.",
            summary=summary,columns=['lid_contacts','cornea_contacts','outside_skin_mm',
                                    'under_skin_mm','cornea_miss_mm','outside_skin_ranges',
                                    'under_skin_ranges','missed_cornea_ranges'])
rows={name:dict(relax_LR=[mm(q) for q in pair],L=eye(x[0]),R=eye(x[1]))
      for name,(pair,x) in states.items()}
# Keep the repeated rows short while making the summary easy to read.
prefix=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False).rstrip()[:-1].rstrip()
lines=[f'    "{name}": '+json.dumps(row,allow_nan=False) for name,row in rows.items()]
text=prefix+',\n  "cases": {\n'+',\n'.join(lines)+'\n  }\n}\n'
assert len(json.loads(text)['cases'])==len(states)
out=HERE/(SRC.stem+'-tear.json')
out.write_text(text,encoding='utf8')
print(out.name,conclusion,flush=True)
