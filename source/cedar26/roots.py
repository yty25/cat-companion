"""Re-seat fibres with unchanged follicle UVs, preserving per-strand rest offsets."""
from pathlib import Path
import runpy,bpy,numpy as np,json
d=Path(__file__).resolve().parent
dep=bpy.context.evaluated_depsgraph_get()
get=runpy.run_path(str(d/'furdata.py'))['get']
coat=bpy.data.objects['Combed undercoat and guard hairs']
def evaluated():return get(coat.evaluated_get(dep).data)[0][:,0].astype(float)*1000.
def write(p):
    coat.data.attributes['position'].data.foreach_set('vector',p.ravel())
    coat.data.update_tag();coat.update_tag();bpy.context.view_layer.update()
old=evaluated()
sc=runpy.run_path(str(d/'contour.py'),init_globals={'SCALE':globals().get('SCALE',1.)})
base=evaluated()
p,_=get(coat.data)
x,y,z=old.T
ix=np.flatnonzero(((abs(x)<51)&(y<-209)&(z<286)&(z>203))|(np.linalg.norm(base-old,axis=1)>.0005))
wanted=old[ix]+sc['project'](old[ix])
# The GN follow-surface transform rotates a raw point about the attachment.
# Recover the actual per-follicle transform using three finite differences.
jac=[]
for unit in np.eye(3):
    tmp=p.copy();tmp[ix,0]+=(.002*unit)
    write(tmp)
    jac.append((evaluated()[ix]-base[ix])*.5)
jac=np.stack(jac,axis=-1)
assert np.linalg.det(jac).min()>.98
delta=np.linalg.solve(jac,(wanted-base[ix])[...,None])[...,0]
delta[np.linalg.norm(delta,axis=1)<.0001]=0.
p[ix]+=.001*delta[:,None,:]
write(p)
err=np.linalg.norm(evaluated()[ix]-wanted,axis=1)
print('FOLLICLES',len(ix),'max residual mm',err.max(),flush=True)
assert err.max()<.001
report=dict(vertices_changed=int((np.linalg.norm(sc['d'],axis=1)>0).sum()),max_cage_move_mm=float(np.linalg.norm(sc['d'],axis=1).max()),total_fibres=len(p),sampled=len(ix),transported=int(np.count_nonzero(np.any(delta!=0.,axis=1))),max_root_residual_mm=float(err.max()),max_root_shift_mm=float(np.linalg.norm(wanted-old[ix],axis=1).max()))
(d/'transport.json').write_text(json.dumps(report,indent=2)+'\n')
