"""Sample the moving tear reservoir with the subdivided eyelid, cornea, and coat. Test rig only."""
import hashlib
import json
import math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree

here = Path(__file__).resolve().parent
master = Path(bpy.data.filepath)
assert bpy.app.background and master.is_file()
skin = bpy.data.objects['Feline skin']
coat = bpy.data.objects['Combed undercoat and guard hairs']
assert not any(m.type == 'ARMATURE' for m in skin.modifiers), 'Open the unposed master.'
assert np.allclose(skin.matrix_world, coat.matrix_world, atol=1e-7)
assert np.allclose(skin.matrix_world.to_scale(), (1,1,1), atol=1e-7)

# Same rest bones, local rotations and skinning as the pose studies.
bones={}
def bone(name,head,tail,parent=None):bones[name]=(Vector(head)*.01,Vector(tail)*.01,parent)
bone('Pelvis',(0,15,24),(0,7,23))
bone('Spine',(0,7,23),(0,-2,23),'Pelvis')
bone('Chest',(0,-2,23),(0,-11,25),'Spine');bone('Neck',(0,-11,25),(0,-18.8,28.8),'Chest')
bone('Head',(0,-18.8,28.8),(0,-26.6,27),'Neck')
tt=[(0,20.0,21.4),(1,26.5,16.2),(3.8,33.5,7.7),(8.1,38,5.0),(12.8,40.6,5.1),(15.45,37.9,9.4)]
for j in range(5):bone(f'Tail.{j+1:02}',tt[j],tt[j+1],f'Tail.{j:02}' if j else 'Pelvis')
for s,suf in [(1,'.L'),(-1,'.R')]:
    bone('Scapula'+suf,(4.3*s,-7.0,27),(4.7*s,-12,22),'Chest')
    bone('Ear'+suf,(3.4*s,-20.9,32),(4.8*s,-20,36.5),'Head')
    for stem,pts,parent in [('Fore',[(4.7,-12,22),(4.68,-8.8,14.15),(4.13,-12.08,4.03),(4.14,-12.61,2.63),(4.14,-15.15,.55)],'Scapula'+suf),
                            ('Hind',[(5.4,13.6,23),(4.99,10.59,14.65),(4.65,16.55,7.22),(4.51,14.11,2.58),(4.51,11.92,.55)],'Pelvis')]:
        pp=[(s*x,y+(s*(.80 if stem=='Fore' else -.6) if i>1 else 0),z) for i,(x,y,z) in enumerate(pts)]
        for j,key in enumerate(['Upper','Lower','Pastern','Paw']):
            name=stem+'.'+key+suf;bone(name,pp[j],pp[j+1],parent);parent=name
rig_data=bpy.data.armatures.new('Temporary test');rig=bpy.data.objects.new('Temporary test',rig_data);bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for name,(a,b,p) in bones.items():
    eb=rig_data.edit_bones.new(name);eb.head=a;eb.tail=b
    if p:eb.parent=rig_data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
# Use the same full facial deformation as the portrait rigs. A skin-only
# pose would leave the eye and nose meshes behind when the head rotates.
face_meshes = [o for o in bpy.data.collections['Feline'].objects if o.type == 'MESH']
for o in face_meshes:
    assert set(g.name for g in o.vertex_groups)<=set(bones)
    mod=o.modifiers.new('Temporary bend check','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True;o.modifiers.move(len(o.modifiers)-1,0)
def set_pose(rot):
    for p in rig.pose.bones:p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0)
    for name,(axis,deg) in rot.items():
        pb=rig.pose.bones[name];local=pb.bone.matrix_local.to_quaternion().inverted()@Vector(axis)
        pb.rotation_quaternion=Quaternion(local,math.radians(deg))
    bpy.context.view_layer.update()

sub = skin.modifiers['Subdivision | editable cage']
assert sub.levels >= 1
sub.show_viewport = True
keys = skin.data.shape_keys.key_blocks
initial_lids = [keys['Relax.' + side].value for side in 'LR']
set_pose({})


def strands():
    bpy.context.view_layer.update()
    evaluated = coat.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    p = np.empty((len(evaluated.points), 3), np.float32)
    assert len(p) == len(evaluated.curves) * 5
    evaluated.attributes['position'].data.foreach_get('vector', p.ravel())
    assert np.isfinite(p).all()
    return p.reshape(-1, 5, 3)


# Parameters from lookup, study_angles and portraitlight. Units are degrees.
# (pitch, roll, yaw, neck pitch, right ear, left ear, left lid, right lid)
poses = {
    'curious': (-14., -20., 0., -9., 15., -13.4, -.113, -.145),
    'lift': (-14., 1.5, 0., -8., 24.1, -22.5, -.15, -.15),
    'door': (-15.5, 15.7, 2., -8.5, 9.7, -6., .46, .508),
    'sofa': (-14.3, 25.7, -4.4, -8., 14.7, -11., .052, .10),
    'portrait': (-6.2, -13., 3., -6., 11.5, -5., .18, .135),
    'ceiling': (-68.2, -20.8, -37., -34.1 * 1.038, 32.80, 35.75, -.149, -.138),
}


def lids(values):
    for side, amount in zip('LR', values):
        k = keys['Relax.' + side]
        k.value = amount
        assert abs(k.value - amount) < 1e-5
    skin.update_tag()


def centers():
    dg=bpy.context.evaluated_depsgraph_get()
    out={}
    for label in ('Eye.L','Eye.R','Corneal film.L','Corneal film.R','Nose leather',
                  'Tear meniscus.L','Tear meniscus.R','Nostril 1','Nostril -1','Philtrum and lip corners'):
        mesh=bpy.data.objects[label].evaluated_get(dg)
        assert any(m.type=='ARMATURE' and m.object==rig for m in bpy.data.objects[label].modifiers),label
        pts=np.empty((len(mesh.data.vertices),3),np.float32)
        mesh.data.vertices.foreach_get('co',pts.ravel())
        out[label]=np.asarray(mesh.matrix_world@Vector(pts.astype(float).mean(0)))
    return out
reference_centers=centers()
def pose(name):
    pitch, roll, yaw, tilt, right, left, l, r = poses[name]
    neck_axis, er, el = (1, 0, 0), (.56, 1, 0), (-.58, 1, 0)
    if name == 'portrait':
        er, el = (.51, 1, 0), (-.53, 1, 0)
    if name == 'ceiling':
        neck_axis, er, el = (1, 0, .28), (24, 4, 22), (25, -13, -22)
    set_pose({'Neck': (neck_axis, tilt), 'Ear.R': (er, right), 'Ear.L': (el, left)})
    # A modest lift at the base in the attentive study, in head-local axes.
    for side,shift in [('R',(-.00255,0,.0032)),('L',(.00025,0,.0023))]:
        ear=rig.pose.bones['Ear.'+side]
        ear.location=ear.bone.matrix_local.to_quaternion().inverted() @ Vector(shift if name=='ceiling' else (0,0,0))
    lids((l, r))
    h = rig.pose.bones['Head']
    q = h.bone.matrix_local.to_quaternion()
    a = Quaternion((1, 0, 0), math.radians(pitch))
    b = Quaternion((0, 1, 0), math.radians(roll))
    c = Quaternion((0, 0, 1), math.radians(yaw))
    if name == 'ceiling':
        # room.py uses a 62-degree camera elevation, counter-rotating the neck.
        n = rig.pose.bones['Neck']
        basis = n.bone.matrix_local.to_quaternion()
        inverse = (basis @ n.rotation_quaternion @ basis.inverted()).inverted()
        h.rotation_quaternion = q.inverted() @ inverse @ c @ a @ b @ q
    elif name in ('curious', 'lift'):
        h.rotation_quaternion = q.inverted() @ a @ b @ q
    else:
        h.rotation_quaternion = q.inverted() @ a @ b @ c @ q
    bpy.context.view_layer.update()
    current=centers()
    for part,center in current.items():
        assert np.linalg.norm(center-reference_centers[part])>1e-4, (name,part,'unposed')
    for side in ('L','R'):
        key,film='Eye.'+side,'Corneal film.'+side
        before=np.linalg.norm(reference_centers[key]-reference_centers[film])
        assert abs(np.linalg.norm(current[key]-current[film])-before)<1e-5


scope={'__file__':str(here/'tear_check.py')}
exec((here/'tear_check.py').read_text().split('states=sample()')[0],scope)
def crossings():
    dg=bpy.context.evaluated_depsgraph_get()
    p=strands()
    lo=np.min(p[:,1:],axis=1);hi=np.max(p[:,1:],axis=1)
    results={}
    for key in ['Tear meniscus.L','Tear meniscus.R','Corneal film.L','Corneal film.R','Eye.L','Eye.R']:
        o=bpy.data.objects[key].evaluated_get(dg)
        m=coat.matrix_world.inverted()@o.matrix_world
        v=[m@q.co for q in o.data.vertices]
        f=[tuple(face.vertices) for face in o.data.polygons]
        tree=BVHTree.FromPolygons(v,f)
        assert not [(i,j) for i,j in tree.overlap(tree) if i<j and set(f[i]).isdisjoint(f[j])]
        candidates=np.flatnonzero(np.all((lo<=np.max(v,0)+1e-6)&(hi>=np.min(v,0)-1e-6),axis=1))
        hits=[]
        for i in candidates:
            for j in range(1,4):
                a,b=map(Vector,p[i,j:j+2]);e=b-a
                if e.length and tree.ray_cast(a,e.normalized(),e.length)[0] is not None:hits.append([int(i),j])
        results[key]=dict(box_candidates=len(candidates),contacts=hits,self_intersections=0)
    return results
def trace(name):
    sample=scope['measure']()
    rays=crossings()
    misses=np.count_nonzero(sample)
    checks[name]=dict(misses=int(misses),maximum_miss_mm=float(np.max(abs(sample))),coat=rays)
    print(name,misses,'missed surface contacts',[(k,len(x['contacts'])) for k,x in rays.items()],flush=True)
neutral = strands()
checks={}
trace('neutral')
lids([.105,.084]);trace('front')
for name in poses:
    pose(name)
    trace(name)
set_pose({});lids(initial_lids)
assert np.max(np.linalg.norm(strands()-neutral,axis=2))<1.e-6
(here/'angles.json').write_text(json.dumps(dict(poses=checks,coat_strands=len(neutral),free_spans=3,sections_per_eye=125),indent=2)+'\n')
