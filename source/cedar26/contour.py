"""Local muzzle sculpt in millimetres. Transport inserts on the subdivided surface."""
import bpy, numpy as np, os, json
from mathutils.bvhtree import BVHTree
from pathlib import Path
def ramp(t):
    a=t.clip(0.,1.)
    return a*a*(3.-2.*a)
def bell(t):return np.exp(-t*t)
def sculpt(p):
    x,y,z=p.T
    u=x-.47
    ax=abs(u)
    w=ramp((-y-228.)/20.)*ramp((39.-ax)/18)*ramp((271.-z)/11.)*ramp((z-221.)/10.)
    top=ramp((z-237.)/11.)
    fold=bell((z-242)/6.6)*bell(u/13.)
    chin=bell((z-236.)/4.8)*bell(u/13.)
    pad=bell((ax-15.)/10.7)*bell((z-248.)/7.8)
    cheek=bell((ax-21.)/8.3)*bell((z-246)/8.2)
    rim=bell((ax-12.)/6.8)*bell((z-242.)/6.1)
    bridge=bell(u/9.5)*bell((z-257)/6.)
    # Soften the V of the upper lip. Lift the stop and the muzzle as a unit.
    dx=.026*u*bell(u/17.)+.38*pad*np.sign(u)-.19*fold
    dy=1.39*top+.42*pad-.66*bridge-.90*fold-.56*chin-.54*cheek
    dz=.81+1.01*top+.37*fold+.54*rim-.26*pad-.22*cheek+.15*np.sin(u*.19)
    return (w*S)[:,None]*np.column_stack([dx,dy,dz])
def read(o):
    a=np.empty((len(o),3),'f');o.foreach_get('co',a.ravel());return a
def apply(o,v,d):o.foreach_set('co',(v+.001*d).astype('f').ravel())
def move(ob,delta):
    m=ob.data
    v=read(m.vertices)
    if m.shape_keys:
        for k in m.shape_keys.key_blocks:
            apply(k.data,read(k.data),delta)
    apply(m.vertices,v,delta)
    m.update();ob.update_tag()
def surface():
    bpy.context.view_layer.update()
    mesh=skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    mesh.calc_loop_triangles()
    f=np.empty((len(mesh.loop_triangles),3),'i')
    mesh.loop_triangles.foreach_get('vertices',f.ravel())
    return read(mesh.vertices).astype(float)*1000.,f
def project(p):
    q=np.array([(*pt[:],idx) for pt,n,idx,d in map(bvh.find_nearest,p)])
    faces=tri[q[:,3].astype('i')]
    a,b,c=orig[faces].transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    normal/=np.einsum('ij,ij->i',normal,normal)[:,None]
    u=np.einsum('ij,ij->i',normal,np.cross(q[:,:3]-a,c-a))
    v=np.einsum('ij,ij->i',normal,np.cross(b-a,q[:,:3]-a))
    return np.einsum('ij,ijk->ik',np.stack([1-u-v,u,v],axis=1),motion[faces])
S=globals().get('SCALE',1.)
O=bpy.data.objects
skin=O['Feline skin']
orig,tri=surface()
bvh=BVHTree.FromPolygons(orig.tolist(),tri.tolist(),all_triangles=True)
old=read(skin.data.vertices).astype(float)*1000
d=sculpt(old)
move(skin,d)
new,_=surface()
motion=new-orig
for name in ['Nose leather','Nostril -1','Nostril 1','Philtrum and lip corners','Mystacial and brow whiskers']:
    ob=O[name]
    p=read(ob.data.vertices).astype(float)*1000.
    if name.startswith('Mystacial'):
        r=p.reshape(52,22,5,3)[:,0].mean(1)
        off=np.repeat(project(r),110,axis=0)
    elif name.startswith('Philtrum'):
        r=p.reshape(-1,8,3).mean(1)
        off=np.repeat(project(r),8,axis=0)
    else:
        off=project(p)
    move(ob,off)
bpy.context.view_layer.update()
print('NEW PROFILE',np.count_nonzero(np.linalg.norm(d,axis=1)),np.linalg.norm(d,axis=1).max(),flush=True)
