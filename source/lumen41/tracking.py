"""Inspect the reopened blend without any script or Python drivers in the saved scene."""
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
import bpy,numpy as np,math,json,hashlib,os
src=Path(bpy.data.filepath)
O=bpy.data.objects
t=O['Gaze Target'];a=O['Focus • head frame']
eyes=[O['Eye.'+side] for side in 'LR']
bases=[ob.location.copy() for ob in eyes]
centre=(bases[0]+bases[1])*.5
trees=[ob.data.materials[0].node_tree for ob in eyes]
skin=O['Feline skin']
rig=a.parent
assert t.type=='EMPTY' and t.parent is None and t.hide_render
if rig:
    assert len(rig.pose.bones)==30 and a.parent_bone=='Head'
    for eye in eyes:
        assert eye.modifiers[0].object==rig
        assert eye.vertex_groups[0].name=='Head'
        assert all(len(v.groups)==1 and v.groups[0].weight==1. and v.groups[0].group==0 for v in eye.data.vertices)
    pb=rig.pose.bones['Head']
    Q=pb.rotation_quaternion.copy()
    H=pb.bone.matrix_local
    assert t['Follow']==1
else:
    assert t['Follow']==0
def update():
    t.update_tag()
    bpy.context.view_layer.update()
def frame():
    if rig:return rig.matrix_world@pb.matrix@H.inverted()@rig.matrix_world.inverted()@Matrix.Translation(centre)
    return Matrix.Translation(centre)
def source(n,index):return n.inputs[index].links[0].from_node
for i,tr in enumerate(trees):
    n=tr.nodes
    mix=n['Focus • Manual to target']
    assert mix.type=='MIX_RGB' and not mix.use_clamp
    assert source(mix,1)==n['Look | UV range']
    assert source(n['Look | Sample'],1)==mix
    assert source(mix,0)==n['Focus • Follow']
    assert source(mix,2)==n['Focus • Negative limits']
    assert np.allclose(n['Focus • From '+('LR'[i])].inputs[1].default_value,bases[i]-centre)
    assert np.isclose(n['Focus • Project'].inputs['Scale'].default_value,.48)
    assert np.allclose(n['Focus • Positive limits'].inputs[1].default_value,(.08,.06,0.))
    assert np.allclose(n['Focus • Negative limits'].inputs[1].default_value,(-.08,-.06,0.))
    assert np.allclose([x.default_value for x in n['Focus • Front half space'].inputs[1:5]],[-.025,-.112,0,1])
    assert len(tr.animation_data.drivers)==9
    assert all(fc.driver.type=='AVERAGE' and fc.driver.is_valid for fc in tr.animation_data.drivers)
start=t.location.copy()
amount=t['Follow']
res=[]
def validate():
    update()
    B=frame()
    assert np.allclose(B,a.matrix_world,atol=1.e-6)
    q=B.inverted()@t.matrix_world.translation
    errors=[]
    dots=[]
    for tr,point in zip(trees,bases):
        n=tr.nodes
        actual=Vector([i.default_value for i in n['Focus • Head space'].inputs])
        errors.append((q-actual).length)
        assert abs(n['Focus • Follow'].inputs[1].default_value-t['Follow'])<1e-6
        diff=(actual-(point-centre)).normalized()
        dots.append([np.clip(.48*diff.x,-.08,.08),np.clip(.48*diff.z,-.06,.06)])
    assert max(errors)<2e-6 and np.isfinite(dots).all()
    if q.y<-.112:assert dots[0][0]<=dots[1][0]+1.e-6
    res.append([max(errors),dots])
    return dots
validate()
try:
    for dist in [.035,.11,.184,.39,.88,1.61]:
        for x,z,amt in [(0,0,1),(.11,.072,1),(-.12,.03,.5),(.042,-.061,.35),(.002,.003,0)]:
            t.location=frame()@Vector((x,-dist,z));t['Follow']=float(amt)
            dots=validate()
            if x==0:
                assert abs(dots[0][0]+dots[1][0])<1.e-6
                if dist==.184:near=dots[1][0]
                if dist==.88:far=dots[1][0]
    assert near>far>0
    t.location=frame()@Vector((0.,.3,.1))
    validate()
    t.location=start;t['Follow']=1.
    if rig:
        for i in [-8,-4,0,4,8]:
            for j in [-6,0,6]:
                pb.rotation_quaternion=Q@Quaternion((1,0,0),math.radians(i))@Quaternion((0,0,1),math.radians(j))
                rig.update_tag()
                validate()
                assert (t.matrix_world.translation-start).length<1e-6
finally:
    if rig:pb.rotation_quaternion=Q;rig.update_tag()
    t.location=start;t['Follow']=amount
    validate()
out=dict(frames=len(res),head_poses=15 if rig else 0,maximum_local_coordinate_error_m=max(i[0] for i in res),near_uv=near,far_uv=far,drivers=18,initial_uv=res[0][1])
if os.getenv('STATS'):Path(os.getenv('STATS')).write_text(json.dumps(out,indent=2)+'\n')
print('TRACKING PASSED',out)
