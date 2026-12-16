"""Opal • retain existing fibres, controllers & meniscus. All new shading native."""
def opal():
    import bpy
    o=bpy.data.objects
    sk=o['Feline skin']
    assert 'Dusk' not in sk
    sk['Dusk']=.16
    sk.id_properties_ui('Dusk').update(min=0.,max=1.,soft_min=0.,soft_max=1.,default=.16,
        description='Iris contrast and ambient return under an interior light. Independent of iris diameter and gaze')
    def node(t,kind,name,x,y):
        n=t.nodes.new('ShaderNode'+kind)
        n.label=n.name=name
        n.location=(x,y)
        return n
    def link(t,src,n,k):
        if hasattr(src,'is_output'):t.links.new(src,n.inputs[k])
        else:n.inputs[k].default_value=src
    def driver(t,name,x,y):
        source=node(t,'Value',name,x,y)
        f=source.outputs[0].driver_add('default_value')
        f.driver.type='AVERAGE'
        var=f.driver.variables.new()
        var.type='SINGLE_PROP'
        var.targets[0].id=sk
        var.targets[0].data_path='["Dusk"]'
        return source.outputs[0]
    for sign,suffix in ((1,'L'),(-1,'R')):
        tree=o['Eye.'+suffix].data.materials[0].node_tree
        nodes=tree.nodes
        image=nodes['Image Texture'];p=nodes['Principled BSDF']
        p.location=(1650,280);nodes['Material Output'].location=(2020,280)
        def vec(name,operation,x,y,a,b):
            n=node(tree,'VectorMath',name,x,y);n.operation=operation
            link(tree,a,n,0);link(tree,b,n,3 if operation=='SCALE' else 1)
            return n.outputs[0]
        def calc(name,x,y,a,b,c):
            n=node(tree,'Math',name,x,y);n.operation='MULTIPLY_ADD'
            for i,k in enumerate((a,b,c)):link(tree,k,n,i)
            return n.outputs[0]
        def interpolation(name,x,y,fac,a,b):
            n=node(tree,'MixRGB',name,x,y)
            for i,k in enumerate((fac,a,b)):link(tree,k,n,i)
            return n.outputs[0]
        dusk=driver(tree,'Interior light',205,-512)
        tint=interpolation('Scattered light',435,-405,dusk,(1.125,1.154,1.188,1),(.933,.748,.46,1))
        # The pigment gamut is compressed most strongly where the lower stroma is pale.
        # Retain the etched radial rim. All colour coordinates follow pupil contraction.
        n=node(tree,'Gamma','Silvery fibres',240,345)
        link(tree,image.outputs[0],n,0);n.inputs[1].default_value=1.018
        graded=vec('Stroma tint','MULTIPLY',685,320,n.outputs[0],tint)
        energy=calc('Dusk attenuation',430,-671,dusk,-.571,1.015)
        washed=vec('Under the arch','SCALE',900,340,graded,energy)
        # Add a weak, warm diffuse return from behind the pupil. Fade smoothly before the limbus.
        radius=vec('Pigment origin','SUBTRACT',182,-1025,nodes['Iris | ADD'].outputs[0],(.50,.50,0.))
        norm=node(tree,'VectorMath','Radius on iris',399,-1025);norm.operation='LENGTH';link(tree,radius,norm,0)
        gate=node(tree,'MapRange','Pupil edge',628,-951)
        gate.interpolation_type='SMOOTHERSTEP'
        for i,v in enumerate([norm.outputs['Value'],.24,.34,1.,0.]):link(tree,v,gate,i)
        fade=calc('Pupil return',660,-682,dusk,.008,.0145)
        night=calc('Night fall',395,-1360,nodes['Below room level'].outputs[0],1.49,1.)
        night.node.use_clamp=True
        amount=node(tree,'Math','Night adaptation',655,-1350)
        amount.operation='MULTIPLY'
        link(tree,fade,amount,0)
        link(tree,night,amount,1)
        fade=amount.outputs[0]
        tint=interpolation('Veil colour',682,-366,dusk,(.78,.867,.996,1.),(1.,.672,.446,1.))
        veil=vec('Interior bounce','SCALE',884,-414,tint,fade)
        veil=vec('Pupil scattering','SCALE',1098,-380,veil,gate.outputs[0])
        tone=vec('Deep blue grey','ADD',1302,318,washed,veil)
        for key in ('Base Color','Emission Color'):link(tree,tone,p,key)
        # Base controls retain their pupil response, but cease to glow in a dark room.
        nodes['Pupil | ADD'].inputs[1].default_value=.122
        nodes['Dark adaptation'].inputs[1].default_value=.101
        nodes['Pupil | MULTIPLY.002'].inputs[1].default_value=.305
    # Narrow the direct reflection and separate it from the broad, blurred return.
    t=bpy.data.materials['Moist cornea'].node_tree
    n=t.nodes
    n['Glossy BSDF'].inputs['Roughness'].default_value=.057
    n['POWER'].inputs[1].default_value=6.18
    n['MULTIPLY'].inputs[1].default_value[:]=[c*f for c,f in zip(n['MULTIPLY'].inputs[1].default_value,(1.135,1.,1.18))]
    n['MULTIPLY.001'].inputs[1].default_value*=1.19
    n['MULTIPLY.004'].inputs[1].default_value*=3.3
    n['MULTIPLY.007'].inputs[1].default_value*=2.2
    # Use the key light chromaticity, retaining the optical Fresnel component.
    color=node(t,'CombineColor','Window light colour',1124,-1176)
    for i in range(3):
        f=color.inputs[i].driver_add('default_value')
        f.driver.type='AVERAGE'
        v=f.driver.variables.new();v.type='SINGLE_PROP'
        v.targets[0].id_type='LIGHT';v.targets[0].id=o['Area'].data
        v.targets[0].data_path='color[%d]'%i
    link(t,color.outputs[0],n['Window highlight'],'Color')
    sk.update_tag();bpy.context.view_layer.update()
opal()
