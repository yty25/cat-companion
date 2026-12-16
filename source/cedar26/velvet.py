"""Whisker pad margins, nose pigment and the short pale hairs around the lower lip."""
import bpy, runpy,numpy as np
from pathlib import Path
d=Path(__file__).resolve().parent
O=bpy.data.objects
def f(t):
    u=t.clip(0,1)
    return u*u*(3.-2.*u)
def g(t):return np.exp(-t*t)
rng=np.random.default_rng(30321)
coat=O['Combed undercoat and guard hairs']
get=runpy.run_path(str(d/'furdata.py'))['get']
p,c=get(coat.data);cur,_=get(coat.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
x,y,z=cur[:,0].T*1000.
k=np.flatnonzero((y<-232)&(z>226)&(z<270)&(abs(x)<35.))
x,y,z=x[k],y[k],z[k]
u=x-.45;a=abs(u);sign=np.tanh(.71*u)
def jitter():return rng.normal(size=len(x)).clip(-2.3,2.3)
w=f((-y-232)/16.)*f((z-226)/4.)*f((270.-z)/3.8)*f((35.-a)/5.)
# Whisper-thin hairs cover the hard ends of each lip.
cleft=g((z-247.)/3.8)*g(u/2.42)
seam=244.4-.13*a-.16*np.sin(x*.51)
edge=g((z-seam)/2.55)*g((a-9.8)/8.2)
upper=g((z-seam-2.9)/3.5)*g((a-11.)/11.)
cushion=g((z-251.)/5.1)*g((a-17.)/9.)
lower=g((z-seam+1.6)/2.12)*g((a-7.5)/10.6)
chin=g((z-237.)/3.9)*g(u/13.)
ridge=g((z-261.)/5.8)*g(u/6.2)
wave=np.sin(.67*z+.57*a+.39*np.sin(x*1.41+z*.85))
curl=.16*jitter()+.21*wave+1.
sweep=f((a-2.)/9.)
t=np.array([.25,.50,.75,1.])[None,:]
D=(p[k,1:]-p[k,:1])*1000.
def bend(axis,amount,profile):
    D[:,:,axis]+=(amount*w*curl)[:,None]*profile
bend(0,sign*(.25*upper+.53*cushion+.39*lower+.32*chin-.54*cleft)+.12*jitter(),t**1.46)
bend(1,-1.03*edge-.41*lower-.22*upper+.25*cushion-.25*cleft+.11*chin,np.sin(t*1.74))
bend(2,-.48*upper-.21*cushion-.78*edge*(z>seam)+.32*lower+.22*chin*wave,t**1.33)
bend(2,(.14*jitter()+.17*wave)*sweep,t**1.22)
bend(1,-.28*ridge*np.sin(z*.72),np.sin(t*2.))
# Guard against disproportionately bending an individual short fibre.
for i in range(5):
    seg=np.diff(D,axis=1,prepend=np.zeros_like(D[:,:1]))
    bad=((seg[:,1:]*seg[:,:-1]).sum(2)<=0).any(1)
    if not bad.any():break
    D[bad]=.45*D[bad]+.55*D[bad,-1:]*t[:,:,None]
p[k,1:]=p[k,:1]+.001*D
pink=(w*ridge*(.79+.19*jitter())*f((c[k,0]-.34)/.38)).clip(0,1)
c[k,:3]*=1.-pink[:,None]*np.array([.041,.133,.115])
coat.data.attributes['position'].data.foreach_set('vector',p.ravel())
coat.data.attributes['root_tint'].data.foreach_set('color',c.ravel())
coat.data.update_tag();coat.update_tag()
# Colour transitions start inside the nose, under its tiny surface ridges.
m=O['Nose leather'].data
attr=m.attributes['Rose stipple'].data
cols=np.empty((len(attr),4),'f');attr.foreach_get('color',cols.ravel())
x,y,z=np.array([v.co for v in m.vertices]).T*1000
u=x-.45
tip=g((z-253.)/4.6)*g(u/6.)
grain=.51*np.sin(4.7*x+1.47*z)+.62*np.sin(7.8*z-.63*x)+.34*np.cos(11.1*x+5.51*z)
cols[:,:3]*=1.-tip[:,None]*np.array([.062,.206,.163])
cols[:,:3]*=1.+(.041*grain+.038*rng.normal(size=len(x)))[:,None]
cols[:,:3]=cols[:,:3].clip(0.,1.)
attr.foreach_set('color',cols.ravel())
m.update()
tree=m.materials[0].node_tree
noise=tree.nodes['Noise Texture'];noise.inputs['Scale'].default_value=43.
noise.inputs['Detail'].default_value=2.9
b=tree.nodes['Bump'];b.inputs['Distance'].default_value=.000071;b.inputs['Strength'].default_value=.56
bs=tree.nodes['Principled BSDF']
bs.inputs['Roughness'].default_value=.395;bs.inputs['Specular IOR Level'].default_value=.313
lip=O['Philtrum and lip corners'].data
lip.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.295,.130,.131,1.)
bpy.context.view_layer.update()
print('PAD HAIRS',len(k),flush=True)
# A soft roll above the central notch, preserving the seating of both alae.
from mathutils.bvhtree import BVHTree
for name in ('Nose leather','Nostril 1','Nostril -1'):
    me=O[name].data
    p=np.array([v.co for v in me.vertices],float)*1000.
    x,y,z=p.T
    u=x-.42
    taper=f((-y-261.65)/2.7)*f((7.96-abs(u))/2.25)
    nostril=taper*g((abs(u)-4.93)/1.91)*g((z-255.51)/1.37)
    tip=taper*g((z-253.1)/3.02)
    delta=np.column_stack([.121*u*g(u/3.72)*tip+.223*np.sign(u)*nostril,
       -tip*(.25+.51*g(u/1.7))-.15*nostril+.117*g(u/.31)*tip,
       tip*(.13-.26*g(u/2.6))-.181*nostril])
    moved=p+delta
    faces=[tuple(f.vertices) for f in me.polygons]
    tree=BVHTree.FromPolygons((moved*.001).tolist(),faces)
    faults=[(i,j) for i,j in tree.overlap(tree) if i<j and set(faces[i]).isdisjoint(faces[j])]
    assert not faults,(name,faults[:3])
    me.vertices.foreach_set('co',(moved*.001).astype('f').ravel())
    me.update();O[name].update_tag()
bpy.context.view_layer.update()
