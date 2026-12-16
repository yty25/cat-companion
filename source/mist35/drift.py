"""Use the existing limbal pigment and incident-light vectors."""
import bpy
for side in 'LR':
    nt=bpy.data.objects['Eye.'+side].data.materials[0].node_tree
    n=nt.nodes
    def make(kind,name,d):
        a=n.new('ShaderNode'+kind);a.name=a.label='Mist | '+name
        a.location=(n['Glass | Rim falloff'].location.x+d[0],n['Glass | Rim falloff'].location.y+d[1])
        return a
    # From the orbital arch across the iris, with the pupil unaffected.
    light=make('MapRange','Sky taper',(-540,-980))
    light.clamp=True;light.interpolation_type='SMOOTHERSTEP'
    for i,v in enumerate((-.39,.151,.48 if side=='L' else .40,.25),1):light.inputs[i].default_value=v
    nt.links.new(n['Glass | Lower edge'].outputs[0],light.inputs[0])
    mix=make('Math','Return',(-338,-983));mix.operation='MULTIPLY_ADD'
    nt.links.new(n['Glass | Dilator'].outputs[0],mix.inputs[0])
    nt.links.new(light.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value=-1.
    atten=make('Math','Soft edge',(-148,-943));atten.operation='MULTIPLY'
    atten.inputs[1].default_value=-1.;nt.links.new(mix.outputs[0],atten.inputs[0])
    shift=make('VectorMath','Refraction',(210,-141));shift.operation='SCALE'
    nt.links.new(n['Glass | Rim falloff'].outputs[0],shift.inputs[0])
    nt.links.new(atten.outputs[0],shift.inputs[3])
    nt.links.new(shift.outputs[0],n['Deep blue grey'].inputs[0])
    n['Glass | Filaments'].inputs[3].default_value=-.27
    n['Glass | Filaments'].inputs[4].default_value=.166
    n['Glaze | Storm grey'].inputs[1].default_value=.849
n=bpy.data.materials['Moist cornea'].node_tree.nodes
n['MULTIPLY'].inputs[1].default_value=(10.2,1.,22.2)
n['MULTIPLY.001'].inputs[1].default_value=.100
n['MULTIPLY.007'].inputs[1].default_value=.0068
n['POWER'].inputs[1].default_value=4.62
n['Glossy BSDF'].inputs['Roughness'].default_value=.068
bpy.context.view_layer.update()
# Wider return of the window below the direct glint.
for key,value in {
  'Pool | Ambient reflectance':(.044,.009),
  'Pool | Side edge':(.083,.441,1.,0.),
  'Pool | Lower edge':(.083,.78,1.,0.),
  'Pool | Window height':(-4.76,-3.21,0.,1.),
  'Pool | Lower offset':(3.54,),
  'Pool | Window width':(-2.75,-1.95,0.,1.),
  'Pool | Side offset':(2.11,),
  'Pool | Right hand fade':(.87,2.25,1.,0.),
  'Pool | Window tilt':(.39,)
}.items():
    for j,val in enumerate(value,1):n[key].inputs[j].default_value=val
n['MULTIPLY.001'].inputs[1].default_value=.095
n['POWER'].inputs[1].default_value=5.07
# Relax the pupil in intermediate light. Day and night extrema stay fixed.
for side in 'LR':
    tr=bpy.data.objects['Eye.'+side].data.materials[0].node_tree;nodes=tr.nodes
    shift=nodes['Signed pupil shift']
    oldLinks=[link.to_socket for link in shift.outputs[0].links]
    def after(kind,name,y):
        n=nodes.new('ShaderNodeMath');n.operation=kind
        n.label=n.name='Mist | '+name;n.location=shift.location.x-210,shift.location.y-y
        return n
    day=nodes['Daylight'].outputs[0]
    square=after('MULTIPLY','Irradiance',405)
    for i in (0,1):tr.links.new(day,square.inputs[i])
    offset=after('MULTIPLY_ADD','Midtones',645)
    tr.links.new(square.outputs[0],offset.inputs[0])
    offset.inputs[1].default_value=.0165
    offset.inputs[2].default_value=-.0165
    apply=after('ADD','Dilation',895)
    tr.links.new(shift.outputs[0],apply.inputs[0]);tr.links.new(offset.outputs[0],apply.inputs[1])
    for target in oldLinks:tr.links.new(apply.outputs[0],target)
    nodes['Pool | Eyelid falloff'].inputs[4].default_value=.568 if side=='L' else .625
    nodes['Skylight | Iris bounce'].inputs[0].default_value=(.032,.042,.056) if side=='L' else (.035,.046,.059)
bpy.context.view_layer.update()
