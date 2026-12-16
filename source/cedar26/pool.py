"""Pool 26. Native material edits on the two irises and common corneal film.
Apply once to the loaded Opal 25 master. Requires no other scripts or files.
No mesh, image, rig, driver, key, lamp or render setting is changed.
"""
def _pool26():
    import bpy
    obj=bpy.data.objects
    eyes=[obj['Eye.'+suffix].data.materials[0].node_tree for suffix in 'LR']
    film=bpy.data.materials['Moist cornea'].node_tree
    marker='Pool | Pane'
    if marker in film.nodes:
        assert all('Pool | Depth' in e.nodes for e in eyes)
        print('POOL26 already present')
        return
    for e in eyes:
        assert {'Interior light','Image Texture','Deep blue grey','Pigment origin','Radius on iris','Under the arch','Pupil return','Pupil edge','Pupil scattering'}.issubset(e.nodes.keys())
    states=[len(e.animation_data.drivers) for e in eyes+[film]]
    def node(kind,label,x,y):
        o=tree.nodes.new('ShaderNode'+kind)
        o.name=o.label='Pool | '+label
        o.location=(x,y)
        return o
    def wire(src,n,num):
        if hasattr(src,'is_output'):tree.links.new(src,n.inputs[num])
        else:n.inputs[num].default_value=src
    def math(label,operation,x,y,*args):
        o=node('Math',label,x,y)
        o.operation=operation
        for i,k in enumerate(args):wire(k,o,i)
        return o.outputs[0]
    def ramp(label,x,y,inp,start,end,a,b):
        o=node('MapRange',label,x,y)
        o.clamp=True
        o.interpolation_type='SMOOTHERSTEP'
        for i,k in enumerate((inp,start,end,a,b)):wire(k,o,i)
        return o.outputs[0]
    def scale(label,x,y,vector,value):
        o=node('VectorMath',label,x,y)
        o.operation='SCALE'
        wire(vector,o,0)
        wire(value,o,3)
        return o.outputs[0]
    for tree,sgn in zip(eyes,(1.,-1.)):
        n=tree.nodes
        # Retain the existing five controllers. Evaluate the pigment in the
        # already translated, contracted coordinate frame, with a separate
        # upper-lid shadow calculated from the fixed local eye UV.
        n['Pupil return'].inputs[1].default_value=.0091
        n['Pupil return'].inputs[2].default_value=.0085
        n['Pupil edge'].inputs[1].default_value=.20
        n['Pupil edge'].inputs[2].default_value=.352
        n['Pupil | MULTIPLY.002'].inputs[1].default_value=.285
        n['Silvery fibres'].inputs[1].default_value=1.024
        n['Principled BSDF'].inputs['Specular IOR Level'].default_value=.006
        n['Stroma tint'].location=(1720,520)
        n['Under the arch'].location=(1970,520)
        n['Deep blue grey'].location=(2440,520)
        n['Principled BSDF'].location=(2660,520)
        n['Material Output'].location=(3000,520)
        globe=node('SeparateXYZ','Lid space',170,1360)
        wire(n['Eye plane'].outputs[0],globe,0)
        uv=node('SeparateXYZ','Pigment plane',170,1020)
        wire(n['Pigment origin'].outputs[0],uv,0)
        height=math('Orbital arch','MULTIPLY_ADD',400,1380,globe.outputs[0],-sgn*.22,globe.outputs[1])
        shadow=ramp('Eyelid falloff',620,1360,height,.363-sgn*.11,.832-sgn*.11,1.,.475)
        # Subdued blue at the nasal commissure, brighter temporal return.
        horizontal=math('Toward temple','MULTIPLY',425,1010,uv.outputs[0],sgn)
        # Opal's packed L pigment has a brighter temporal sector. Ease its
        # light return locally, retaining the iris centre and nasal fibres.
        outside_light=.844 if sgn>0. else 1.036
        extent=ramp('Side light',623,1000,horizontal,-.36,.25,.867,outside_light)
        sector=math('Arc','MULTIPLY',842,1270,shadow,extent)
        # Ease the sharp transition from the pupil into the radial fibres.
        radius=n['Radius on iris'].outputs['Value']
        rim=ramp('Collarette',845,963,radius,.255,.373,.89,1.005)
        sheet=math('Fibre bed','MULTIPLY',1065,1230,sector,rim)
        # Reuse the packed pigment with a second, gently magnified sampling
        # footprint. The broad inner edge tapers off on both sides of the stroma
        # and is reduced in the dark. Neither gaze nor the contraction map is reset.
        projected=scale('Secondary sample',215,-1720,n['Pigment origin'].outputs[0],1.138)
        offset=node('VectorMath','Restored centre',449,-1720)
        offset.operation='ADD'
        wire(projected,offset,0)
        wire((.5,.5,0.),offset,1)
        diffuse=node('TexImage','Deeper fibres',687,-1720)
        diffuse.image=n['Image Texture'].image
        diffuse.extension='EXTEND'
        diffuse.interpolation='Cubic'
        wire(offset.outputs[0],diffuse,0)
        inside=ramp('Into stroma',245,-2040,radius,.146,.277,0.,1.)
        outside=ramp('Before limbus',485,-2040,radius,.326,.421,1.,0.)
        visible=math('Iris only','MULTIPLY',719,-2160,inside,outside)
        dark=ramp('Dim adaptation',687,-2410,n['Below room level'].outputs[0],-.75,.0,.18,.588)
        amount=math('Scatter fraction','MULTIPLY',934,-2160,visible,dark)
        mixed=node('MixRGB','Fibre layers',1145,-1770)
        for i,k in enumerate((amount,n['Image Texture'].outputs[0],diffuse.outputs[0])):
            wire(k,mixed,i)
        wire(mixed.outputs[0],n['Silvery fibres'],0)
        n['Silvery fibres'].location=(1419,494)
        # Gently break the annular regularity with low-frequency stromal detail.
        tex=node('TexNoise','Islands',403,770)
        tex.noise_dimensions='4D'
        wire(n['Pigment origin'].outputs[0],tex,'Vector')
        for k,v in [('W',3.81*sgn),('Scale',6.4),('Detail',2.4),('Roughness',.54),('Distortion',.24)]:
            tex.inputs[k].default_value=v
        variation=ramp('Uneven translucency',820,612,tex.outputs['Fac'],.22,.78,.75,1.25)
        depth=math('Light well','MULTIPLY',1290,1080,sheet,variation)
        shaded=scale('Depth',2180,513,n['Under the arch'].outputs[0],depth)
        wire(shaded,n['Deep blue grey'],0)
        # Pull the veil back from the lower half of the pupil; preserve a
        # restrained, cooler reflection under the arch and the existing Dusk fade.
        b=ramp('Ambient gradient',1110,-685,uv.outputs[1],-.19,.21,.69,1.09)
        sky=scale('Faint return',1390,-340,n['Pupil scattering'].outputs[0],b)
        wire(sky,n['Deep blue grey'],1)
    tree=film
    n=tree.nodes
    # Corneal detail is evaluated on the projected reflection ray. No catchlight
    # positions or circles are baked into eye space. The original light tracking
    # and energy drivers also steer the transom, secondary reveal and wet film.
    n['Glossy BSDF'].inputs['Roughness'].default_value=.032
    n['Glossy BSDF'].inputs['Color'].default_value=(.707,.758,.815,1.)
    n['POWER'].inputs[1].default_value=7.56
    n['MULTIPLY'].inputs[1].default_value=(11.74,1.,22.7)
    n['MULTIPLY.003'].inputs[1].default_value=(43.,1.,36.)
    n['MULTIPLY.004'].inputs[1].default_value=.0108
    n['MULTIPLY.007'].inputs[1].default_value=.0062
    local=n['MULTIPLY'].outputs[0]
    sq=node('VectorMath','Squared',-282,2041)
    sq.operation='MULTIPLY'
    wire(local,sq,0);wire(local,sq,1)
    norm=node('VectorMath','Pane',-70,2041)
    norm.operation='LENGTH'
    wire(sq.outputs[0],norm,0)
    rounded=math('Soft corners','SQRT',160,2041,norm.outputs['Value'])
    wire(rounded,n['POWER'],0)
    xy=node('SeparateXYZ','Window plane',-290,1700)
    wire(local,xy,0)
    # Shaded edge of the aperture plus a softer, narrow transom reflection.
    screen=math('Window tilt','MULTIPLY_ADD',-65,1670,xy.outputs[2],.148,xy.outputs[0])
    reveal=math('Mullion centre','ADD',142,1670,screen,.531)
    stripe=math('Mullion width','ABSOLUTE',346,1670,reveal)
    gate=ramp('Mullion reflection',563,1720,stripe,.024,.208,.043,1.)
    tilt=ramp('Angled glass',564,1280,xy.outputs[2],-.94,.86,.53,1.15)
    mask=math('Glass transmission','MULTIPLY',777,1590,gate,tilt)
    pane=math('Lit section','MULTIPLY',994,1570,mask,n['MULTIPLY.002'].outputs[0])
    # A fainter rectangular return at a different offset and depth, with
    # a partial frame. It moves with the projected rays, never with the UVs.
    jamb=math('Side offset','ADD',-72,2607,screen,1.55)
    sill=math('Lower offset','ADD',-72,2348,xy.outputs[2],2.06)
    xdist=math('Side distance','ABSOLUTE',137,2607,jamb)
    zdist=math('Lower distance','ABSOLUTE',137,2348,sill)
    aperture_x=ramp('Window width',353,2804,screen,-1.98,-1.35,0.,1.)
    edge_x=ramp('Right hand fade',353,2415,screen,.59,1.87,1.,0.)
    aperture_y=ramp('Window height',353,2030,xy.outputs[2],-2.55,-1.88,0.,1.)
    edge_y=ramp('Edge fade',353,1645,xy.outputs[2],.6,1.76,1.,0.)
    span=math('Opening width','MULTIPLY',592,2739,aperture_x,edge_x)
    height=math('Opening height','MULTIPLY',592,2358,aperture_y,edge_y)
    aperture=math('Real aperture','MULTIPLY',812,2510,span,height)
    side=ramp('Side edge',599,3235,xdist,.055,.376,1.,0.)
    lower=ramp('Lower edge',829,3235,zdist,.122,.463,1.,0.)
    frame=math('Frame','MAXIMUM',1010,2901,side,lower)
    reflect=math('Ambient reflectance','MULTIPLY_ADD',1211,2809,frame,.077,.0106)
    detail=math('Window detail','MULTIPLY',1403,2652,aperture,reflect)
    energy=math('Key power','SQRT',1164,2209,n['MULTIPLY.001'].outputs[0])
    source=math('Light spill','MULTIPLY',1395,2105,energy,n['LESS_THAN'].outputs[0])
    combined=math('Depth of field','MULTIPLY_ADD',1597,1886,source,detail,pane)
    wire(combined,n['ADD.003'],0)
    # Keep the editable reflection branches apart in the node editor.
    for q in list(n)[list(n).index(jamb.node):]:
        q.location.y+=920
    bpy.context.view_layer.update()
    assert states==[len(e.animation_data.drivers) for e in eyes+[film]]
    print('POOL26 iris pigment, pupil bounce & light-dependent film. Original driver counts:',states,flush=True)

_pool26()
