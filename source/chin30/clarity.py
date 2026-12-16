"""Softer superior iris shadow and a deeper, less milky pupil under diffuse illumination."""
import bpy
for side in 'LR':
    n=bpy.data.objects['Eye.'+side].data.materials[0].node_tree.nodes
    n['Pupil return'].inputs[2].default_value=.0064 if side=='L' else .0058
    n['Pupil return'].inputs[1].default_value=.007
    n['Dew • Peripheral bounce'].inputs[4].default_value=1.275
    n['Pool | Eyelid falloff'].inputs[4].default_value=.307
    n['Pool | Eyelid falloff'].inputs[2].default_value=.663
    n['Pool | Collarette'].inputs[3].default_value=.79
    n['Pool | Collarette'].inputs[4].default_value=.966
    n['Glaze | Storm grey'].inputs['Saturation'].default_value=.852
    n['Veil colour'].inputs[1].default_value=(.685,.72,.88,1.)
n=bpy.data.materials['Moist cornea'].node_tree.nodes
n['Pool | Ambient reflectance'].inputs[1].default_value=.016
n['Pool | Ambient reflectance'].inputs[2].default_value=.0014
n['Glossy BSDF'].inputs[0].default_value=(.39,.448,.554,1.)
bpy.context.view_layer.update()
