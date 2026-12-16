import bpy
O=bpy.data.objects
for side in 'RL':
    tree=O['Eye.'+side].data.materials[0].node_tree
    n=tree.nodes
    # Lower chroma in the fibres only. Preserve the warm return from the room.
    if "Glaze | Storm grey" in n:
        old=n["Glaze | Storm grey"].inputs["Color"].links[0].from_socket
        tree.links.new(old,n["Pool | Depth"].inputs[0])
        n.remove(n["Glaze | Storm grey"])
    old=n['Pool | Depth'].inputs[0].links[0].from_socket
    sat=n.new('ShaderNodeHueSaturation')
    sat.name=sat.label='Glaze | Storm grey'
    sat.location=(n['Pool | Depth'].location.x-192,n['Pool | Depth'].location.y-380)
    sat.inputs['Saturation'].default_value=.74 if 'Curtain | honey flax' not in O else .94
    tree.links.new(old,sat.inputs['Color'])
    tree.links.new(sat.outputs[0],n['Pool | Depth'].inputs[0])
    n['Pool | Ambient gradient'].inputs[3].default_value=.632
    n['Pool | Ambient gradient'].inputs[4].default_value=1.127
    n['Veil colour'].inputs[1].default_value=(.81,.838,.915,1.)
    if 'Ceiling | far lamp' in O:
        n['Pool | Ambient gradient'].inputs[3].default_value=.766
if 'Ceiling | far lamp' in O:
    f=bpy.data.materials['Moist cornea'].node_tree.nodes
    f['Pool | Ambient reflectance'].inputs[2].default_value=.0049
    f['MULTIPLY.001'].inputs[1].default_value*=.54
bpy.context.view_layer.update()
