"""Stroma-only return under the upper lid. Leave the pupil and clear cornea alone."""
import bpy,os
boost=float(os.environ.get('BOOST',.86))
for side in 'LR':
    tr=bpy.data.objects['Eye.'+side].data.materials[0].node_tree
    n=tr.nodes
    fall=n['Pool | Eyelid falloff']
    fall.inputs[4].default_value=.305+boost*(.382 if side=='L' else .493)
    fall.inputs[2].default_value=.71
    def node(kind,name,x,y):
        c=n.new('ShaderNode'+kind)
        c.name=c.label='Skylight | '+name
        c.location=(x,y)
        return c
    def wire(src,dest):
        if isinstance(src,bpy.types.NodeSocket):tr.links.new(src,dest)
        else:dest.default_value=src
    def op(kind,name,x,y,*args):
        c=node('Math',name,x,y);c.operation=kind
        for i,v in enumerate(args):wire(v,c.inputs[i])
        return c.outputs[0]
    def mask(name,x,y,src,lo,hi,a,b):
        c=node('MapRange',name,x,y);c.clamp=True;c.interpolation_type='SMOOTHERSTEP'
        for i,v in enumerate((src,lo,hi,a,b)):wire(v,c.inputs[i])
        return c.outputs[0]
    x,y=n['Pool | Depth'].location
    x-=1520;y-=2440
    radius=n['Radius on iris'].outputs[1]
    core=mask('Pupil margin',x,y,radius,.241,.322,0.,1.)
    limbus=mask('Outer rim',x,y-296,radius,.328,.403,1.,0.)
    crescent=op('MULTIPLY','Annulus',x+214,y,core,limbus)
    upper=mask('Lid clearance',x,y-600,n['Pool | Orbital arch'].outputs[0],.281,.621,0.,1.)
    dusk=op('MULTIPLY_ADD','Adaptation',x+212,y-362,n['Interior light'].outputs[0],-.77,1.)
    a=op('MULTIPLY','Upper iris',x+412,y,crescent,upper)
    b=op('MULTIPLY','Room',x+630,y,a,dusk)
    detail=op('MULTIPLY','Sector',x+819,y,b,n['Dew • Sector transmission'].outputs[0])
    c=node('VectorMath','Iris bounce',x+1030,y);c.operation='SCALE'
    t=(1.12 if side=='R' else 1.03)*boost
    c.inputs[0].default_value=(.041*t,.061*t,.084*t)
    wire(detail,c.inputs[3])
    v=node('VectorMath','Transmission',x+1240,y);v.operation='ADD'
    wire(c.outputs[0],v.inputs[1]);wire(n['Pool | Depth'].outputs[0],v.inputs[0])
    wire(v.outputs[0],n['Deep blue grey'].inputs[0])
bpy.context.view_layer.update()
