"""03 & 05. Bend the editable cage and change the practical lighting for each study."""
from pathlib import Path
import os
here=Path(__file__).resolve().parent
exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0])
sc=bpy.context.scene;cam=sc.camera
final='HERO' in os.environ
sc.render.resolution_x=880;sc.render.resolution_y=800
sc.render.resolution_percentage=100 if final else 55
sc.cycles.samples=72 if final else 9
sc.render.use_persistent_data=True
light=bpy.data.objects
light['Studio • shadow floor'].visible_camera=False
stats={}
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for tag,roll,pitch,yaw,neck,ear,relax,pupil,tilt,pan in [
    ('door',15.7,-15.5,2.0,-8.5,7,.495,.402,.191,.038),
    ('sofa',25.7,-14.3,-4.4,-8.,12.0,.087,-.62,.218,.009)]:
    set_pose({'Neck':((1,0,0),neck),'Ear.R':((.56,1,0),ear+2.7),'Ear.L':((-.58,1,0),-ear+1.)})
    skin['Daylight']=pupil
    skin['Dusk']=.32 if tag=='door' else .31
    for panel in bpy.data.collections['Window reflections • glossy only'].objects:
        if panel.name.startswith('Window'):
            panel.delta_location=(.136,0,.461) if tag=='door' else (.327,0,.259)
        if panel.name.startswith('Reading lamp'):
            panel.delta_location=(-.13,0,.28) if tag=='door' else (.05,0,.13)
    skin['Convergence']=.29 if tag=='sofa' else 0.
    skin['GazeX'],skin['GazeZ']=(.23,-.406) if tag=='sofa' else (-.02,.058)
    for suffix,delta in zip('LR',[-.035,.013]):
        skin.data.shape_keys.key_blocks['Relax.'+suffix].value=max(0,relax+delta)
    skin.update_tag()
    pb=rig.pose.bones['Head'];Q=pb.bone.matrix_local.to_quaternion()
    pb.rotation_quaternion=(Q.inverted() @ Quaternion((1,0,0),math.radians(pitch)) @ Quaternion((0,1,0),math.radians(roll)) @ Quaternion((0,0,1),math.radians(yaw)) @ Q)
    bpy.context.view_layer.update()
    bad=intersections(points(skin),faces)
    sub.show_viewport=True;bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    evaluated=skin.evaluated_get(dg).data
    smoothBad=intersections(points(skin),[tuple(f.vertices) for f in evaluated.polygons])
    print('CAGE/SUB',tag,len(bad),len(smoothBad),flush=True)
    assert len(bad)==len(smoothBad)==0
    eyes=np.mean([np.mean(points(o),axis=0)+np.array(o.location) for o in (light['Eye.L'],light['Eye.R'])],axis=0)
    target=Vector(eyes)+Vector((-.004,.011,-.020))
    cam.location=target+Vector((pan,-.85,tilt))
    aim(cam,target)
    cam.data.type='PERSP';cam.data.lens=129
    cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=15.
    cam.data.dof.focus_distance=(cam.location-Vector(eyes)).length-.006
    daylight=tag=='door'
    tones=[(1.,.986,.96),(.79,.906,1.),(1.,.81,.67)] if daylight else [(1.,.800,.586),(1.,.902,.767),(1.,.68,.438)]
    powers=[22.3,6.98,12.4] if daylight else [8.86,5.1,3.38]
    positions=[(-.58,-.84,.62),(.46,-.71,.35),(.39,-.087,.493)] if daylight else [(-.39,-.76,.403),(.48,-.68,.521),(.257,.027,.53)]
    for name,pos,energy,power,color in zip(['Area','Area.001','Area.002'],positions,powers,[.623,.52,.32],tones):
        o=light[name];o.location=pos;o.data.energy=energy;o.data.size=power;o.data.color=color;aim(o,target)
    light['Ivory card'].data.energy=1.13 if daylight else .47
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[1].default_value=.249 if daylight else .097
    bg.inputs[0].default_value=(.60,.532,.413,1.) if daylight else (.491,.351,.259,1.)
    stats[tag]=dict(head_roll=roll,head_pitch=pitch,head_yaw=yaw,neck_pitch=neck,cage_intersections=len(bad),smooth_intersections=len(smoothBad),daylight=pupil,convergence=skin["Convergence"],gaze=[skin["GazeX"],skin["GazeZ"]])
    t=bpy.data.materials['Moist cornea'].node_tree
    t.nodes['MULTIPLY.001'].inputs[1].default_value=.72 if daylight else .155
    t.nodes['MULTIPLY.004'].inputs[1].default_value=.194 if daylight else .018
    sc.render.resolution_percentage=100 if final else 78
    sc.render.filepath=str(here/(os.environ.get('TAG','')+tag+'.png'))
    bpy.ops.render.render(write_still=True)
    sub.show_viewport=False
if final:(here/'angles-check.json').write_text(json.dumps(stats,indent=2)+'\n')
