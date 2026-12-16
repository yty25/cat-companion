"""A second, nearer shade plane in the reflected ray path. No image overlays or per-eye painted highlights."""
import bpy
def build(tr):
    n=tr.nodes
    def add(kind,name,x,y,op=None):
        a=n.new('ShaderNode'+kind)
        a.name='Glint | '+name;a.label=name;a.location=(x,y)
        if op:a.operation=op
        return a
    def wire(a,*ins):
        for s,v in zip(a.inputs,ins):
            if v is None:continue
            if hasattr(v,'is_output'):tr.links.new(v,s)
            else:s.default_value=v
        return a.outputs[0]
    def math(name,x,y,op,*ins):return wire(add('Math',name,x,y,op),*ins)
    def ramp(name,x,y,*ins):
        a=add('MapRange',name,x,y);a.interpolation_type='SMOOTHERSTEP'
        return wire(a,*ins)
    return add,wire,math,ramp
t=bpy.data.materials['Moist cornea'].node_tree;n=t.nodes
add,wire,math,ramp=build(t)
# A soft, sloped curtain edge at y = -0.516 m. Intersect the reflected ray
# with this plane before it reaches the opening. Both eyes use the same plane.
origin=wire(add('SeparateXYZ','Surface',-950,-2100),n['Tear film'].outputs['Position'])
axes=n['Glint | Surface'].outputs;direction=n['World axes'].outputs
dy=math('Shade plane',-730,-2110,'SUBTRACT',-.516,axes[1])
distance=math('Travel',-535,-2110,'DIVIDE',dy,direction[1])
u=math('Crossing',-335,-2130,'MULTIPLY_ADD',distance,direction[0],origin)
v=math('Height',-335,-2340,'MULTIPLY_ADD',distance,direction[2],axes[2])
jamb=math('Fold',-125,-2180,'MULTIPLY_ADD',v,.158,u)
light=ramp('Penumbra',72,-2180,jamb,-.046,-.021,.22,1.)
valid=math('Forward rays',75,-2460,'GREATER_THAN',distance,0.)
weight=math('Transmission',280,-2180,'MULTIPLY',light,valid)
key=math('Curtain',480,-2180,'MULTIPLY',weight,n['Pool | Depth of field'].outputs[0])
t.links.new(key,n['ADD.003'].inputs[0])
n['MULTIPLY'].inputs[1].default_value=(8.66,1.,24.5)
n['MULTIPLY.001'].inputs[1].default_value=.136
n['Pool | Mullion centre'].inputs[1].default_value=.38
n['Pool | Mullion reflection'].inputs[2].default_value=.155
n['Pool | Mullion reflection'].inputs[3].default_value=.285
n['Pool | Ambient reflectance'].inputs[1].default_value=.009
n['Pool | Ambient reflectance'].inputs[2].default_value=.004
n['Pool | Angled glass'].inputs[3].default_value=.50
n['POWER'].inputs[1].default_value=5.68
for side in 'LR':
    t=bpy.data.objects['Eye.'+side].data.materials[0].node_tree;n=t.nodes
    add,wire,math,ramp=build(t)
    # Use the warped pigment coordinates for the band so it dilates with the pupil.
    radius=n['Radius on iris'].outputs['Value']
    rad=math('Broken border',-940,-2660,'MULTIPLY_ADD',n['Glass | Filaments'].outputs[0],.067,radius)
    inner=ramp('Stromal depth',-736,-2660,rad,.299,.37,.54,.99)
    outer=ramp('Limbus',-736,-2970,rad,.327,.401,1.,0.)
    edge=ramp('Collarette',-736,-3280,rad,.281,.335,0.,1.)
    arc=math('Transmitted band',-510,-2920,'MULTIPLY',edge,outer)
    tilt=math('Lid angle',-748,-3590,'MULTIPLY_ADD',n['Pool | Toward temple'].outputs[0],-.14,n['Pool | Pigment plane'].outputs[1])
    lower=ramp('Open sky',-514,-3340,tilt,-.29,.011,1.,0.)
    crescent=math('Lower arc',-283,-2990,'MULTIPLY',arc,lower)
    gain=math('Iris light',-65,-2910,'MULTIPLY_ADD',crescent,.33,inner)
    factor=math('Fibre contrast',145,-2870,'MULTIPLY',n['Mist | Soft edge'].outputs[0],gain)
    t.links.new(factor,n['Mist | Refraction'].inputs['Scale'])
    # Scattering in the shallow layer over the stroma. Keep the pupil centre clear.
    diffuse=ramp('Room light',-248,-3650,n['Interior light'].outputs[0],.032,.31,1.,.095)
    adaptive=ramp('Day response',-248,-3960,n['Daylight'].outputs[0],-.34,.11,0.,1.)
    fill=math('Aperture',-23,-3650,'MULTIPLY',diffuse,adaptive)
    fibres=math('Fleck',-48,-3370,'MULTIPLY',n['Dew • Sector transmission'].outputs[0],crescent)
    strength=math('Shallow scatter',197,-3430,'MULTIPLY',fill,fibres)
    scatter=wire(add('VectorMath','Sky colour',413,-3410,'SCALE'),(.039,.049,.058) if side=='R' else (.021,.026,.033),None,None,strength)
    combined=wire(add('VectorMath','Stroma',627,-3260,'ADD'),n['Mist | Refraction'].outputs[0],scatter)
    t.links.new(combined,n['Deep blue grey'].inputs[0])
    n['Dew • Iris sectors'].inputs['W'].default_value=2.581 if side=='R' else 3.866
    n['Glaze | Storm grey'].inputs[1].default_value=.794
    n['Pupil return'].inputs[2].default_value=.0109
bpy.context.view_layer.update()
