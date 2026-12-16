"""Inspect the full range of opposed eyelid positions on a re-opened file. Does not save the scene."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
master=Path(bpy.data.filepath)
skin=bpy.data.objects['Feline skin'];coat=bpy.data.objects['Combed undercoat and guard hairs']
helpers=(here/'verify_angles.py').read_text()
exec(helpers[helpers.index('def strands():'):helpers.index('# Parameters')])
exec(helpers[helpers.index("scope={"):helpers.index("neutral = strands()")])
keys=skin.data.shape_keys.key_blocks
prior=[keys['Relax.'+s].value for s in 'LR']
ids_file=here/'brows.npy'
ix=np.load(ids_file) if ids_file.exists() else np.asarray(json.loads((here.parent/'window40'/'fringe.json').read_text()),dtype=int)
def set_state(values):
    for side,x in zip('LR',values):keys['Relax.'+side].value=x
    bpy.context.view_layer.update()
    for s,x in zip('LR',values):
        m=bpy.data.objects['Tear meniscus.'+s].data.shape_keys
        assert all(d.driver.is_valid for d in m.animation_data.drivers)
        assert abs(np.diff([0,.42,.71,.87,1.])@[k.value for k in list(m.key_blocks)[1:]]-x)<.0001
def inspect():
    p=strands()
    tree=BVHTree.FromObject(skin,bpy.context.evaluated_depsgraph_get())
    def gap(q):
        a=Vector(q);b,n,_,dist=tree.find_nearest(a)
        return (a-b).dot(n)
    pts=p[ix];free=np.empty((len(pts),7,3),'f')
    free[:,::2]=pts[:,1:];free[:,1::2]=.5*(pts[:,1:-1]+pts[:,2:])
    d=np.array([gap(v) for v in free.reshape(-1,3)]).reshape(-1,7)*1000
    result=crossings()
    contacts=sorted({i for group in result.values() for i,j in group['contacts']})
    sections=scope['measure']()
    return dict(below=ix[d.min(1)<0].tolist(),min_mm=float(d.min()),contact_ids=contacts,missed=int(np.count_nonzero(sections)),max_gap_mm=float(np.max(abs(sections))))
out=[]
states=[prior]
if not any(o.type=='ARMATURE' for o in skin.modifiers):
    states.extend((x,.85-x) for x in np.linspace(-.15,1.,47))
try:
    for values in states:
        set_state(values);record=inspect()
        out.append(dict(**record,lids=list(values)))
        if record['below'] or record['contact_ids'] or record['missed']:print('FOUND',out[-1],flush=True)
finally:set_state(prior)
(here/(master.stem+'-lid-check.json')).write_text(json.dumps(dict(sha256=hashlib.sha256(master.read_bytes()).hexdigest(),tests=out),indent=2)+'\n')
print('Sampled',len(out),'positions')
