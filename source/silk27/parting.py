"""A warm interior for the neutral Willow cat. Cloth, return and light sources are geometry."""
import os
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
here=Path(__file__).resolve().parent
exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0])
s=bpy.context.scene
cam=s.camera
o=bpy.data.objects
test=os.getenv('TRIAL','1')!='0'
def aim(ob,t):
    ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler()
set_pose({'Neck':((1,0,.15),-5.8),'Ear.R':((.47,1,0),12.6),'Ear.L':((-.72,1,-.05),-8.3)})
pb=rig.pose.bones['Head'];Q=pb.bone.matrix_local.to_quaternion()
pb.rotation_quaternion=Q.inverted()@Quaternion((1,0,0),math.radians(-11.4))@Quaternion((0,1,0),math.radians(-12.8))@Quaternion((0,0,1),math.radians(1.2))@Q
skin['GazeX']=.039;skin['GazeZ']=.04;skin['Daylight']=-.12;skin['Convergence']=.181
for k,p in zip('LR',[-.08,.01]):skin.data.shape_keys.key_blocks['Relax.'+k].value=p
skin.update_tag();bpy.context.view_layer.update()
assert not intersections(points(skin),faces)
sub.show_viewport=True;bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
assert not intersections(points(skin),[tuple(f.vertices) for f in skin.evaluated_get(dg).data.polygons])
s.name='Companion | A rustle of linen'
o['Studio • shadow floor'].visible_camera=True
rig.name=rig.data.name='Pose study | Listening';rig.hide_render=True;rig.show_in_front=False;rig.hide_set(True)
eyes=[Vector(points(o['Eye.'+k]).mean(0))+o['Eye.'+k].location for k in 'RL']
mid=(eyes[0]+eyes[1])/2
target=mid+Vector((.006,.003,-.020))
cam.location=target+Vector((.016,-.99,.235))
aim(cam,target)
cam.data.type='PERSP';cam.data.lens=132.;cam.data.clip_start=.005
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=13.8
cam.data.dof.focus_distance=(cam.location-mid).length-.006
s.render.resolution_x=960;s.render.resolution_y=1120;s.render.resolution_percentage=55 if test else 100
s.cycles.samples=12 if test else 96;s.cycles.adaptive_min_samples=6 if test else 18
s.cycles.adaptive_threshold=.015 if not test else .032
s.cycles.use_denoising=True;s.cycles.denoising_prefilter='ACCURATE'
s.render.use_persistent_data=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.48,.38,.28,1.)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.19
for name,pos,w,size,col in [('Area',(-.38,-.61,.585),8.5,.42,(1.,.75,.445)),('Area.001',(-.016,-.745,.33),2.98,.24,(.895,.956,1.)),('Area.002',(-.159,-.346,.14),1.55,.24,(1.,.51,.18)),('Ivory card',(.006,-.81,.384),.72,.078,(1.,.75,.414))]:
    a=o[name];a.location=pos;a.data.energy=w;a.data.size=size;a.data.color=col;aim(a,mid)
decor=bpy.data.collections.new('Room | amber linen');s.collection.children.link(decor)
def shape(name,v,f,color,rough,texture):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
    ob=bpy.data.objects.new(name,m);decor.objects.link(ob)
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*color,1);mat.use_nodes=True
    tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough
    tex=tree.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=texture;tex.inputs['Detail'].default_value=2
    bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.00019
    tree.links.new(tex.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    ob.data.materials.append(mat)
    return ob
v=[];f=[];N=146;H=32
for j in range(H+1):
    for i in range(N+1):
        u=i/N;t=j/H;ang=math.tau*(u*7.83+.054*math.sin(9*u)+.04*t)
        x=mid.x-.515+.92*u+.007*math.sin(5*t+3*u)
        y=mid.y+.839+.041*math.cos(ang)+.009*math.cos(ang*2+.8)+.005*math.sin(8*t+ang)
        z=.014+.84*t+.011*math.cos(ang+.75)*math.exp(-9*t)
        v.append((x,y,z))
        if i*j:
            k=j*(N+1)+i;f.append([k-N-2,k-N-1,k,k-1])
cloth=shape('Curtain | honey flax',v,f,(.63,.42,.184),.8,520)
for f in cloth.data.polygons:f.use_smooth=True
cloth.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Sheen Weight'].default_value=.28
lin=cloth.data.materials[0].node_tree.nodes.get('Principled BSDF')
lin.inputs['Emission Color'].default_value=(1.,.558,.136,1.)
lin.inputs['Emission Strength'].default_value=.273
edge=o['Area.002'].copy();edge.data=o['Area.002'].data.copy();edge.name='Late sunlight'
decor.objects.link(edge);edge.location=(-.47,.339,.47);edge.data.energy=15.;edge.data.size=.24
aim(edge,(.06,.535,.16));edge.data.color=(1.,.805,.46)
board=shape('Return | warm white',[(mid.x+.038+.090*(z-mid.z)+x,mid.y-.159+y,z) for z in [0.,.75] for y in [0.,.022] for x in [0.,.41]],[(0,1,5,4),(3,2,6,7),(0,4,6,2),(1,3,7,5),(2,3,1,0),(4,5,7,6)],(.176,.161,.136),.61,315)
b=board.modifiers.new('Soft edge','BEVEL');b.width=.0012;b.segments=5
def fill(name,c,w,h,brightness):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(x*w,0,z*h) for x,z in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],[],[(0,1,2,3)])
    ob=bpy.data.objects.new(name,mesh);s.collection.objects.link(ob)
    ob.location=c;ob.display_type='WIRE'
    ob.visible_camera=False;ob.visible_glossy=True
    ob.visible_diffuse=ob.visible_shadow=ob.visible_transmission=ob.visible_volume_scatter=False
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nt=mat.node_tree;n=nt.nodes.new('ShaderNodeEmission')
    n.inputs[0].default_value=(1.,.876,.666,1.);n.inputs[1].default_value=brightness
    nt.links.new(n.outputs[0],nt.nodes['Material Output'].inputs[0]);ob.data.materials.append(mat)
fill('Warm plaster',(-.08,-1.22,.55),2.26,1.21,1.42)
fill('Glazed opening',(-.612,-.977,.52),.41,.73,4.87)
fill('Brass pin light',(-.065,-.942,.422),.075,.038,43.)
bpy.context.view_layer.update()
import runpy
runpy.run_path(str(here/'linenlight.py'))
r=[world_to_camera_view(s,cam,v) for v in eyes]
stats={'eyes':[[round(c.x*960),round((1-c.y)*1120)] for c in r],'lens_mm':132,'skin_self_intersections':[0,0]}
print('LINEN',stats,flush=True)
s.render.filepath='//linen.png'
bpy.context.preferences.filepaths.save_version=0
if test:
 s.render.filepath=str(here/('linen-'+os.getenv('LABEL','pilot')+'.png'));bpy.ops.render.render(write_still=True)
else:
 s.cycles.device='CPU'
 (here/'linen.json').write_text(json.dumps(stats,indent=2)+'\n')
 import runpy
 runpy.run_path(str(here/'diffuse.py'))
 runpy.run_path(str(here/'water.py'))
 bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(here/'companion-linen27.blend'),compress=True)
