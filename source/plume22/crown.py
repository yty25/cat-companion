"""Trace individual light fibres up beyond the blaze without widening the tear ducts."""
from pathlib import Path
import bpy,runpy,numpy as np,os
d=Path(__file__).resolve().parent
get=runpy.run_path(str(d/'furdata.py'))['get']
ob=bpy.data.objects['Combed undercoat and guard hairs'];me=ob.data
def crown(power):
 def f(a):
    a=a.clip(0.,1.);return a*a*(3.-2.*a)
 def g(a):return np.exp(-a*a)
 dep=bpy.context.evaluated_depsgraph_get()
 p,c=get(me);pose,_=get(ob.evaluated_get(dep).data)
 x,y,z=pose[:,0].T*1000
 sel=np.flatnonzero((abs(x)<11.8)&(y<-223)&(z>284.0)&(z<306.5))
 x,y,z=x[sel],y[sel],z[sel]
 r=np.random.default_rng(4520)
 def jitter():return r.normal(size=len(sel)).clip(-2.7,2.7)
 center=.59+.89*g((z-296.3)/2.13)-.37*g((z-299.)/2.4)
 a=x-center
 edge=np.interp(z,[284,287,290,292,294,295,297,298,299,300,301,303,306.5],[10.,9.4,6.3,5.1,4.29,3.9,2.88,2.24,1.32,.31,-.3,-1.,-3.])
 impact=f((z-285.)/4.)*f((303.-z)/2.)*f((11.8-np.abs(x))/2.2)
 wav=.24*np.sin(1.3*z+.85*a)+.18*np.sin(3.7*a-1.85*z)
 q=f((edge-np.abs(a)+.81+wav+.39*jitter())/1.68)*power*impact
 col=c[sel,:3];dk=1.-f((col[:,0]-.12)/.49)
 light=np.array([.741,.73,.752])[None]*(1.+.106*jitter()[:,None])
 c[sel,:3]+=(light-col)*(dk*q)[:,None]
 tint=f((c[sel,0]-.1)/.51)
 drift=power*impact*tint*g((z-295.6)/6.7)
 span=.26+.29*jitter()+.22*np.sin(a*2.19-z*.615)
 extra=drift*(.36+.83*f((z-294.)/3.1)+span)
 # Let the bridge taper into a slightly narrower white crest near the top.
 thin=tint*impact*g((z-294.)/6.2)*f((abs(a)-1.2)/3.7)
 lock=(.28*np.sin(z*1.71+a*3.22)+.32*jitter())
 edge_bend=-.73*thin*np.sign(a)*(.72+lock)
 t=np.array([.25,.5,.75,1.])[None]
 p[sel,1:,2]+=extra[:,None]*t**1.09*.001
 p[sel,1:,0]+=(drift*(.36*np.sin(.65*a+.2*z)+.16*jitter()+.15))[:,None]*t**1.25*.001
 p[sel,1:,0]+=edge_bend[:,None]*t**1.53*.001
 p[sel,1:,1]-=(drift*(.32+.124*jitter()))[:,None]*t**1.54*.001
 me.attributes['position'].data.foreach_set('vector',p.ravel());me.attributes['root_tint'].data.foreach_set('color',c.ravel())
 me.update_tag();ob.update_tag();bpy.context.view_layer.update()
 post,_=get(ob.evaluated_get(dep).data)
 assert np.max(abs(post[:,0]-pose[:,0]))<1.e-6
 print('CROWN',len(sel),int(np.sum((q*dk)>.20)),int(np.sum(drift>.05)))
crown(float(os.environ.get('CROWN','.88')))
