"""Use the native per-vertex pigment. The procedural pore network is Cycles-only."""
import bpy
import numpy as np
from pathlib import Path

O=bpy.data.objects
nose=O['Nose leather']
tree=nose.data.materials[0].node_tree
pigment=tree.nodes['Color Attribute']
assert pigment.layer_name in ('Rose stipple','')
tree.links.new(pigment.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
bpy.context.view_layer.update()

def coords(group):
    pos=np.empty((len(group),3),np.float32)
    group.foreach_get('co',pos.ravel())
    return pos[:,[0,2,1]]*np.array([1.,1.,-1.])
def colors(geo,key):
    a=geo.color_attributes[key]
    assert a.domain=='POINT'
    rgb=np.empty((len(a.data),4),np.float32)
    a.data.foreach_get('color',rgb.ravel())
    return rgb[:,:3]
snap={}
for j,key in [(25,'Nose leather'),(28,'Philtrum and lip corners'),(30,'Tear meniscus.L'),(31,'Tear meniscus.R')]:
    data=O[key].data
    snap['p'+str(j)]=coords(data.vertices)
    if j in (30,31):
        snap['d'+str(j)]=coords(data.shape_keys.key_blocks['Relax'].data)-snap['p'+str(j)]
    else:
        snap['c'+str(j)]=colors(data,'Rose stipple' if j==25 else 'Furrow')
np.savez(Path(__file__).resolve().with_name('tissue.npz'),**snap)
