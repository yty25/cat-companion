"""Short seal hairs in the lacrimal corners and the gradient just below the eyes."""
from pathlib import Path
import runpy,bpy,numpy as np
get=runpy.run_path(str(Path(__file__).resolve().parent/'furdata.py'))['get']
o=bpy.data.objects['Combed undercoat and guard hairs']
p,c=get(o.data)
ev,_=get(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
def f(t):
    u=t.clip(0.,1.)
    return u*u*(3.-2.*u)
def g(t):return np.exp(-t*t)
x,y,z=ev[:,0].T*1000.
k=np.flatnonzero((y<-209)&(abs(x)>5.3)&(abs(x)<41.5)&(z>246.)&(z<275.))
x,y,z=(ev[k,0]*.43+ev[k,-1]*.57).T*1000.
a=abs(x-.34)
rng=np.random.default_rng(283)
noise=rng.normal(size=len(k)).clip(-2.,2.)
q=np.array([8.4,9.3,10.5,12,13.6,14.8,16.5,19.,22.,25.,27.,30.,32.,36.,39.,44.])
left=np.interp(a,q,[0,5,8.9,9.6,8.6,8.,8.2,9.,10.4,12.2,15.,18.2,19.8,21.,22.,22.])
right=np.interp(a,q,[0,4.,9.3,9.8,8.,7.,7.5,8.4,10.4,11.1,12.9,15.,17.2,19.7,21.8,22.])
level=np.where(x<0,left,right)+.26*np.sin(1.74*x+.6*z)+.34*noise+.23*np.cos(x*2.7)
threshold=275.45-level
limit=f((a-8.1)/2.2)*f((40.-a)/7.4)*f((-y-209.)/13.)*f((275.-z)/4.1)
soot=f((z-threshold+1.54)/(2.06+1.65*f((a-20.)/10.)))
weight=limit*soot*f((c[k,0]-.037)/.226)
brown=f((a-17.)/20.)
warm=np.array([.021,.010,.009])+brown[:,None]*np.array([.053,.027,.014])
warm*=np.exp(.25*noise[:,None])
c[k,:3]+=(warm-c[k,:3])*weight[:,None]
o.data.attributes['root_tint'].data.foreach_set('color',c.ravel())
o.data.update_tag();o.update_tag();bpy.context.view_layer.update()
print('SEAL MASK',np.sum(weight>.34),flush=True)
