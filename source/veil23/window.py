"""A soft off-axis rectangular window and cream-coloured bounce for the dining-room reference."""
import bpy
from pathlib import Path
from mathutils import Vector
dest=Path(__file__).resolve().parent
s=bpy.context.scene
o=bpy.data.objects
sk=o['Feline skin']
cam=s.camera
target=Vector((0,-.215,.271))
cam.location=target+Vector((.009,-1.3,-.080))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=.24
s.render.resolution_x=960;s.render.resolution_y=740;s.render.resolution_percentage=100
s.cycles.samples=72;s.cycles.adaptive_min_samples=32;s.cycles.adaptive_threshold=.013;s.cycles.denoising_prefilter='ACCURATE'
s.render.filepath=str(dest/'hallway.png')
s.view_settings.look='AgX - Base Contrast'
s.view_settings.exposure=.225
for name,pos,power,size,col in [('Area',(-.187,-.793,.504),22.7,.66,(.939,.952,1.)),('Area.001',(.431,-.753,.493),11.6,.83,(1.,.91,.72)),('Area.002',(-.504,.065,.884),16.56,.682,(1.,.85,.69))]:
    lamp=o[name];lamp.location=pos;lamp.data.energy=power;lamp.data.size=size;lamp.data.color=col;lamp.rotation_euler=(target-lamp.location).to_track_quat('-Z','Y').to_euler()
o['Studio • shadow floor'].visible_camera=False
o['Ivory card'].data.energy=1.55
world=s.world.node_tree.nodes['Background'];world.inputs[0].default_value=(.63,.56,.397,1.);world.inputs[1].default_value=.405
sk['Convergence']=.13;sk['GazeZ']=.08;sk['GazeX']=.052;sk['Daylight']=.014
sk.data.shape_keys.key_blocks['Relax.L'].value=-.115
sk.data.shape_keys.key_blocks['Relax.R'].value=-.128
sk.update_tag()
# The luminous rectangles only reflect in the glass of the eyes, following the viewing direction.
def fill(name,c,w,h,brightness):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(x*w,0,z*h) for x,z in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],[],[(0,1,2,3)])
    ob=bpy.data.objects.new(name,mesh);s.collection.objects.link(ob)
    ob.location=c;ob.display_type='WIRE'
    ob.visible_camera=False;ob.visible_glossy=True
    ob.visible_diffuse=ob.visible_shadow=ob.visible_transmission=ob.visible_volume_scatter=False
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nt=mat.node_tree;n=nt.nodes.new('ShaderNodeEmission')
    n.inputs[0].default_value=(.79,.863,1.,1.);n.inputs[1].default_value=brightness
    nt.links.new(n.outputs[0],nt.nodes['Material Output'].inputs[0]);ob.data.materials.append(mat)
fill('Upper half of room',(-.055,-1.12,.545),2.72,.975,1.23)
fill('Window transom',(-.215,-.804,.437),.117,.042,71.)
fill('Window at right',(.933,-.877,.425),.486,1.12,3.85)
fill('Window at left',(-.887,-.876,.427),.712,1.18,4.16)
bpy.context.view_layer.update()
s.render.filepath='//window.png'
s.name='Companion | Window light'
bpy.context.preferences.filepaths.save_version=0
s.cycles.device='CPU'
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'companion-window23.blend'),compress=True)
