from pathlib import Path
import bpy,runpy,os
from mathutils import Vector,Matrix
d=Path(__file__).resolve().parent
s=bpy.context.scene;cam=s.camera;sk=bpy.data.objects['Feline skin']
s.render.resolution_x=900;s.render.resolution_y=1200;s.render.resolution_percentage=100
s.cycles.samples=92;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.013
s.cycles.use_denoising=True;s.cycles.denoising_prefilter='ACCURATE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.render.use_persistent_data=True
target=Vector((.0,-.24,.254))
for name,pos,power,size,col in [('Area',(.172,-.737,.612),17.1,.65,(1.,.84,.674)),('Area.001',(-.393,-.727,.409),6.67,.48,(1.,.715,.589)),('Area.002',(.355,.169,.619),9.7,.566,(1.,.68,.45))]:
 l=bpy.data.objects[name];l.location=pos;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler();l.data.energy=power;l.data.color=col;l.data.size=size
bpy.data.objects['Ivory card'].data.energy=1.31
bpy.data.objects['Studio • shadow floor'].visible_camera=False
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.075
bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.55,.38,.274,1.);bg.inputs[1].default_value=.222
for k,val in [('Relax.R',.507),('Relax.L',.975)]:sk.data.shape_keys.key_blocks[k].value=val
sk['GazeX']=-.61;sk['GazeZ']=-.10;sk['Daylight']=-.03;sk['Convergence']=.14;sk.update_tag()
bpy.context.view_layer.update()
scene=s
exec((d/'check_deformation.py').read_text().split('def hair_roots():')[0])
s=scene

for yaw,tilt,T,B,E,F in [(10,14,24,.26,-31,34)]:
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
    sbad=intersections(points(skin),[tuple(f.vertices) for f in ev.polygons])
    print('NOD',yaw,tilt,T,B,E,F,len(bad),len(sbad),P[faces[bad[0][0]][0]] if bad else 'ok',flush=True)
    if not (bad or sbad):break
assert not(bad or sbad)
transform=pb.matrix @ pb.bone.matrix_local.inverted()
for ob in bpy.data.collections['Window reflections • glossy only'].objects:
    ob.location=transform@ob.location
for pattern in ['before-nook' if 'focus21' in bpy.data.filepath else 'after-nook']:
    md=runpy.run_path(str(d/'closecamera.py'))
    o,R,f=md['pose']
    cam.location=transform@Vector(o*.001)
    cam.rotation_euler=(transform.to_3x3()@Matrix(R)).to_euler()
    cam.data.type='PERSP';cam.data.sensor_fit='AUTO';cam.data.sensor_width=36.;cam.data.lens=f
    cam.data.clip_start=.003
    cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=9.;cam.data.dof.focus_distance=(cam.location-transform@Vector((-.0178,-.246,.2755))).length+.0006
    s.render.filepath=str(d/(pattern+'.png'))
    (d/(pattern+'.json')).write_text(json.dumps(dict(cage_self_intersections=len(bad),smooth_self_intersections=len(sbad),neck_deg=T,yaw_deg=yaw,pitch_deg=tilt,lens_mm=f),indent=2))
    prior_dof=cam.data.dof.use_dof
    area=runpy.run_path(str(d/'measure.py'))['measure']()
    (d/(pattern.replace('nook','aperture')+'.json')).write_text(json.dumps(area,indent=2))
    cam.data.dof.use_dof=prior_dof
    bpy.ops.render.render(write_still=True)
