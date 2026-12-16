"""Validate the saved window study independently, including the four glossy-only emitters."""
import bpy
from mathutils import Vector
s=bpy.context.scene
sk=bpy.data.objects['Feline skin']
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(960,740,100)
assert s.camera.data.type=='ORTHO' and abs(s.camera.data.ortho_scale-.24)<1.e-5
for k in ['Upper half of room','Window transom','Window at right','Window at left']:
 o=bpy.data.objects[k]
 assert o.visible_glossy and not any((o.visible_camera,o.visible_volume_scatter,o.visible_diffuse,o.visible_transmission,o.visible_shadow))
 assert any(n.type=='EMISSION' and n.inputs[1].default_value>0 for n in o.data.materials[0].node_tree.nodes)
for k,v in [('Convergence',.13),('GazeZ',.08),('GazeX',.052),('Daylight',.014)]:assert abs(sk[k]-v)<1.e-5
for name,v in [('Relax.L',-.115),('Relax.R',-.128)]:assert abs(sk.data.shape_keys.key_blocks[name].value-v)<1.e-5
for side in ('L','R'):
 m=bpy.data.materials['Iris from portrait '+side]
 assert m.node_tree.nodes['Image Texture'].image.packed_file
assert len(bpy.data.materials['Moist cornea'].node_tree.animation_data.drivers)==12
assert len(bpy.data.objects['Combed undercoat and guard hairs'].data.curves)==509091
print('WINDOW CHECK',s.name,'4 emitters, matched settings and packed irises.')
