"""Move the five panes together in world space. Preserve the three lamps, environment and eye controls."""
import bpy
m=bpy.data.materials['Moist cornea'].node_tree.nodes
collection=bpy.data.collections['Window reflections • glossy only']
panes=[o for o in collection.objects if o.name.startswith('Window •')]
positions={o.name:o.location.copy() for o in panes}
assert len(panes)==5
def adjust(x,z,width,height,energy,edge0,edge1,floor,fold=.158):
    for o in panes:
        o.location=positions[o.name].copy()
        o.location.x+=x
        o.location.z+=z
    m['MULTIPLY'].inputs[1].default_value=(width,1.,height)
    m['MULTIPLY.001'].inputs[1].default_value=energy
    m['Glint | Fold'].inputs[1].default_value=fold
    penumbra=m['Glint | Penumbra']
    penumbra.inputs[1].default_value=edge0
    penumbra.inputs[2].default_value=edge1
    penumbra.inputs[3].default_value=floor
    bpy.context.view_layer.update()

m['Glint | Shade plane'].inputs[0].default_value=-.356
adjust(.039,-.135,7.5,18.64,.105,.053,.035,.151)
