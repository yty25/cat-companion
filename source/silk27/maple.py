"""A second interior. All distance inputs in metres. No backplate or camera projection."""
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
import os
here=Path(__file__).resolve().parent
exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0])
s=bpy.context.scene;c=s.camera;o=bpy.data.objects
final=os.getenv('MAPLE')=='1'
az=-32.;el=39.;up=37.
rot=lambda axis,a:Quaternion(axis,math.radians(a))
X,Y,Z=(1.,0,0),(0,1.,0),(0,0,1.)
pan=rot(Z,az);angle=pan@rot(X,-el)
set_pose({'Neck':((1,0,.41),-19.4),'Ear.R':((.52,1,.07),10.),'Ear.L':((-.6,1,0),-8.4)})
head=rig.pose.bones['Head'];neck=rig.pose.bones['Neck']
N=neck.bone.matrix_local.to_quaternion();H=head.bone.matrix_local.to_quaternion()
head.rotation_quaternion=H.inverted()@(N@neck.rotation_quaternion@N.inverted()).inverted()@pan@rot(X,-up)@rot(Y,16.)@H
skin['Daylight']=.345;skin['Dusk']=.36
skin['GazeX']=.033;skin['GazeZ']=.037;skin['Convergence']=.23
for side,r in zip('LR',(.421,.474)):skin.data.shape_keys.key_blocks['Relax.'+side].value=r
skin.update_tag();bpy.context.view_layer.update()
bad=intersections(points(skin),faces)
sub.show_viewport=True
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
sm=intersections(points(skin),[tuple(f.vertices) for f in skin.evaluated_get(dg).data.polygons])
print('PANEL POSE',len(bad),len(sm),flush=True)
assert not bad and not sm
eyes=[Vector(points(o['Eye.'+side]).mean(0))+o['Eye.'+side].location for side in 'RL']
mid=(eyes[0]+eyes[1])*.5
def film(x,y,z):return mid+angle@Vector((x,y,z))
def plan(x,y,z):return mid+pan@Vector((x,y,z))
target=film(.012,0,-.055)
c.location=target+angle@Vector((0,-1.08,0))
def aim(obj,p):obj.rotation_euler=(Vector(p)-obj.location).to_track_quat('-Z','Y').to_euler()
aim(c,target)
c.data.type='PERSP';c.data.lens=117.;c.data.clip_start=.006
c.data.dof.use_dof=True;c.data.dof.focus_distance=(mid-c.location).length-.008
c.data.dof.aperture_fstop=21.;c.data.dof.aperture_blades=8
o['Studio • shadow floor'].hide_render=True
room=bpy.data.collections.new('Alcove | maple & ochre');s.collection.children.link(room)
def own(obj):
    for g in list(obj.users_collection):g.objects.unlink(obj)
    room.objects.link(obj)
def paint(label,col,rough=.65,noise=.0):
    m=bpy.data.materials.new(label);m.use_nodes=True
    tree=m.node_tree;bs=tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*col,1.)
    bs.inputs['Roughness'].default_value=rough
    if noise:
        n=tree.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value=noise;n.inputs['Detail'].default_value=3.8
        coord=tree.nodes.new('ShaderNodeTexCoord')
        tree.links.new(coord.outputs['Object'],n.inputs[0])
        bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00032;bump.inputs['Strength'].default_value=.23
        tree.links.new(n.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m
def trim(obj,material,name,bevel=0.):
    own(obj);obj.name=name;obj.data.materials.append(material)
    if bevel:
        b=obj.modifiers.new('Soft bevel','BEVEL');b.width=bevel;b.segments=6
        b.harden_normals=True
        obj.modifiers.new('Weighted finish','WEIGHTED_NORMAL')
    return obj
def box(name,center,size,mat,b=.002):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    obj=bpy.context.object;obj.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    obj.rotation_euler=pan.to_euler()
    return trim(obj,mat,name,b)
def tube(name,A,B,r0,r1,mat,b=.002):
    bpy.ops.mesh.primitive_cone_add(vertices=96,radius1=r0,radius2=r1,depth=(B-A).length,location=(A+B)*.5)
    ob=bpy.context.object;ob.rotation_euler=(B-A).to_track_quat('Z','Y').to_euler()
    for face in ob.data.polygons:face.use_smooth=len(face.vertices)==4
    return trim(ob,mat,name,b)
panel=paint('Parchment lacquer',(.327,.235,.153),.67,310.)
edge=paint('Inner reveal',(.173,.129,.104),.59,222.)
ash=paint('Beech',(.327,.176,.073),.51,344.)
amber=paint('Boucle | saffron',(.325,.080,.010),.84,292.)
bs=amber.node_tree.nodes['Principled BSDF'];bs.inputs['Sheen Weight'].default_value=.195
bs.inputs['Sheen Tint'].default_value=(.827,.473,.085,1.)
nt=amber.node_tree
n=next(a for a in nt.nodes if a.type=='TEX_NOISE')
bump=next(a for a in nt.nodes if a.type=='BUMP')
bump.inputs['Strength'].default_value=.92;bump.inputs['Distance'].default_value=.0026
yarn=nt.nodes.new('ShaderNodeValToRGB')
for e,p,col in zip(yarn.color_ramp.elements,[.37,.63],[(.125,.030,.002,1.),(.438,.127,.010,1.)]):e.position=p;e.color=col
nt.links.new(n.outputs[0],yarn.inputs[0]);nt.links.new(yarn.outputs[0],bs.inputs['Base Color'])
wall=box('Door | interior',plan(-.226,-.143,.014),(.382,.031,.86),panel,.0029)
box('Door | trim',plan(-.107,-.161,.014),(.073,.014,.86),edge,.0022)
wood=paint('Brushed oak',(.154,.115,.086),.64,485.)
t=wood.node_tree;L=t.links.new;make=t.nodes.new
coord=make('ShaderNodeTexCoord')
vec=make('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(9.,.69,1.)
L(coord.outputs['Object'],vec.inputs[0])
grain=make('ShaderNodeTexNoise')
grain.inputs['Scale'].default_value=6.9;grain.inputs['Detail'].default_value=5.2;grain.inputs['Distortion'].default_value=1.6
L(vec.outputs[0],grain.inputs[0])
r=make('ShaderNodeValToRGB')
for e,p,col in zip(r.color_ramp.elements,[.278,.712],[(.075,.061,.053,1),(.161,.137,.105,1)]):e.position=p;e.color=col
L(grain.outputs['Fac'],r.inputs[0]);L(r.outputs[0],t.nodes['Principled BSDF'].inputs[0])
floor=box('Oak floor',plan(.0,0.,-mid.z-.0253),(4.,5.,.05),wood,.001)
sx,sy=.256,-.031
tube('Stool | round cushion',plan(sx,sy,.027),plan(sx,sy,.106),.160,.167,amber,.025)
tube('Stool | seat',plan(sx,sy,.01),plan(sx,sy,.04),.142,.147,ash,.011)
for i in range(4):
    a=math.radians(219.+90*i)
    pos=lambda r,z:plan(sx+r*math.cos(a),sy+r*math.sin(a),z)
    tube('Stool | leg '+str(i+1),pos(.184,-mid.z),pos(.118,.021),.014,.020,ash,.002)
for name,offset,w,diam,col in [('Area',(-.31,-.58,.285),16.8,.491,(1.,.983,.963)),('Area.001',(.27,-.67,-.169),6.5,.568,(.732,.902,1.)),('Area.002',(.392,.127,.346),14.1,.30,(1.,.653,.285)),('Ivory card',(.03,-.735,.03),1.,.19,(1.,.893,.649))]:
    a=o[name];a.location=film(*offset);a.data.energy=w;a.data.size=diam;a.data.color=col;aim(a,mid)
light=bpy.data.lights.new('Kitchen | skylight','AREA');light.energy=7.2;light.color=(1.,.864,.727);light.size=.48
top=bpy.data.objects.new(light.name,light);room.objects.link(top)
top.location=plan(.358,-.251,.716);aim(top,plan(.09,.085,-mid.z));top.visible_glossy=False

for p in bpy.data.collections['Window reflections • glossy only'].objects:
    drift=Vector((.124,0,.164)) if p.name.startswith('Window') else Vector((-.05,0,.06))
    p.location=mid+angle@(p.location-Vector((0,-.23,.274))+drift)
    p.rotation_euler=(angle@p.rotation_euler.to_quaternion()).to_euler()
t=bpy.data.materials['Moist cornea'].node_tree
t.nodes['MULTIPLY.001'].inputs[1].default_value=.658;t.nodes['MULTIPLY.004'].inputs[1].default_value=.175
bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.554,.444,.334,1.);bg.inputs[1].default_value=.225
s.render.resolution_x=1000;s.render.resolution_y=1250;s.render.resolution_percentage=100 if final else 48
s.cycles.samples=92 if final else 14;s.cycles.adaptive_min_samples=18 if final else 7
s.cycles.denoising_prefilter='ACCURATE'
s.render.filepath='//maple.png'
rig.name=rig.data.name='Pose study | A sound';rig.hide_render=True;rig.show_in_front=False;rig.hide_set(True)
s.name='Companion | A sound at the door';bpy.context.view_layer.update()
xy=[world_to_camera_view(s,c,v) for v in eyes]
record={'eyes':[[round(v.x*1000),round((1.-v.y)*1250)] for v in xy],'lens_mm':c.data.lens,'skin_self_intersections':[0,0]}
print('MAPLE',record,flush=True)
if final:
    s.cycles.device='CPU'
    (here/'maple.json').write_text(json.dumps(record,indent=2)+'\n')
    bpy.context.preferences.filepaths.save_version=0
    import runpy
    runpy.run_path(str(here/'diffuse.py'))
    runpy.run_path(str(here/'water.py'))
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(here/'companion-maple27.blend'),compress=True)
else:
    s.render.filepath=str(here/(os.getenv('PILOT','first-maple')+'.png'))
    bpy.ops.render.render(write_still=True)
