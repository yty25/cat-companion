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
    u=x-.32
    a=abs(u)
    side=np.tanh(.28*u)
    w=ramp((-y-225.)/18.)*ramp((36.-a)/11.)*ramp((258.6-z)/7.8)*ramp((z-221.)/7.8)
    # Thin central mandible, gently flared laterally along the descending plane of the jaw.
    chin=bell((z-235.8)/5.7)*bell((u+.27)/11.4)
    underside=bell((z-232.8)/4.85)*bell(u/15.1)
    jaw=bell((z-236.7)/6.1)*bell((a-14.3)/7.9)
    # Curve the two pad rims at different heights, retaining the small natural tilt of the nose leather.
    edge=bell((z-(245.1+.68*side-.133*a))/4.98)*bell((a-16.1)/8.66)
    pad=bell((z-250.25-.51*side)/6.2)*bell((a-15.6)/9.76)
    base=bell((z-249.)/6.76)*bell((a-25.)/5.87)
    ledge=bell((z-242.85)/4.9)*bell((u+.25)/8.9)
    bow=bell((z-244.57)/3.81)*bell(u/10.9)
    # Y increases toward the back of the skull.
    dx=.136*chin+.082*bow+side*(.72*jaw-.38*edge+.18*pad)+.22*pad
    dy=2.32*chin+.117*underside-1.09*jaw-1.12*ledge+(-.224+.152*side)*pad+.42*edge-.453*base
    dz=.74*chin+.12*underside-.48*jaw-1.24*bow+.62*edge+.326*side*edge-.34*pad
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
S=float(os.getenv('SCULPT',globals().get('SCALE',1.)))
O=bpy.data.objects
skin=O['Feline skin']
orig,tri=surface()
bvh=BVHTree.FromPolygons(orig.tolist(),tri.tolist(),all_triangles=True)
old=read(skin.data.vertices).astype(float)*1000
d=sculpt(old)
assert all(len(v.groups)==1 and skin.vertex_groups[v.groups[0].group].name=='Head' and v.groups[0].weight>.99999 for v in skin.data.vertices if np.linalg.norm(d[v.index])>0)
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
