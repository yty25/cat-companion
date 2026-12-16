"""Refine the central blaze on the neutral, unmoved head. Millimetres in object space."""
import numpy as np, bpy,runpy
from pathlib import Path
d=Path(__file__).resolve().parent
get=runpy.run_path(str(d/'furdata.py'))['get']
o=bpy.data.objects['Combed undercoat and guard hairs']
assert not o.data.get('silk27')
p,c=get(o.data)
base=p[:,0].copy()
q,_=get(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
x,y,z=q[:,0].T*1000.
k=np.flatnonzero((abs(x)<42)&(y<-214)&(z>264)&(z<310))
assert len(k)>5000
def f(a):
    t=np.clip(a,0,1)
    return t*t*(3.-2.*t)
def g(a):return np.exp(-a*a)
rng=np.random.default_rng(27156)
def r():return np.clip(rng.standard_normal(len(k)),-2.3,2.3)
x,y,z=(q[k,0]*.49+q[k,-1]*.51).T*1000.
s=np.tanh(x*.8);a=abs(x)
# Include the half-millimetre offset of the observed eye midpoint.
h=(z-275.6)/37.5
u=(x+.45)/37.5
levels=np.arange(-.2,.751,.05)
lo=np.interp(h,levels,[.26,.25,.252,.252,.258,.262,.28,.302,.31,.29,.26,.228,.178,.138,.11,.10,.04,.01,-.045,-.11])
hi=np.interp(h,levels,[.28,.262,.26,.26,.252,.268,.29,.31,.322,.338,.342,.315,.312,.292,.212,.158,.15,.085,-.022,-.11])
edge=37.5*np.minimum(u+lo,hi-u)+.24*np.sin(.94*x-.61*z)+.12*np.cos(1.84*x+.56*z)+.28*r()
edge-=.36+.35*f((x+1.8)/3.6)+.51*g((h-.625)/.054)+.24*g((h+.042)/.118)
face=f((-y-214.)/10.)
band=f((h+.212)/.072)*f((.78-h)/.109)*face*f((15.5-a)/2.3)*g(np.maximum(abs(edge)-1.72,0.)/1.67)
light=f((edge+.58)/1.18)
dark=np.array([.018,.009,.0084])*np.exp(.275*r())[:,None]
white=np.array([.824,.805,.781])*np.exp(.091*r())[:,None]
c0=c[k,:3].copy()
c1=c0+(.958*band)[:,None]*(dark+(white-dark)*light[:,None]-c0)
# A discontinuous cooler band in each temple with a few much paler guard hairs.
rise=z-287.3-.41*(a-19.)+.007*(a-20.)**2-.77*s
sweep=face*g((rise-1.8)/5.25)*g((a-24.-s*2.)/12.4)*f((a-12.8)/5.3)
striae=1.02*np.sin(rise*1.51+s+.55*np.sin(.56*x))+.58*np.cos(rise*3.65+.12*x)
clump=f((.8*striae+.59*r()+1.)/2.4)
pale=np.array([.353,.269,.215])*np.exp(.291*r())[:,None]
c1+=(sweep*(.019+.243*clump**1.76))[:,None]*(pale-c1)
c[k,:3]=c1
# Break up the edge in small wisps while keeping roots and binding intact.
t=np.array([0.,.20,.49,.76,1.])[None,:]
amp=band*f((z-279)/6.)*g((edge+.38)/2.26)
offset=np.column_stack([-.37*amp*s*(1.-light)+.14*r()*amp+.36*s*sweep*clump,-.26*amp-.246*sweep*clump,.48*amp*np.sin(1.4*x+z*.24)+.43*sweep*(clump+.38*r())])
old=p[k].copy()
def valid(pts):
    seg=np.diff(pts,axis=1)
    l=np.linalg.norm(seg,axis=2)
    return np.min((seg[:,1:]*seg[:,:-1]).sum(2)/(l[:,1:]*l[:,:-1]),1),l
prev,l=valid(old)
new=old+.001*offset[:,None,:]*t[:,:,None]**1.58
score,ln=valid(new)
fit=(score>np.minimum(prev,.31))&((ln/l).min(1)>.81)&((ln/l).max(1)<1.28)&(np.linalg.norm(offset,axis=1)>.03)
p[k[fit],1:]=new[fit,1:]
o.data.attributes['position'].data.foreach_set('vector',p.ravel())
o.data.attributes['root_tint'].data.foreach_set('color',c.ravel())
o.data['silk27']=1
o.data.update_tag();o.update_tag();bpy.context.view_layer.update()
after,_=get(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
print("Evaluated roots", np.max(abs(after[:,0]-q[:,0])),flush=True)
assert np.array_equal(get(o.data)[0][:,0],base)
assert np.max(abs(after[:,0]-q[:,0]))<1e-6
assert np.min(valid(after)[0])>0
print('Silk 27',len(k),sum(fit),'combed',sum(np.max(abs(c1-c0),axis=1)>.005),'tinted; all roots unchanged',flush=True)
