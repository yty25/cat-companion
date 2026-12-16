"""Portrait trial with low ears, relaxed eyelids and a high camera."""
from pathlib import Path
import os,bpy,json,math,numpy as np
from mathutils import Vector,Quaternion
from bpy_extras.object_utils import world_to_camera_view as project
here=Path(__file__).resolve().parent
exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0])
sc=bpy.context.scene;cam=sc.camera;O=bpy.data.objects
def aim(obj,target):
 obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
set_pose({'Neck':((1,0,0),-9.5),'Ear.R':((15,-3,21),25.98),'Ear.L':((9,-9,-3),13.08)})
pb=rig.pose.bones['Head'];Q=pb.bone.matrix_local.to_quaternion()
pb.rotation_quaternion=Q.inverted()@Quaternion((1,0,0),math.radians(-17.8))@Quaternion((0,1,0),math.radians(7.))@Quaternion((0,0,1),math.radians(-17.8))@Q
skin['Daylight']=.172
skin['Dusk']=.292
skin['GazeX']=-.205
skin['GazeZ']=.073
skin['Convergence']=.12
keys=skin.data.shape_keys.key_blocks
keys['Relax.R'].value=.628;keys['Relax.L'].value=.713
skin.update_tag();bpy.context.view_layer.update()
assert len(intersections(points(skin),faces))==0
sub.show_viewport=True;bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
e=skin.evaluated_get(dg).data
assert len(intersections(points(skin),[tuple(f.vertices) for f in e.polygons]))==0
def center(n):
 ob=O[n].evaluated_get(dg)
 return np.array([ob.matrix_world@v.co for v in ob.data.vertices])
L,R=[center('Eye.'+x).mean(0) for x in 'RL']
mid=Vector(.5*(L+R));target=mid+Vector((0.,0.,-.018))
nose=center('Nose leather')
tip=nose[nose[:,1]<np.quantile(nose[:,1],.038)].mean(0)
cam.data.type='PERSP';cam.data.lens=214.
sc.render.resolution_x=1024;sc.render.resolution_y=912;sc.render.resolution_percentage=100
def fit(v):
 cam.location=target+Vector((v[0],-.79,v[1])).normalized()*1.298
 aim(cam,target)
 cam.rotation_euler=(cam.rotation_euler.to_quaternion()@Quaternion((0,0,1),v[2])).to_euler()
 bpy.context.view_layer.update()
 def xy(p):
    a=project(sc,cam,Vector(p))
    return np.array((a.x*1024,(1-a.y)*912))
 l,r,n=points2=np.array([xy(p) for p in (L,R,tip)])
 sep=np.linalg.norm(l-r)
 return np.r_[(n-.5*(l+r))/sep,(r[1]-l[1])/sep],points2
# Relative distances in the eye plane. Head geometry stays fixed.
goal=np.array([-.074,.537,.135])
params=np.array([.08,.27,0.])
for j in range(5):
 out,_=fit(params)
 jac=np.stack([(fit(params+x)[0]-out)/.002 for x in np.eye(3)*.002]).T
 params+=np.linalg.solve(jac,goal-out)
out,positions=fit(params)
assert abs(out-goal).max()<.001
print('CAMERA',params,positions,flush=True)
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-mid).length-.01
cam.data.dof.aperture_fstop=17.
O['Studio • shadow floor'].visible_camera=False
for name,pos,energy,size,colour in [('Area',(-.441,-.69,.554),16.3,.51,(1.,.892,.68)),('Area.001',(.41,-.53,.30),5.8,.645,(1.,.888,.811)),('Area.002',(.16,.127,.646),7.6,.55,(1.,.804,.549))]:
 o=O[name];o.location=pos;o.data.energy=energy;o.data.size=size;o.data.color=colour;aim(o,target)
O['Ivory card'].data.energy=.46
for panel in bpy.data.collections['Window reflections • glossy only'].objects:
 if panel.name.startswith('Window'):panel.delta_location=(-.062,0,.198)
 if panel.name.startswith('Reading lamp'):panel.delta_location=(-.13,0,.165)
bg=sc.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.434,.412,.392,1.)
bg.inputs[1].default_value=.318
film=bpy.data.materials['Moist cornea'].node_tree
film.nodes['MULTIPLY.001'].inputs[1].default_value=.172
for eye in 'LR':
 n=O['Eye.'+eye].data.materials[0].node_tree.nodes
 n['Glaze | Storm grey'].inputs[1].default_value=.734
 n['Pool | Eyelid falloff'].inputs[4].default_value=.46
 n['Pupil return'].inputs[2].default_value=.0096
 n['Glass | Shadow'].inputs[1].default_value=-.448
 n['Pool | Ambient gradient'].inputs[3].default_value=.902 if eye=='R' else 1.019
 n['Veil colour'].inputs[1].default_value=(.392,.416,.421,1.) if eye=='R' else (.63,.633,.576,1.)
 n['Pool | Ambient gradient'].inputs[4].default_value=.81
 n['Mist | Sky taper'].inputs[3].default_value=.730 if eye=='R' else .330
 n['Dew • Peripheral bounce'].inputs[4].default_value=1.15
bpy.context.view_layer.update()
sc.cycles.samples=14;sc.cycles.adaptive_min_samples=8
sc.cycles.denoising_prefilter='ACCURATE'
sc.render.resolution_percentage=58
s=os.getenv('TAG','rest')
device=sc.cycles.device
if os.getenv('SAVE'):
 rig.name='Pose study | look up';rig.hide_set(True);rig.hide_render=True
 sc.render.resolution_percentage=100;sc.cycles.samples=76;sc.cycles.adaptive_min_samples=24
 sc.cycles.adaptive_threshold=.014;sc.cycles.device='CPU'
 sc.name='Companion | Resting Gaze';sc.render.filepath='//rest.png'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(here/'companion-rest40.blend'),compress=True)
 sc.cycles.device=device
(here/(s+'-projection.json')).write_text(json.dumps(dict(camera=params.tolist(),positions=positions.tolist(),expected=goal.tolist(),measured=out.tolist()),indent=2))
sc.render.filepath=str(here/(s+'.png'))
if not os.getenv('NO_RENDER'):bpy.ops.render.render(write_still=True)
