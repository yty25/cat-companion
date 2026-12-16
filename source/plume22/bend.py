"""Compression across the upper tarsus. The rest pose and corneoscleral rims are preserved."""
import bpy,numpy as np,os
def f(a):
 a=a.clip(0.,1.);return a*a*(3-2*a)
def g(a):return np.exp(-a*a)
sk=bpy.data.objects['Feline skin'];key=sk.data.shape_keys.key_blocks
def read(name):
 a=np.empty((len(sk.data.vertices),3),'f')
 key[name].data.foreach_get('co',a.ravel());return a*1000
def ease(a):
 B=read('Basis')
 for s,side in [(1,'L'),(-1,'R')]:
    k='Relax.'+side
    old=read(k)
    x,y,z=B.T
    u=x*s-19.30
    rise=B[:,2]-old[:,2]
    zone=f((x*s-5.7)/3.8)*f((34.6-x*s)/6.)*f((-219.-y)/15.)
    arc=f((rise-.025)/2.12)*zone
    nasal=g((u+5.25)/4.15)
    temporal=g((u-5.28)/4.64)
    curl=a*arc*(1.21+.62*nasal+.22*temporal)
    # Push the lid over the front of the cornea to maintain cover through interpolation.
    delta=np.zeros_like(old)
    delta[:,2]=-curl
    delta[:,1]=-curl*(.31+.103*temporal+.196*nasal)
    delta[:,0]=-curl*(.058+.105*nasal)*s
    print('SQUINT',side,float(curl.max()),int((curl>.01).sum()),flush=True)
    fo=old+delta
    data=key[k].data
    for i in np.flatnonzero(arc>0):data[int(i)].co=fo[i]*.001
 sk.data.update();sk.update_tag();bpy.context.view_layer.update()
ease(float(os.environ.get("BEND","1.")))
