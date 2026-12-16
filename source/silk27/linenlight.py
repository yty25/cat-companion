import bpy
o=bpy.data.objects
sk=o['Feline skin']
sk['Daylight']=.078
sk['Dusk']=.94
for nm,col in [('Area',(1.,.662,.347)),('Area.001',(1.,.824,.59)),('Area.002',(1.,.52,.221))]:
    o[nm].data.color=col
for p in bpy.data.collections['Window reflections • glossy only'].objects:
    if p.name.startswith('Window'):
        p.delta_location=(.115,.0,.107)
    if p.name.startswith('Reading lamp'):
        p.delta_location=(.05,0,.13)
o['Warm plaster'].data.materials[0].node_tree.nodes['Emission'].inputs[1].default_value=1.06
o['Brass pin light'].location.z+=.055
o['Brass pin light'].location.x+=.044
o['Brass pin light'].scale.x=.55
o['Brass pin light'].scale.z=.88
sk.update_tag()
bpy.context.view_layer.update()
