"""Rest-pose groom edits in millimetres. Apply only to the inboard cheek/temple, with a buffered keep-out for neck."""
from pathlib import Path
import runpy, bpy, numpy as np, json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
d=Path(__file__).resolve().parent
get=runpy.run_path(str(d/'furdata.py'))['get']
ob=bpy.data.objects['Combed undercoat and guard hairs']
skin=bpy.data.objects['Feline skin']
assert 'dew29' not in ob.data
sub=next(m for m in skin.modifiers if m.type=='SUBSURF')
orig=sub.show_viewport;sub.show_viewport=True;bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
p,c=get(ob.data);base=p.copy()
before,c0=get(ob.evaluated_get(dg).data)
x,y,z=before[:,0].T*1000.
neck=np.flatnonzero((abs(x)>10)&(y<-70)&(y>-206)&(z>154));assert len(neck)==87035
a=abs(x)
k=np.flatnonzero((y<-211)&(((z>279)&(z<307)&(a>13)&(a<54))|((z>229)&(z<257)&(a<33)&(a>3.1)&(y<-245))))
def f(v):
 v=np.clip(v,0,1);return v*v*(3.-2.*v)
def g(v):return np.exp(-v*v)
x,y,z=((before[k,0]*.48+before[k,-1]*.52)*1000.).T
rng=np.random.default_rng(290305)
def r():return np.clip(rng.normal(size=len(k)),-2.2,2.2)
a=abs(x);side=np.sign(x)
zone=z-288.6-.386*(a-19)+.007*(a-20)**2-.98*side
band=g((zone-.7)/6.94)*g((a-30-2*side)/16)*f((a-13.6)/6.4)*f((-y-212.)/15)
band*=f((z-280.9)/4.4)
noise=np.sin(.75*zone+.89*np.sin(a*.44+side)+side)+.61*np.cos(1.62*zone+.28*a-side*2.31)+.41*r()
clump=f((noise+1.31)/2.5)
fac=band*(.09+.78*clump**1.1+.19*r())
col=c[k,:3].copy()
dark=np.array([.032,.017,.014])*np.exp(.27*r())[:,None]
col+=(band*f((-.73*noise+.55+r()*.47)/1.14)*.72)[:,None]*(dark-col)
pale=np.array([.37,.29,.236])*np.exp(.23*r())[:,None]
col+=(band*clump**2*.17)[:,None]*(pale-col)
# The peak under the left lip sits just above the right. Bridge the shorter underside fur.
crease=z-(242.6-.264*a+.004*(a-13.)**2+.39*side)
pad=f((a-4.1)/6.6)*g((a-16.5-side*1.3)/10.1)*f((-y-244)/10.)
fall=pad*g((crease-2.75)/6.19)
soft=pad*g((crease+2.18)/3.66)
drape=.95+.21*np.sin(.7*z+.31*a+side)+.129*r()
D=np.stack((side*(.31*fac+(.74*fall+1.24*soft)*drape),-.348*fac+.096*fall-.91*soft,fac*(2.64+.47*side)-fall*drape*(1.19-.38*side)+.36*soft),axis=-1)
col+=(.167*(fall+soft))[:,None]*(np.array([.816,.786,.76])-col)
t=np.array([.0,.25,.5,.75,1.])[None,:,None]**1.47
def properties(q):
 v=np.diff(q,axis=1)
 lengths=np.linalg.norm(v,axis=2)
 return lengths,np.min((v[:,:-1]*v[:,1:]).sum(2)/(lengths[:,:-1]*lengths[:,1:]),axis=1)
def valid(b,n):
 lb,ab=properties(b);ln,an=properties(n)
 return ((ln/lb).max(axis=1)<1.29)&((ln/lb).min(axis=1)>.78)&(an>np.minimum(ab-.0001,.42))
offer=p[k]+D[:,None,:]*t*.001
fit=valid(p[k],offer)&(np.linalg.norm(D,axis=1)>.06)
p[k[fit]]=offer[fit]
c[k,:3]=col
def refresh():
 ob.data.attributes['position'].data.foreach_set('vector',p.ravel())
 ob.data.attributes['root_tint'].data.foreach_set('color',c.ravel())
 ob.data.update_tag();ob.update_tag();bpy.context.view_layer.update()
 return get(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)[0]
preview=refresh()
tree=BVHTree.FromObject(skin,bpy.context.evaluated_depsgraph_get())
def border(q):
 a=q[:,1:];pts=np.concatenate((a,(a[:,1:]+a[:,:-1])*.5),axis=1)
 def distance(v):
    v=Vector(v);loc,n,_,dist=tree.find_nearest(v)
    return (v-loc).dot(n)*1000
 return np.fromiter((distance(v) for v in pts.reshape(-1,3)),dtype=float).reshape(-1,7)
ids=k[fit]
bp=border(before[ids]);ap=border(preview[ids])
keep=valid(before[ids],preview[ids])&(ap>=.025).all(1)
p[ids[~keep]]=base[ids[~keep]]
after=refresh();ix=ids[keep]
assert np.all(after[:,0]==before[:,0]) and np.all(p[:,0]==base[:,0]) and np.all(after[neck]==before[neck])
assert np.array_equal(after[ix],preview[ix])
stats=dict(roots=len(p),edited=len(ix),temple=int((after[ix,0,2]>.27).sum()),whisker_pad=int((after[ix,0,2]<.27).sum()),colour_changes=int((abs(c-c0).max(1)>.005).sum()),min_free_mm=float(ap[keep].min()),peak_shift_mm=float(np.linalg.norm(after[ix]-before[ix],axis=2).max()*1000),neck_curves_unchanged=len(neck))
print('WISPS',stats,flush=True)
np.save(d/'changes.npy',ix)
(d/'wisps.json').write_text(json.dumps(stats,indent=2)+'\n')
ob.data['dew29']=1
sub.show_viewport=orig;bpy.context.view_layer.update()
