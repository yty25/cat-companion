from pathlib import Path
import bpy,os,runpy,numpy as np
def apply():
 d=Path(__file__).resolve().parent
 solve=runpy.run_path(str(d/'distribute.py'))['solve']
 skin=bpy.data.objects['Feline skin']
 e=np.array([tuple(k.vertices) for k in skin.data.edges])
 keys=skin.data.shape_keys.key_blocks
 def pts(name):
    arr=np.empty((len(skin.data.vertices),3),np.float32)
    keys[name].data.foreach_get('co',arr.ravel())
    return arr.astype(float)*1000.
 p=pts('Basis')
 for side in 'LR':
    key='Relax.'+side
    q=pts(key)
    u=solve(p,q,e,side,float(os.environ.get('RATIO','1.445')))
    for index in np.flatnonzero(np.any(q!=u,axis=1)):
        keys[key].data[int(index)].co=u[index]*.001
 skin.data.update();skin.update_tag();bpy.context.view_layer.update()
def bind():
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 dg=bpy.context.evaluated_depsgraph_get()
 sk=bpy.data.objects['Feline skin']
 keys=sk.data.shape_keys.key_blocks
 whisk=bpy.data.objects['Mystacial and brow whiskers']
 bk=whisk.data.shape_keys.key_blocks
 def shape():
    bpy.context.view_layer.update()
    m=sk.evaluated_get(dg).data
    xyz=np.empty((len(m.vertices),3),'f')
    m.vertices.foreach_get('co',xyz.ravel())
    return xyz
 for side in 'LR':
    keys['Relax.'+side].value=1
 raw=shape()
 rawmesh=sk.evaluated_get(dg).data
 surf=BVHTree.FromObject(sk,dg)
 ids={}
 for side,first in [('L',45),('R',19)]:
    arr=np.empty((52,22,5,3),'f')
    bk['Brow.'+side].data.foreach_get('co',arr.ravel())
    for k in range(first,first+7):
        root=arr[k,0].mean(axis=0)
        q,n,f,d=surf.find_nearest(root)
        idx=list(rawmesh.polygons[f].vertices)
        dd=np.linalg.norm(raw[idx]-np.array(q),axis=1)
        w=1/np.maximum(dd,1e-9)**1.6
        ids[side,k]=idx,w/w.sum()
 apply()
 current=shape()
 for side,first in [('L',45),('R',19)]:
    arr=np.empty((52,22,5,3),'f')
    block=bk['Brow.'+side].data
    block.foreach_get('co',arr.ravel())
    for k in range(first,first+7):
        idx,w=ids[side,k]
        motion=w@(current[idx]-raw[idx])
        arr[k]+=motion[None,None,:]
    block.foreach_set('co',arr.ravel())
    keys['Relax.'+side].value=0
 whisk.data.update();whisk.update_tag();bpy.context.view_layer.update()
bind()
