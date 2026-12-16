"""Modulate scattered light at the pupil with both aperture controls. Preserve room response below the daylight threshold."""
import bpy
m=bpy.data.materials['Moist cornea'].node_tree.nodes
for key,x,y in [('Window width',-2.75,-1.95),('Right hand fade',.87,2.25),('Window height',-4.76,-3.21),('Edge fade',.6,1.76)]:
    node=m['Pool | '+key]
    node.inputs[1].default_value=x*1.28
    node.inputs[2].default_value=y*1.28
m['Pool | Ambient reflectance'].inputs[2].default_value=.0165
for side in 'LR':
    tr=bpy.data.objects['Eye.'+side].data.materials[0].node_tree
    n=tr.nodes
    def ramp(label,source,x,lo,hi):
        a=n.new('ShaderNodeMapRange')
        a.name='Window | '+label;a.label=label
        a.location=(x,-4230.)
        a.interpolation_type='SMOOTHERSTEP'
        a.inputs[1].default_value=lo;a.inputs[2].default_value=hi
        tr.links.new(n[source].outputs[0],a.inputs[0])
        return a
    left=ramp('Open sky','Daylight',-1090,.082,.36)
    right=ramp('Curtain light','Interior light',-890,.485,.006)
    base=n['Pupil return']
    c=base.outputs[0].links[0].to_socket
    def times(a,b,label,x,y):
        p=n.new('ShaderNodeMath')
        p.operation='MULTIPLY';p.location=(x,y);p.name='Window | '+label;p.label=label
        tr.links.new(a.outputs[0],p.inputs[0])
        tr.links.new(b.outputs[0],p.inputs[1])
        return p
    both=times(left,right,'Day response',-651,-4180)
    gate=n.new('ShaderNodeMath');gate.operation='MULTIPLY_ADD'
    gate.name='Window | Shallow return';gate.label='Shallow return';gate.location=(-432,-4160)
    gate.inputs[1].default_value=.0090
    tr.links.new(both.outputs[0],gate.inputs[0])
    tr.links.new(base.outputs[0],gate.inputs[2])
    tr.links.new(gate.outputs[0],c)
    # Keep the previous low-light response. Broaden the lower, translucent rim
    # in the same conditions that brighten the pupil.
    arc=n['Glint | Iris light']
    boost=n.new('ShaderNodeMath')
    boost.name='Window | Arc';boost.operation='MULTIPLY_ADD';boost.location=(-132,-4190)
    boost.inputs[1].default_value=.40 if side=='R' else .34
    boost.inputs[2].default_value=arc.inputs[1].default_value
    tr.links.new(both.outputs[0],boost.inputs[0])
    tr.links.new(boost.outputs[0],arc.inputs[1])
    sky=n['Glint | Sky colour']
    baseSky=sky.inputs[0].default_value[:]
    scale=n.new('ShaderNodeMath')
    scale.name='Window | Sky transmission';scale.operation='MULTIPLY_ADD';scale.location=(107,-4189)
    scale.inputs[1].default_value=.65;scale.inputs[2].default_value=1.
    tr.links.new(both.outputs[0],scale.inputs[0])
    colour=n.new('ShaderNodeVectorMath')
    colour.name='Window | Sky light';colour.operation='SCALE';colour.location=(334,-4140)
    colour.inputs[0].default_value=baseSky
    tr.links.new(scale.outputs[0],colour.inputs['Scale'])
    tr.links.new(colour.outputs[0],sky.inputs[0])
bpy.context.view_layer.update()
