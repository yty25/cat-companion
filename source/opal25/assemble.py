"""Rebuild from the neutral Willow 24 file. Leave the source unchanged."""
from pathlib import Path
import bpy, numpy as np, runpy, hashlib, json
d=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).name=='companion-willow24.blend'
coat=bpy.data.objects['Combed undercoat and guard hairs'].data
def attr(k,n,field='vector'):
    items=coat.attributes[k].data
    x=np.empty((len(items),n),'f')
    items.foreach_get(field,x.ravel())
    return x
def pts():return attr('position',3).reshape(-1,5,3)
def skin():
    h=hashlib.sha256()
    for o in bpy.data.collections['Feline'].objects:
        if o.type=='MESH':
            for v in o.data.vertices:
                h.update(np.asarray(v.co,dtype='f').tobytes())
                h.update(np.asarray([(a.group,a.weight) for a in v.groups],dtype='f').tobytes())
    return h.hexdigest()
roots=pts();fixed=skin()
uv=attr('surface_uv_coordinate',2)
tint=attr('root_tint',4,'color')
for name in ('opal','light25','ruff25'):
    runpy.run_path(str(d/(name+'.py')))
    if name=='light25':mid=pts()
p=pts()
assert np.array_equal(roots[:,0],p[:,0]) and np.array_equal(uv,attr('surface_uv_coordinate',2))
assert skin()==fixed
a=np.any(roots!=mid,axis=(1,2));b=np.any(p!=mid,axis=(1,2))
assert not np.any(a&b)
u=np.diff(p,axis=1)
assert np.all(np.sum(u[:,:-1]*u[:,1:],axis=2)>0)
report={'fixed_roots_uv':len(p),'facial_combing':int(a.sum()),'chest_combing':int(b.sum()),'pigment':int(np.any(tint!=attr('root_tint',4,'color'),axis=1).sum()),'mesh_positions_weights_unchanged':True,'raw_direction_reversals':0}
print(report,flush=True)
(d/'fibres.json').write_text(json.dumps(report,indent=2)+'\n')
s=bpy.context.scene;s.name='Companion | Opal 25'
s.render.filepath='//opal-portrait.png';s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-opal25.blend'),compress=True)
