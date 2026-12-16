"""Compare a high viewpoint with a low one in the same range of relative face angles."""
from pathlib import Path
import os
here=Path(__file__).resolve().parent
exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0])
sc=bpy.context.scene;cam=sc.camera
sc.cycles.samples=96;sc.render.resolution_x=1320;sc.render.resolution_y=1200;sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
o=bpy.data.objects
o['Studio • shadow floor'].visible_camera=False
def aim(ob,t):ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler()
for name,loc,e,col,size in [('Area',(-.257,-.615,1.176),26,(1.,.93,.81),.372), ('Area.001',(.48,-.617,.673),8.2,(1.,.939,.864),.585),('Area.002',(.069,.536,.740),9.54,(1.,.758,.54),.623)]:
    l=o[name];l.location=loc;l.data.energy=e;l.data.color=col;l.data.size=size;aim(l,(0,-.154,.271))
base=sc.world.node_tree.nodes['Background']
base.inputs[0].default_value=(.561,.514,.469,1.)
base.inputs[1].default_value=.309
old={ob.name:ob.location.copy() for ob in bpy.data.collections['Window reflections • glossy only'].objects}
for side in "LR":
    skin.data.shape_keys.key_blocks['Relax.'+side].value=-.149 if side=='L' else -.138
skin['Daylight']=.298;skin['Dusk']=.013
# No warm bounce at this elevation. The shaded pupil and key light still respond to the scene.
for side in 'LR':
    n=bpy.data.objects['Eye.'+side].data.materials[0].node_tree.nodes
    n['Pupil return'].inputs[2].default_value=.0037
    n['Scattered light'].inputs[1].default_value=(.727,.829,.932,1.)
    n['Dusk attenuation'].inputs[2].default_value=.842
skin['GazeX']=.67;skin['GazeZ']=-.362;skin['Convergence']=.49
skin.update_tag()
stats=[]
for up in [62,58,54,50,47,45,42]:
    neck=-.50*(up+6.2);pitch=-(up+6.2)-neck
    set_pose({'Neck':((1.,0.,.28),neck*1.038),'Ear.R':((24,4,22),32.80),'Ear.L':((25,-13,-22),35.75)})
    # A modest lift at the base in the attentive study, in head-local axes.
    for side,shift in [('R',(-.00255,0,.0032)),('L',(.00025,0,.0023))]:
        ear=rig.pose.bones['Ear.'+side]
        ear.location=ear.bone.matrix_local.to_quaternion().inverted() @ Vector(shift)
    pb=rig.pose.bones['Head'];Q=pb.bone.matrix_local.to_quaternion()
    n=rig.pose.bones['Neck']
    N=n.bone.matrix_local.to_quaternion()
    twist=Quaternion((0,0,1),math.radians(-37.0))
    pb.rotation_quaternion=(Q.inverted() @ (N @ n.rotation_quaternion @ N.inverted()).inverted() @ twist @ Quaternion((1,0,0),math.radians(pitch+neck)) @ Quaternion((0,1,0),math.radians(-20.8)) @ Q)
    bpy.context.view_layer.update()
    bad=intersections(points(skin),faces)
    sub.show_viewport=True;bpy.context.view_layer.update()
    ev=skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    sbad=intersections(points(skin),[tuple(f.vertices) for f in ev.polygons])
    print('CHECK',up,len(bad),len(sbad),flush=True)
    stats.append([up,len(bad),len(sbad)])
    if not len(bad)+len(sbad):break
    sub.show_viewport=False
assert len(bad)+len(sbad)==0
(here/'high-poses.json').write_text(json.dumps(stats))
eyes=Vector(np.mean([np.mean(points(e),axis=0)+np.array(e.location) for e in (o['Eye.L'],o['Eye.R'])],axis=0))
rotation=twist @ Quaternion((1.,0.,0.),math.radians(-up))
for label,v in old.items():o[label].location=eyes+rotation@(v-Vector((0,-.23,.275)))
target=eyes+rotation@Vector((.001,.012,-.019))
cam.location=target+rotation@Vector((.050,-.91,0.))
aim(cam,target)
cam.rotation_euler=(cam.rotation_euler.to_quaternion() @ Quaternion((0,0,1),math.radians(-5.55))).to_euler()
cam.data.type='PERSP';cam.data.lens=143
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=33
cam.data.dof.focus_distance=(cam.location-eyes).length-.009
sc.view_settings.exposure=.2
sc.cycles.adaptive_threshold=.012
sc.cycles.adaptive_min_samples=22
sc.cycles.denoising_prefilter='ACCURATE'
# Geometry outside the view, reflected only in glossy rays.
from mathutils import Vector
def strip(name,x,z,w,h,color,power,angle=0):
    mesh=bpy.data.meshes.new(name)
    T=rotation@Quaternion((0,1,0),math.radians(angle))
    vs=[T@Vector((i*w/2,0,j*h/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mesh.from_pydata(vs,[],[(0,1,2,3)])
    ob=bpy.data.objects.new(name,mesh);sc.collection.objects.link(ob)
    ob.location=eyes+rotation@Vector((x,-.86,z))
    ob.visible_camera=False;ob.visible_glossy=True
    ob.visible_diffuse=ob.visible_shadow=ob.visible_transmission=ob.visible_volume_scatter=False
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nt=mat.node_tree;n=nt.nodes.new('ShaderNodeEmission')
    n.inputs['Color'].default_value=(*color,1.);n.inputs['Strength'].default_value=power
    nt.links.new(n.outputs[0],nt.nodes['Material Output'].inputs[0])
    ob.data.materials.append(mat)
    ob.display_type='WIRE'
clr=(1.,.94,.84)
strip('Ceiling | cove',-.022,.166,.56,.030,clr,95.,3)
strip('Ceiling | left',-.192,.219,.031,.406,clr,104.,3)
strip('Wall | reflected warmth',.226,.231,.465,.48,(1.,.36,.20),1.72,5)
strip('Window | reflected sky',-.45,.22,.53,.64,(.63,.8,1.),2.76,3)
strip('Ceiling | small spot',.432,.096,.086,.077,clr,156.0,4)
o['Area'].data.energy=20.5
o['Area'].location=eyes+rotation@Vector((-.346,-.79,.39));aim(o['Area'],eyes)
o['Area'].data.size=.36
o['Area'].data.color=(.844,.944,1.)
o['Area.001'].data.energy=8.95
o['Area.002'].data.energy=14.
base.inputs[0].default_value=(.622,.596,.526,1.)
base.inputs[1].default_value=.305
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.41
sc.view_settings.use_white_balance=True
sc.view_settings.white_balance_temperature=6780.
exec((here/"ceiling_reflection.py").read_text())
sc.render.filepath='//ceiling.png'
rig.name='Pose study | look up';rig.hide_render=True;rig.show_in_front=False;rig.hide_set(True)
sc.name='Companion | Ceiling light'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.objects.active=skin

skin['GazeX']=.305;skin['GazeZ']=-.218;skin['Daylight']=.075;skin['Convergence']=.31
skin.update_tag()
for side in 'LR':
    n=o['Eye.'+side].data.materials[0].node_tree.nodes
    n['Pupil return'].inputs[2].default_value=.0038 if side=='R' else .0056
    n['Dusk attenuation'].inputs[2].default_value=.902
    n['Pupil | MULTIPLY.002'].inputs[1].default_value=.488
    n['Pool | Ambient gradient'].inputs[3].default_value=.766
film=bpy.data.materials['Moist cornea'].node_tree.nodes
film['MULTIPLY.007'].inputs[1].default_value=1.98
film['MULTIPLY.006'].inputs[1].default_value=(21.5,1.,37.5)
film['MULTIPLY.001'].inputs[1].default_value=.036
bpy.context.view_layer.update()
import runpy
runpy.run_path(str(here/'high.py'))
if os.getenv('SAVE'):
 sc.cycles.samples=58
 sc.render.resolution_x=1694;sc.render.resolution_y=1540
 sc.cycles.device='CPU'
 bpy.ops.wm.save_as_mainfile(filepath=str(here/'companion-ceiling39.blend'),compress=True)
