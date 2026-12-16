"""Inspect a re-opened master. The temporary armature is never saved into the asset."""
import bpy,bmesh,math,numpy as np,json
from pathlib import Path
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent
skin=bpy.data.objects['Feline skin'];cat=bpy.data.collections['Feline'];objects=[o for o in cat.objects if o.type=='MESH']
bm=bmesh.new();bm.from_mesh(skin.data)
assert all(e.is_manifold for e in bm.edges);assert all(f.calc_area()>1e-12 for f in bm.faces)
bm.verts.ensure_lookup_table();visited={bm.verts[0]};stack=list(visited)
while stack:
    for e in stack.pop().link_edges:
        for v in e.verts:
            if v not in visited:stack.append(v);visited.add(v)
assert len(visited)==len(bm.verts)
stats={'cage_vertices':len(bm.verts),'cage_faces':len(bm.faces),'cage_quads':sum(len(f.verts)==4 for f in bm.faces),'connected_components':1,'boundary_edges':0}
bm.free()
for o in objects:
    for v in o.data.vertices:
        assert len(v.groups)<=4,(o.name,v.index)
        assert abs(sum(g.weight for g in v.groups)-1)<.002,(o.name,v.index)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.type=='IMAGE')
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
for o in objects:
    assert set(g.name for g in o.vertex_groups)<=set(bones)
    mod=o.modifiers.new('Temporary bend check','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True;o.modifiers.move(len(o.modifiers)-1,0)
# Test cage without subdivision and with the same weights as the delivered hair roots.
sub=skin.modifiers.get('Subdivision | editable cage');sub.show_viewport=False
def points(o):
    data=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    a=np.empty((len(data.vertices),3),np.float32);data.vertices.foreach_get('co',a.ravel());return a
def intersections(P,faces):
    tr=BVHTree.FromPolygons(P,faces)
    return [(a,b) for a,b in tr.overlap(tr) if a<b and not set(faces[a]).intersection(faces[b])]
def set_pose(rot):
    for p in rig.pose.bones:p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0)
    for name,(axis,deg) in rot.items():
        pb=rig.pose.bones[name];local=pb.bone.matrix_local.to_quaternion().inverted()@Vector(axis)
        pb.rotation_quaternion=Quaternion(local,math.radians(deg))
    bpy.context.view_layer.update()
edges=np.array([tuple(e.vertices) for e in skin.data.edges]);faces=[tuple(p.vertices) for p in skin.data.polygons]
def hair_roots():
    sub.show_viewport=True
    bpy.context.view_layer.update()
    groom=bpy.data.objects['Combed undercoat and guard hairs']
    data=groom.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    coords=np.empty((len(data.points),3),np.float32)
    data.attributes['position'].data.foreach_get('vector',coords.ravel())
    sub.show_viewport=False
    bpy.context.view_layer.update()
    return coords[::5].copy()
rest=points(skin)
hair_rest=hair_roots()
length=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1)
initial=intersections(rest,faces);stats['rest_self_intersections']=len(initial);assert not initial,initial[:10]
def smooth_intersections():
    sub.show_viewport=True;bpy.context.view_layer.update()
    data=skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    found=intersections(points(skin),[tuple(p.vertices) for p in data.polygons])
    sub.show_viewport=False;bpy.context.view_layer.update()
    return len(found)
stats['subdivided_rest_intersections']=smooth_intersections()
assert stats['subdivided_rest_intersections']==0
stats['fully_weighted_objects']=len(objects);stats['poses']={}
cases={'foreleg':{'Scapula.L':((1,0,0),6),'Fore.Upper.L':((1,0,0),12),'Fore.Lower.L':((1,0,0),-32),'Fore.Pastern.L':((1,0,0),16)},
       'hindleg':{'Hind.Upper.R':((1,0,0),-8),'Hind.Lower.R':((1,0,0),24),'Hind.Pastern.R':((1,0,0),-18)},
       'head_tail':{'Head':((0,0,1),14),'Tail.02':((0,0,1),19),'Tail.03':((1,0,0),-14)}}
for label,rot in cases.items():
    set_pose(rot);p=points(skin);h=hair_roots()
    dist=np.linalg.norm(p-rest,axis=1);stretch=np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)/length
    pairs=intersections(p,faces)
    stats['poses'][label]={'max_travel_cm':round(float(dist.max()*100),3),'groom_max_travel_cm':round(float(np.linalg.norm(h-hair_rest,axis=1).max()*100),3),
      'p99_edge_ratio':round(float(np.quantile(stretch,.99)),3),'self_intersections':len(pairs)}
    stats['poses'][label]['subdivided_intersections']=smooth_intersections()
    assert stats['poses'][label]['subdivided_intersections']==0,(label,stats['poses'][label])
    print('CHECK',label,stats['poses'][label],pairs[:4],flush=True)
    assert np.isfinite(p).all() and dist.max()>.012 and np.linalg.norm(h-hair_rest,axis=1).max()>.009
    assert not pairs,(label,pairs[:8])
    assert np.quantile(stretch,.99)<1.48
set_pose({})
assert np.max(np.abs(points(skin)-rest))<1e-6
# Rotate each pinna alone. Test the entire ear groom against the bone's
# rigid transform so a stuck surface attachment cannot pass by coincidence.
def ear_points(suffix):
    obj=bpy.data.objects['Ear velvet.'+suffix]
    data=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    arr=np.empty((len(data.points),3),np.float32)
    data.attributes['position'].data.foreach_get('vector',arr.ravel())
    return arr.reshape(-1,5,3)
stats['pinnae']={}
ear_rest={s:ear_points(s) for s in ('L','R')}
for side,other,ang in [('L','R',17),('R','L',-17)]:
    b='Ear.'+side
    set_pose({b:((0,0,1),ang)})
    M=np.array(rig.pose.bones[b].matrix @ rig.pose.bones[b].bone.matrix_local.inverted())
    actual=ear_points(side)
    expected=ear_rest[side]@M[:3,:3].T+M[:3,3]
    delta=np.linalg.norm(actual-expected,axis=2)
    moved=np.linalg.norm(actual[:,0]-ear_rest[side][:,0],axis=1)
    fixed=np.max(abs(ear_points(other)-ear_rest[other]))
    err=float(delta[:,0].max()*1000)
    stats['pinnae'][side]={'rotation_deg':ang,'root_max_error_mm':round(err,5),'root_max_travel_mm':round(float(moved.max()*1000),4),'strands':len(actual),'opposite_max_offset_mm':round(float(fixed*1000),5)}
    print('EAR',side,stats['pinnae'][side],flush=True)
    assert np.all(np.isfinite(delta)) and err<.01 and fixed<1e-5 and moved.max()>.002
    set_pose({})
stats['strand_count']=sum(len(o.data.curves) for o in cat.objects if o.type=='CURVES')

stats['rest_restored']=True
(D/'deformation-check.json').write_text(json.dumps(stats,indent=2)+'\n')
print('PASS',stats)
