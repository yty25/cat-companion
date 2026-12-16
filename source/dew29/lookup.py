"""Local pose evaluation for views 04 and 06. Never overwrite the standing master."""
from pathlib import Path
import os
here=Path(__file__).resolve().parent
exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0])
sc=bpy.context.scene
cam=sc.camera
sc.cycles.samples=32 if 'HERO' in os.environ else 10
sc.render.resolution_x=880;sc.render.resolution_y=800
sc.render.use_persistent_data=True
bpy.data.objects['Studio • shadow floor'].visible_camera=False
poseStats={}
for tag,roll,pitch,neck,tilt in [('curious',-20,-14,-9,.165),('lift',1.5,-14,-8,.125)]:
    ear=22.5 if tag=='lift' else 13.4
    set_pose({'Neck':((1,0,0),neck),'Ear.R':((.56,1,0),ear+1.6),'Ear.L':((-.58,1,0),-ear)})
    skin['Daylight']=.46 if tag=='lift' else .114
    for side in "LR":skin.data.shape_keys.key_blocks["Relax."+side].value=-.15 if tag=="lift" else (-.113 if side=="L" else -.145)
    skin.update_tag()
    pb=rig.pose.bones['Head'];Q=pb.bone.matrix_local.to_quaternion()
    pb.rotation_quaternion=(Q.inverted() @ Quaternion((1,0,0),math.radians(pitch)) @ Quaternion((0,1,0),math.radians(roll)) @ Q)
    bpy.context.view_layer.update()
    bad=intersections(points(skin),faces)
    print('POSE',tag,'cage intersections',len(bad),bad[:4],flush=True)
    sub.show_viewport=True;bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    evaluated=skin.evaluated_get(dg).data
    smoothBad=intersections(points(skin),[tuple(f.vertices) for f in evaluated.polygons])
    print('smooth intersections',len(smoothBad),flush=True)
    poseStats[tag]=dict(head_roll=roll,head_pitch=pitch,neck_pitch=neck,cage_intersections=len(bad),smooth_intersections=len(smoothBad))
    assert len(bad)==len(smoothBad)==0
    eyes=np.mean([np.mean(points(o),axis=0)+np.array(o.location) for o in (bpy.data.objects['Eye.L'],bpy.data.objects['Eye.R'])],axis=0)
    print('eyes',eyes,flush=True)
    target=Vector(eyes)+Vector((.001,.012,-.019))
    cam.location=target+Vector((.012,-.85,tilt))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=.222
    sc.render.filepath=str((here if 'HERO' in os.environ else here/'trials')/(tag+'.png'))
    bpy.ops.render.render(write_still=True)
    sub.show_viewport=False

if 'HERO' in os.environ: (here/'lift-check.json').write_text(json.dumps(poseStats,indent=2)+'\n')
