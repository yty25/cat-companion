"""Sample head / neck motion paths on a freshly opened neutral cat master.
Run with Blender -b --disable-autoexec MASTER.blend -t 2 --python-exit-code 1
-P arc23.py -- --tag study --steps 10. No renders, saved rigs or weight edits.
"""
from pathlib import Path
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
import argparse, hashlib, json, math, re, struct, sys
import bpy
import numpy as np

assert bpy.app.background, 'Use a fresh headless Blender process.'
master=Path(bpy.data.filepath).resolve()
sha=hashlib.sha256(master.read_bytes()).hexdigest()
here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--steps',type=int,default=10,help='Number of intervals per arc, even, at least 4.')
parser.add_argument('--tag',default=master.stem+'-'+sha[:8])
opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
assert re.fullmatch('[a-zA-Z0-9_-]+',opts.tag) and opts.steps>=4 and opts.steps%2==0
out=here/('motion-'+opts.tag+'.json')
if out.exists():
    out=here/('motion-'+opts.tag+'-'+sha[:10]+'.json')
    i=1
    while out.exists():
        out=here/('motion-'+opts.tag+'-'+sha[:10]+'-'+str(i)+'.json')
        i+=1
bpy.context.scene.cycles.device='CPU'
skin=bpy.data.objects['Feline skin']
objects=[skin]
assert not any(m.type=='ARMATURE' for m in skin.modifiers), 'Use the unposed master, before attaching another rig.'

def weight_hash():
    h=hashlib.sha256()
    for g in skin.vertex_groups:
        h.update(g.name.encode())
    for v in skin.data.vertices:
        assert len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1.)<.002
        for g in v.groups:h.update(struct.pack('<IIf',v.index,g.group,g.weight))
    return h.hexdigest()

original_weights=weight_hash()
# Same rest bones and dual-quaternion modifier as the previous 28-pose test.
# Only the skin cage is evaluated. The original master remains untouched.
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

keys=skin.data.shape_keys.key_blocks
assert len(keys)>=3 and sub.levels>=1
# In the rest view forward is -Y. +Z yaw turns to the cat's left, +X pitch lowers the nose.
# Entries are head yaw, pitch, roll, neck yaw, pitch, Relax.L and Relax.R at t=1.
targets={
    'left': (22.,0.,0.,12.,0.,.11,.08),
    'right':(-22.,0.,0.,-12.,0.,.08,.11),
    'up':   (0.,-16.,0.,0.,-8.,-.11,-.09),
    'down': (0.,18.,0.,0.,7.,.41,.38),
    'left_up': (18.,-13.,8.,9.,-6.,-.03,.02),
    'right_up':(-18.,-13.,-8.,-9.,-6.,.02,-.03),
    'left_down':(19.,14.,-9.,10.,6.,.52,.35),
    'right_down':(-19.,14.,9.,-10.,6.,.35,.52),
}
field_names=['head_yaw','head_pitch','head_roll','neck_yaw','neck_pitch','Relax.L','Relax.R']
def curve(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)
def controls(target,t):
    h=curve(t/.94)
    n=curve((t-.105)/.895)
    # Smooth half-lid excursion near the middle with a deeper closure on down looks.
    blink=math.sin(math.pi*t)**8
    peak=.975 if target[1]>0. else (.56 if target[1]<0. else .77)
    lids=[v*curve(t)*(1.-blink)+blink*(peak if j==0 else .954*peak) for j,v in enumerate(target[5:])]
    return [h*v for v in target[:3]]+[n*v for v in target[3:5]]+lids
def pose(params):
    for key,v in zip(['Relax.L','Relax.R'],params[5:]):
        keys[key].value=float(v)
        assert abs(keys[key].value-v)<1.e-5
    for name,(yaw,pitch,roll) in [('Head',params[:3]),('Neck',params[3:5]+[0.])]:
        b=rig.pose.bones[name]
        q=b.bone.matrix_local.to_quaternion()
        Q=Quaternion((0,0,1),math.radians(yaw))@Quaternion((1,0,0),math.radians(pitch))@Quaternion((0,1,0),math.radians(roll))
        b.rotation_quaternion=q.inverted()@Q@q
    bpy.context.view_layer.update()
def smooth_points():
    sub.show_viewport=True
    bpy.context.view_layer.update()
    return points(skin)
set_pose({})
zero=[0.]*7
pose(zero)
rest=points(skin)
fine_rest=smooth_points()
smooth_mesh=skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
fine_faces=[tuple(f.vertices) for f in smooth_mesh.polygons]
assert len(fine_rest)>len(rest)
def edge_len(p):
    return np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)
base_length=edge_len(rest)
assert np.all(base_length>0.)
mx,my,mz=((rest[edges[:,0]]+rest[edges[:,1]])*50.).T
neck=(abs(mx)>1.)&(my>-20.6)&(my<-7.)&(mz>15.4)
lidvertex=np.zeros(len(rest),bool)
for key in ('Relax.L','Relax.R'):
    v=np.empty_like(rest)
    keys[key].data.foreach_get('co',v.ravel())
    lidvertex |= np.linalg.norm(v-rest,axis=1)>1.e-6
lids=lidvertex[edges].any(axis=1)
assert np.any(neck) and np.any(lids)
regions={'skin':np.arange(len(edges)),'neck':np.flatnonzero(neck),'lid':np.flatnonzero(lids)}
def strain(q):
    lengths=edge_len(q)
    ratios=lengths/base_length
    result={}
    for name,idx in regions.items():
        rr=ratios[idx]
        row=dict(p99=float(np.quantile(rr,.99)))
        for tag,k in [('max',idx[np.argmax(rr)]),('min',idx[np.argmin(rr)])]:
            row[tag]=dict(ratio=float(ratios[k]),edge=int(k),vertices=edges[k].tolist(),
                    midpoint_mm=(1000.*rest[edges[k]].mean(axis=0)).round(3).tolist(),
                    rest_mm=float(base_length[k]*1000.),posed_mm=float(lengths[k]*1000.))
        result[name]=row
    return result
def failures(p,ref,polys):
    pairs=intersections(p,polys)
    if not pairs:return dict(count=0)
    found=[]
    for a,b in pairs:
        verts=sorted(set(polys[a]+polys[b]))
        found.append(dict(faces=[int(a),int(b)],vertices=verts,
                   rest_mm=(1000.*ref[verts].mean(axis=0)).round(3).tolist(),
                   posed_mm=(1000.*p[verts].mean(axis=0)).round(3).tolist()))
    return dict(count=len(pairs),pairs=found)
def assess(t,params,cage,fine):
    assert np.isfinite(cage).all() and np.isfinite(fine).all()
    assert cage.shape==rest.shape and fine.shape==fine_rest.shape
    return dict(t=round(t,8),controls={n:round(float(v),6) for n,v in zip(field_names,params)},
                strain=strain(cage),cage=failures(cage,rest,faces),subdivided=failures(fine,fine_rest,fine_faces))
def sample(t,target):
    sub.show_viewport=False
    params=controls(target,t)
    pose(params)
    cage=points(skin)
    fine=smooth_points()
    return assess(t,params,cage,fine)
def collision(row):
    return row['cage']['count']+row['subdivided']['count']>0
def highlights(rows):
    result={}
    for zone in regions:
        result[zone]={}
        for tag,fn in [('max',max),('min',min)]:
            r=fn(rows,key=lambda row:row['strain'][zone][tag]['ratio'])
            result[zone][tag]=dict(t=r['t'],controls=r['controls'],**r['strain'][zone][tag])
    return result
neutral=assess(0.,zero,rest,fine_rest)
results={}
print('MASTER',master.name,'cage',len(rest),'smooth',len(fine_rest),'eyelid edges',int(lids.sum()),flush=True)
for name,target in targets.items():
    rows=[neutral]
    for k in range(1,opts.steps+1):
        row=sample(k/opts.steps,target)
        rows.append(row)
        if collision(row):print('COLLISION',name,row['t'],row['cage']['count'],row['subdivided']['count'],flush=True)
    # Refine brackets at the entry to and exit from a detected overlap.
    refined=[]
    for a,b in zip(rows,rows[1:]):
        if collision(a)==collision(b):continue
        for _ in range(3):
            mid=sample(.5*(a['t']+b['t']),target)
            refined.append(mid)
            if collision(mid)==collision(a):a=mid
            else:b=mid
    rows=sorted(rows+refined,key=lambda r:r['t'])
    bad=[r['t'] for r in rows if collision(r)]
    peaks=highlights(rows)
    results[name]=dict(target=dict(zip(field_names,target)),sample_count=len(rows),failed_t=bad,
                       first_failure=bad[0] if bad else None,extremes=peaks,samples=rows)
    print('ARC',name,'samples',len(rows),'failed',bad,'peak neck/lid',
          round(peaks['neck']['max']['ratio'],4),round(peaks['lid']['max']['ratio'],4),flush=True)
sub.show_viewport=False
pose(zero)
recovery=float(np.max(abs(points(skin)-rest)))
fine_recovery=float(np.max(abs(smooth_points()-fine_rest)))
assert max(recovery,fine_recovery)<1.e-6
assert weight_hash()==original_weights and hashlib.sha256(master.read_bytes()).hexdigest()==sha
all_rows=[neutral]+[r for rinfo in results.values() for r in rinfo['samples'][1:]]
summary=dict(paths=len(results),unique_evaluations=len(all_rows),base_failures=sum(bool(r['cage']['count']) for r in all_rows),
             subdivided_failures=sum(bool(r['subdivided']['count']) for r in all_rows),
             total_failed_samples=sum(collision(r) for r in all_rows),
             max_skin_p99=max(r['strain']['skin']['p99'] for r in all_rows),
             peak_edge_ratios={n:max(r['strain'][n]['max']['ratio'] for r in all_rows) for n in regions},
             min_edge_ratios={n:min(r['strain'][n]['min']['ratio'] for r in all_rows) for n in regions},
             neutral_return_max_error_m=dict(cage=recovery,subdivision=fine_recovery))
report=dict(master=master.name,sha256=sha,blender=bpy.app.version_string,weight_sha256=original_weights,
            scope='Discrete path samples of Feline skin only. No guarantee between samples or for hair, eyeballs, other meshes, or other paths. Overlap pairs exclude faces sharing a vertex. Pair locations are the mean of involved vertices, not exact contact coordinates.',
            controls='Head and neck degrees in rest axes Z yaw, X pitch, Y roll; + yaw turns towards +X (cat left), + pitch looks down. Neck lags head. A brief partial lid closure peaks at mid-motion. Relax values are shape key factors.',
            regions='Cage edges. Neck uses rest midpoint cm |x|>1, -20.6<y<-7, z>15.4. Lid includes edges touching a vertex displaced by either Relax key. Ratios are posed/rest lengths.',
            cage_vertices=len(rest),subdivision_vertices=len(fine_rest),base_intervals=opts.steps,
            edges_by_region={n:len(i) for n,i in regions.items()},summary=summary,paths=results)
with out.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2,allow_nan=False)
print('REPORT',out,summary,flush=True)
