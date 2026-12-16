"""Provide freedom over the inner lid at rest and at the maximum supported Relax setting."""
from pathlib import Path
import bpy,runpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
here=Path(__file__).resolve().parent
coat=bpy.data.objects['Combed undercoat and guard hairs'];skin=bpy.data.objects['Feline skin']
get=runpy.run_path(str(here/'furdata.py'))['get']
raw,_=get(coat.data)
x,y,z=raw[:,0].T*1000
zone=np.flatnonzero((y<-231)&(np.abs(x)<14.)&(z>280.)&(z<305.5))
helpers=(here/'verify_angles.py').read_text()
exec(helpers[helpers.index('def strands():'):helpers.index('# Membership')])
exec(helpers[helpers.index('def distances(points):'):helpers.index('    return d\n',helpers.index('def distances(points):'))+13])
keys=skin.data.shape_keys.key_blocks
assert not keys['Relax.L'].value and not keys['Relax.R'].value
moving=set()
checks=[]
for v in (1.,.68,.28,0.,1.,0.):
    for side in 'LR':keys['Relax.'+side].value=v
    for j in range(5):
        a=strands()[zone].astype(float)
        gaps=distances(a)
        worst=gaps.min(1)
        target=.080 if v==1.0 else .064
        selected=worst<target
        checks.append([v,int(selected.sum()),float(worst.min())])
        print('LID',checks[-1],flush=True)
        if not selected.any():break
        ids=zone[selected]
        moving.update(ids.tolist())
        A=a[selected];R=raw[ids].astype(float)
        U,_,V=np.linalg.svd((A-A[:,:1]).transpose(0,2,1)@(R-R[:,:1]))
        U[np.linalg.det(U@V)<0,:,-1]*=-1
        first=gaps[selected,0]
        lift=np.maximum(.0,.10-first)
        draw=np.maximum(.0,.124-worst[selected])
        t=np.linspace(.25,1.,4)[None,:]
        offset=(lift[:,None]+draw[:,None]*t**1.4)
        vec=np.column_stack((.12*np.sign(A[:,0,0]),-1.19*np.ones(len(ids)),.23*np.ones(len(ids))))
        raw[ids,1:]+=(offset[:,:,None]*vec[:,None]@(U@V)*.001).astype('f')
        coat.data.attributes['position'].data.foreach_set('vector',raw.ravel())
        coat.data.update_tag();coat.update_tag()
    assert worst.min()>.04
report=dict(count=len(moving),checks=checks)
# One inner-corner guard reaches the corneal film at low Relax values.
# Brush its last three controls away from the corneal surface.
key=172150
a=strands()[key].astype(float)
r=raw[key].astype(float)
U,_,V=np.linalg.svd((a-a[0]).T@(r-r[0]))
if np.linalg.det(U@V)<0:U[:,-1]*=-1
assert np.linalg.norm(a[4]*1000.-(14.2252,-244.3855,278.0396))<.015
delta=np.array([[-.039,-.048,.031],[-.106,-.148,.081],[-.204,-.288,.136]])
raw[key,2:]+=(delta@(U@V)*.001).astype('f')
coat.data.attributes['position'].data.foreach_set('vector',raw.ravel())
coat.data.update_tag();coat.update_tag()
final=strands()[key]
assert np.max(np.abs((final[2:]-a[2:])*1000.-delta))<.002
report['corneal_guard']=key
