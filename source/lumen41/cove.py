"""Rebuild the shared pair of glossy ceiling strips, in world metres."""
import bpy,math
from mathutils import Vector,Euler
o=bpy.data.objects
skin=o['Feline skin']
film=bpy.data.materials['Moist cornea'].node_tree.nodes
def strips(corner,angle,width,power,fall=.38):
    A=Vector(corner);t=math.radians(angle)
    u=Vector((math.cos(t),math.sin(t),0))
    v=Vector((-u.y,u.x,0))
    for tag,start,direction,watt,length in [('cove',A-v*width*.5,u,power,3.04),('left',A+v*width*.51,v,power*1.13,1.96)]:
        ob=o['Ceiling | '+tag]
        V=direction.cross(Vector((0,0,1)))
        ob.rotation_euler=(0,0,0)
        ob.location=start+direction*length*.5
        verts=[direction*(length*i*.5)+V*(width*j*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for vtx,p in zip(ob.data.vertices,verts):vtx.co=p
        ob.data.update()
        tr=ob.data.materials[0].node_tree
        e=next(n for n in tr.nodes if n.type=='EMISSION')
        f=e.inputs[1].links[0].from_node
        f.inputs[1].default_value=fall
        f.inputs[2].default_value=.72
        f.inputs[3].default_value=watt
    bpy.context.view_layer.update()
def optical(spot,gloss,veil,fill,arc,shade=1.):
    film['MULTIPLY.007'].inputs[1].default_value=spot
    film['Glossy BSDF'].inputs['Roughness'].default_value=gloss
    film['MULTIPLY.006'].inputs[1].default_value=(37.,1.,51.)
    for side in 'LR':
        n=o['Eye.'+side].data.materials[0].node_tree.nodes
        n['Pupil return'].inputs[2].default_value=veil if side=='L' else .00485
        n['Window | Arc'].inputs[2].default_value=arc if side=='L' else arc*.74
        n['Dew • Peripheral bounce'].inputs[4].default_value=fill if side=='L' else 1.016
        n['Pool | Eyelid falloff'].inputs[4].default_value=(.633 if side=='L' else .358)*shade
    bpy.context.view_layer.update()
