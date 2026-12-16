"""Add low frequency sectoral variation locked to dilating iris coordinates.
Keep the painted pupil, gaze controls, cornea geometry, and glint positions."""
import bpy,os
O=bpy.data.objects
film=bpy.data.materials['Moist cornea'].node_tree.nodes
film['Pool | Ambient reflectance'].inputs[2].default_value=.0042
film['Pool | Ambient reflectance'].inputs[1].default_value=.031
film['MULTIPLY.001'].inputs[1].default_value*=1.47
film['MULTIPLY'].inputs[1].default_value=(12.12,1.,25.7)
film['POWER'].inputs[1].default_value=9.2
film['Glossy BSDF'].inputs[0].default_value=(.52,.61,.708,1.)
for side,seed in [('L',3.866),('R',1.175)]:
 tr=O['Eye.'+side].data.materials[0].node_tree
 n=tr.nodes
 def wire(v,b):
    if isinstance(v,bpy.types.NodeSocket):tr.links.new(v,b)
    else:b.default_value=v
 def node(kind,name,x,y):
    c=n.new('ShaderNode'+kind)
    c.name=c.label='Dew • '+name
    c.location=(x,y)
    return c
 def mathnode(kind,name,x,y,*args):
    c=node('Math',name,x,y);c.operation=kind
    for i,b in enumerate(args):wire(b,c.inputs[i])
    return c.outputs[0]
 def span(name,x,y,src,lo,hi,a,b):
    c=node('MapRange',name,x,y)
    c.clamp=True;c.interpolation_type='SMOOTHERSTEP'
    for i,v in enumerate([src,lo,hi,a,b]):wire(v,c.inputs[i])
    return c.outputs[0]
 x0,y0=n['Pool | Depth'].location
 x0-=1330;y0-=1170
 radius=n['Radius on iris'].outputs[1]
 polar=node('VectorMath','Radial basis',x0,y0)
 polar.operation='NORMALIZE';wire(n['Pigment origin'].outputs[0],polar.inputs[0])
 noisy=node('TexNoise','Iris sectors',x0+183,y0)
 noisy.noise_dimensions='4D'
 for k,v in {'Vector':polar.outputs[0],'W':seed,'Scale':1.51,'Detail':2.3,'Roughness':.5,'Distortion':.39}.items():wire(v,noisy.inputs[k])
 fibre=span('Sector transmission',x0+384,y0,noisy.outputs[0],.312,.688,.52,1.23)
 iris=span('Spare the pupil',x0+384,y0-321,radius,.216,.32,0.,1.)
 weight=mathnode('SUBTRACT','Change',x0+591,y0,fibre,1.)
 multi=mathnode('MULTIPLY_ADD','Stroma only',x0+780,y0,weight,iris,1.)
 value=mathnode('MULTIPLY','Through the stroma',x0+973,y0,n['Pool | Light well'].outputs[0],multi)
 wire(value,n['Pool | Depth'].inputs[3])
 n['Pupil return'].inputs[2].default_value=.0139
 n['Pupil return'].inputs[1].default_value=.0253
 n['Pool | Ambient gradient'].inputs[3].default_value=.48
 n['Pool | Ambient gradient'].inputs[4].default_value=1.268
 n['Pool | Ambient gradient'].inputs[1].default_value=-.119
 n['Pool | Ambient gradient'].inputs[2].default_value=.126
 n['Veil colour'].inputs[1].default_value=(.75,.788,.93,1.)
 n['Pool | Eyelid falloff'].inputs[4].default_value=.476
 n['Pool | Dim adaptation'].inputs[4].default_value=.272
 n['Pool | Collarette'].inputs[3].default_value=.751
 n['Pool | Collarette'].inputs[4].default_value=1.118
 n['Glaze | Storm grey'].inputs['Saturation'].default_value=.864

 # A quiet layer follows stroma coordinates across the dark adaptation range.
 sample=node('TexImage','Diffuse scatter',x0,y0-618)
 sample.image=n['Image Texture'].image;sample.extension='EXTEND';sample.interpolation='Cubic'
 def vector(kind,name,x,y,a,b):
    c=node('VectorMath',name,x,y);c.operation=kind
    wire(a,c.inputs[0]);wire(b,c.inputs[1]);return c.outputs[0]
 vec=vector('MULTIPLY','Surface tension',x0-429,y0-618,n['Pigment origin'].outputs[0],(.987,.987,1.))
 wire(vector('ADD','Parallax',x0-215,y0-618,vec,(.491,.508,0.) if side=='R' else (.507,.508,0.)),sample.inputs[0])
 mix=node('MixRGB','Refracted fibres',x0+607,y0-590)
 mix.blend_type='MIX'
 wire(mathnode('MULTIPLY','Stromal blur',x0+387,y0-690,iris,.32),mix.inputs[0])
 wire(n['Pool | Fibre layers'].outputs[0],mix.inputs[1])
 wire(sample.outputs[0],mix.inputs[2])
 wire(mix.outputs[0],n['Silvery fibres'].inputs[0])
 n['Pool | Uneven translucency'].inputs[3].default_value=.58
 n['Pool | Uneven translucency'].inputs[4].default_value=1.38
 n['Pool | Islands'].inputs['W'].default_value=seed+.375
 n['Pool | Islands'].inputs['Scale'].default_value=5.4
 n['Pool | Islands'].inputs['Roughness'].default_value=.565
 # In low ambient light the iris stays blue-grey between warm window highlights.
 n['Dusk attenuation'].inputs[1].default_value=-.487
 n['Scattered light'].inputs[2].default_value=(.902,.776,.691,1.)
 n['Veil colour'].inputs[2].default_value=(.958,.774,.696,1.)
 n['Night fall'].inputs[1].default_value=1.18
bpy.context.view_layer.update()
# Keep central absorption while introducing reflected room colour closer to the pupillary edge.
for side in 'LR':
 tr=O['Eye.'+side].data.materials[0].node_tree;n=tr.nodes
 x0,y0=n['Pool | Faint return'].location
 radial=span('Peripheral bounce',x0-535,y0+352,n['Radius on iris'].outputs[1],.06,.24,.59,1.55 if side=='L' else 1.46)
 bounce=mathnode('MULTIPLY','Oblique return',x0-230,y0+372,n['Pool | Ambient gradient'].outputs[0],radial)
 wire(bounce,n['Pool | Faint return'].inputs[3])
 n['Pupil return'].inputs[2].default_value=.0227
 n['Pupil return'].inputs[1].default_value=.0109
 n['Pool | Ambient gradient'].inputs[3].default_value=.707
 n['Pool | Ambient gradient'].inputs[4].default_value=1.024
 n['Dew • Sector transmission'].inputs[3].default_value=.734
 n['Dew • Sector transmission'].inputs[4].default_value=1.175
 n['Pool | Collarette'].inputs[3].default_value=.87
 n['Pool | Collarette'].inputs[4].default_value=1.082
 n['Pool | Side light'].inputs[3].default_value=.994 if side=='L' else .902
 n['Pool | Side light'].inputs[4].default_value=.981 if side=='L' else .916
 n['Glaze | Storm grey'].inputs['Saturation'].default_value=.785
bpy.context.view_layer.update()
for side in 'LR':
 n=O['Eye.'+side].data.materials[0].node_tree.nodes
 n['Pupil return'].inputs[2].default_value=.0242
 n['Dew • Peripheral bounce'].inputs[4].default_value=1.62
 n['Pool | Uneven translucency'].inputs[3].default_value=.69
 n['Pool | Uneven translucency'].inputs[4].default_value=1.309
 n['Pool | Side light'].inputs[3].default_value=1.008 if side=='L' else 1.054
 n['Pool | Side light'].inputs[4].default_value=.967 if side=='L' else .984
bpy.context.view_layer.update()
