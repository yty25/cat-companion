"""Glass 33. Corneal highlight falloff and iris fibres follow the eye in UV space."""
import bpy
def node(tr,kind,name,x,y):
    n=tr.nodes.new('ShaderNode'+kind);n.name=n.label='Glass | '+name;n.location=(x,y)
    return n
def put(tr,v,z):
    if isinstance(v,bpy.types.NodeSocket):tr.links.new(v,z)
    else:z.default_value=v
def op(tr,kind,name,x,y,*args):
    c=node(tr,'Math',name,x,y);c.operation=kind
    for i,v in enumerate(args):put(tr,v,c.inputs[i])
    return c.outputs[0]
def mask(tr,name,x,y,src,l,h,a,b):
    c=node(tr,'MapRange',name,x,y);c.clamp=True;c.interpolation_type='SMOOTHERSTEP'
    for i,v in enumerate((src,l,h,a,b)):put(tr,v,c.inputs[i])
    return c.outputs[0]
for side in 'LR':
    tr=bpy.data.objects['Eye.'+side].data.materials[0].node_tree
    n=tr.nodes
    x,y=n['Skylight | Transmission'].location
    x-=1290;y-=970
    # Longer upper shadow below the outer canthus. Rotate the shadow into each socket.
    flip=n['Pool | Toward temple'].inputs[1].default_value
    radius=n['Radius on iris'].outputs[1]
    inside=mask(tr,'Dilator',x,y,radius,.183,.307,0.,1.)
    outer=mask(tr,'Rim',x,y-300,radius,.312,.412,0.,1.)
    iris=op(tr,'MULTIPLY','Pigment',x+210,y,inside,outer)
    a=n['Pool | Toward temple'].outputs[0]
    b=n['Pool | Pigment plane'].outputs[1]
    along=op(tr,'MULTIPLY_ADD','Lower edge',x,y-600,a,-.48,b)
    arc=mask(tr,'Brow',x+210,y-526,along,-.24,.242,0.,1.)
    oblique=mask(tr,'Window return',x+210,y-820,a,-.32,.21,1.,0.)
    pool=op(tr,'MULTIPLY_ADD','Soft arc',x+425,y-422,arc,.35,oblique)
    # Fibres formed by slightly sheared radial noise through the thickness of the iris.
    comb=node(tr,'VectorMath','Shear',x,y-1250);comb.operation='SCALE'
    put(tr,n['Pigment origin'].outputs[0],comb.inputs[0]);comb.inputs[3].default_value=.136 if side=='L' else .154
    uv=node(tr,'VectorMath','Bundles',x+215,y-1280);uv.operation='ADD'
    put(tr,n['Dew • Radial basis'].outputs[0],uv.inputs[0]);put(tr,comb.outputs[0],uv.inputs[1])
    grain=node(tr,'TexNoise','Striae',x+430,y-1150)
    grain.noise_dimensions='4D';put(tr,uv.outputs[0],grain.inputs['Vector'])
    for key,val in {'W':.438 if side=='L' else 1.347,'Scale':16.7,'Detail':2.3,'Roughness':.39,'Distortion':.135}.items():grain.inputs[key].default_value=val
    strands=mask(tr,'Filaments',x+655,y-1040,grain.outputs[0],.27,.75,-.23,.135)
    val=op(tr,'MULTIPLY_ADD','Scattered',x+694,y-510,pool,.179 if side=='L' else .208,strands)
    val=op(tr,'ADD','Shadow',x+881,y-464,val,-.198 if side=='L' else -.225)
    val=op(tr,'MULTIPLY_ADD','Radial',x+1068,y-266,val,iris,1.)
    tone=node(tr,'VectorMath','Rim falloff',x+1260,y);tone.operation='SCALE'
    put(tr,n['Skylight | Transmission'].outputs[0],tone.inputs[0]);put(tr,val,tone.inputs[3])
    put(tr,tone.outputs[0],n['Deep blue grey'].inputs[0])
    n['Glaze | Storm grey'].inputs[1].default_value=.785
    n['Pupil return'].inputs[2].default_value=.0079 if side=='R' else .0075
    n['Pool | Eyelid falloff'].inputs[4].default_value=.683 if side=='L' else .738
    n['Skylight | Iris bounce'].inputs[0].default_value=(.040,.052,.069) if side=='L' else (.045,.056,.071)
    n['Dew • Stromal blur'].inputs[1].default_value=.245
# The reflection is projected from the tracked luminous frame, without painting the eye.
tr=bpy.data.materials['Moist cornea'].node_tree;n=tr.nodes
n['Glossy BSDF'].inputs['Roughness'].default_value=.054
n['POWER'].inputs[1].default_value=5.7
n['POWER.002'].inputs[1].default_value=3.48
n['Pool | Mullion width'].label='Frame separation'
n['Pool | Angled glass'].inputs[3].default_value=.324
n['Pool | Angled glass'].inputs[4].default_value=1.19
n['MULTIPLY'].inputs[1].default_value=(11.35,1.,26.6)
n['MULTIPLY.006'].inputs[1].default_value=(36.,1.,64.)
n['MULTIPLY.007'].inputs[1].default_value=.0091
n['MULTIPLY.001'].inputs[1].default_value=.142
bpy.context.view_layer.update()
