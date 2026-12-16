"""Additional photographic test. Render only, leave the inspection camera in the file unchanged."""
import bpy, os
from mathutils import Vector
from pathlib import Path
here=Path(__file__).resolve().parent
exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0])
set_pose({'Neck':((1,0,0),-6),'Ear.R':((.51,1,0),11.5),'Ear.L':((-.53,1,0),-5.)})
pb=rig.pose.bones['Head'];Q=pb.bone.matrix_local.to_quaternion()
pb.rotation_quaternion=Q.inverted() @ Quaternion((1,0,0),math.radians(-6.2)) @ Quaternion((0,1,0),math.radians(-13.)) @ Quaternion((0,0,1),math.radians(3.)) @ Q
skin['Daylight']=.24;skin['Dusk']=.24
keys=skin.data.shape_keys.key_blocks
keys['Relax.L'].value=.18
keys['Relax.R'].value=.135
skin.update_tag()
sub.show_viewport=True
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
evaluated=skin.evaluated_get(dg).data
assert not intersections(points(skin),[tuple(f.vertices) for f in evaluated.polygons])
s=bpy.context.scene
cam=s.camera
light=bpy.data.objects
def point(o,t):
 o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
target=(.006,-.214,.250)
cam.location=(.117,-1.109,.406)
point(cam,target)
cam.data.type='PERSP';cam.data.lens=124
cam.data.dof.use_dof=True
cam.data.dof.focus_distance=(cam.location-Vector((.008,-.240,.294))).length
cam.data.dof.aperture_fstop=12.0
cam.data.dof.aperture_blades=9
for name,pos,energy,power,color in [('Area',(-.47,-.54,.649),19.4,.49,(1.,.935,.83)),('Area.001',(.48,-.74,.45),4.1,.59,(.72,.86,1.)),('Area.002',(.32,-.024,.547),12.9,.345,(1.,.788,.562))]:
 o=light[name];o.location=pos;o.data.energy=energy;o.data.size=power;o.data.color=color;point(o,target)
light['Ivory card'].data.energy=1.12
light['Studio • shadow floor'].visible_camera=False
world=s.world.node_tree
back=world.nodes.get('Background')
back.inputs[1].default_value=.185
# A diffuse painted wall lit from the left with an out-of-focus window frame.
bpy.ops.mesh.primitive_plane_add(size=4,location=(-.26,.66,.26),rotation=(1.570796,0,0))
wall=bpy.context.object
m=bpy.data.materials.new('Umber backdrop');m.use_nodes=True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.136,.137,.126,1.)
wall.data.materials.append(m)
for x,z,w,h,col in [(-.61,.6,.072,1.8,(.119,.101,.089)),(.116,.44,.037,1.74,(.38,.328,.276)),(-.78,.6,.16,1.8,(.326,.239,.188))]:
 bpy.ops.mesh.primitive_cube_add(size=1.,location=(x,.512,z));o=bpy.context.object;o.dimensions=(w,.087,h)
 a=m.copy();a.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*col,1.);o.data.materials.append(a)
s.render.resolution_x=680;s.render.resolution_y=850
s.cycles.samples=8
s.render.filepath=str(Path(__file__).resolve().parent/'trials'/'light.png')
if 'PORTRAIT' in os.environ:
 s.cycles.samples=72
 s.render.resolution_x=1080;s.render.resolution_y=1350
 s.render.filepath=str(Path(__file__).resolve().parent/'portrait.png')
s.render.resolution_percentage=100
bpy.ops.render.render(write_still=True)
