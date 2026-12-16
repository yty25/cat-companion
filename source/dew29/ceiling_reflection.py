# Place a small light in the room, along the reflected ray of the visible cornea.
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
corners=cam.data.view_frame(scene=sc)
p=cam.matrix_world.translation
def ray(x,y):
    return (cam.matrix_world.to_3x3()@((1-x)*(y*corners[2]+(1-y)*corners[3])+x*(y*corners[1]+(1-y)*corners[0]))).normalized()
sources=[];rays=[]
for side,x,y in [('R',718.,672.),('L',998.,576.)]:
    obj=o['Corneal film.'+side].evaluated_get(dg)
    tree=BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],[tuple(f.vertices) for f in obj.data.polygons])
    d=ray(x/1694.,y/1540.)
    q,n,k,l=tree.ray_cast(p,d)
    assert q is not None
    tri=obj.data.polygons[k];vs=[obj.data.vertices[i] for i in tri.vertices]
    n=(obj.matrix_world.to_3x3()@sum((v.normal/(.00006+((obj.matrix_world@v.co)-q).length)**1.62 for v in vs),Vector((0.,0.,0.)))).normalized()
    line=d.reflect(n)
    print('CORNEA',side,tuple(rotation.inverted()@line),bpy.data.materials['Moist cornea'].node_tree.nodes['Glossy BSDF'].inputs[0].default_value[:],flush=True)
    sources.append(q+line*.635);rays.append((q.copy(),line.copy()))
qq,aa=rays[0];tt,bb=rays[1]
v=np.linalg.lstsq(np.column_stack([aa,-bb]),np.array(tt-qq),rcond=None)[0]
print('Closest source',v,(qq+aa*v[0]-tt-bb*v[1]).length,flush=True)
src=qq.lerp(tt,.56)+aa.lerp(bb,.56)*.724

strip('Ceiling | far lamp',0.,0.,.078,.041,(1.,.944,.857),317.,-5)
o['Ceiling | far lamp'].location=src
o['Ceiling | far lamp'].rotation_euler=(eyes-src).to_track_quat('Y','Z').to_euler()
# Move the warm lamp proxy to the same centre as the luminous ceiling fixture.
bpy.context.view_layer.update()
card=o['Reading lamp • wax shade']
card.location+=src-card.matrix_world.translation
card.rotation_euler=o['Ceiling | far lamp'].rotation_euler
optic=bpy.data.materials['Moist cornea'].node_tree.nodes
optic['MULTIPLY.006'].inputs[1].default_value=(23.,1.,40.)
optic['MULTIPLY.007'].inputs[1].default_value=.239
bpy.context.view_layer.update()
assert (src-card.matrix_world.translation).length<.00001
