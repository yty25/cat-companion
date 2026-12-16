"""Read-only mesh collision check on the already-skinned Willow 24 master."""
import bpy,hashlib,json,numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
master=Path(bpy.data.filepath).resolve()
assert master.name=='companion-willow24.blend'
file_sha=hashlib.sha256(master.read_bytes()).hexdigest()
bpy.context.scene.cycles.device='CPU'
prior_report=json.loads((here/'legacy-integrated.json').read_text())
assert prior_report['sha256']==file_sha
records=prior_report['poses']
assert len(records)==len({r['name'] for r in records})==28
source=(here/'check_deformation.py').read_text().split('def hair_roots():')[0]
exec(source.replace('for o in objects:', 'for o in [skin]:'))
rest=points(skin)
length=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1)
assert np.isfinite(rest).all() and np.all(length>0.)
rows=[]
for rec in records:
    file=rec['name'].split('-')[0]
    yaw,tilt,T,B,E,F=rec['angles']
    for k,val in [('Relax.R',.43),('Relax.L',.975)]:skin.data.shape_keys.key_blocks[k].value=val
    skin['GazeX'],skin['GazeZ']=(-.65,.00) if file=='lean4' else (-.91,-.22)
    skin['Daylight']=-.03;skin['Convergence']=.14;skin.update_tag()
    sub.show_viewport=False
    set_pose({'Neck':((B,0.,1.),T),'Ear.R':((.4,1.,.17),E),'Ear.L':((-.54,1.,-.02),F)})
    pb=rig.pose.bones['Head']
    Q=pb.bone.matrix_local.to_quaternion()
    pb.rotation_quaternion=(Q.inverted() @ Quaternion((0,0,1),math.radians(yaw)) @ Quaternion((1,0,0),math.radians(tilt)) @ Q)
    bpy.context.view_layer.update()
    P=points(skin)
    bad=intersections(P,faces)
    sub.show_viewport=True;bpy.context.view_layer.update()
    ev=skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    smooth=points(skin)
    assert len(smooth)>len(P) and np.isfinite(smooth).all() and np.isfinite(P).all()
    sbad=intersections(smooth,[tuple(f.vertices) for f in ev.polygons])
    stretch=np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1)/length
    assert not bad and not sbad,rec['name']
    for measure,value in [('max_ratio',stretch.max()),('min_ratio',stretch.min()),('p99',np.quantile(stretch,.99)),('p01',np.quantile(stretch,.01))]:
        assert abs(rec[measure]-value)<.0001,(rec['name'],measure,rec[measure],value)
    rows.append(rec['name'])
assert len(rows)==28
assert hashlib.sha256(master.read_bytes()).hexdigest()==file_sha
print('REPLAY PASSED',len(rows),'poses, rest mesh and subdivided skin, matching edge ratios.')
