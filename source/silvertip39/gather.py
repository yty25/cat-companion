"""Lift the ruff in shallow, off-centre groups below the chin, and open the outer cheek fans."""
from pathlib import Path
import bpy,json,runpy,numpy as np
here=Path(__file__).resolve().parent
read=runpy.run_path(str(here/'furdata.py'))['get']
regulate=runpy.run_path(str(here/'bend.py'))['regulate']
coat=bpy.data.objects['Combed undercoat and guard hairs']
dep=bpy.context.evaluated_depsgraph_get()
def actual():return read(coat.evaluated_get(dep).data)[0]
raw,c=read(coat.data)
base=actual()
x,y,z=base[:,0].T*1000
X,Y,Z=base[:,4].T*1000
select=(z>132)&(z<270)&(y<-106)&(c[:,0]>.42)&(Z>71)&(Z<251)
ix=np.flatnonzero(select)
p=base[ix].astype(float)*1000.
x,y,z=p[:,0].T
X,Y,Z=p[:,4].T
def ease(v):
    v=v.clip(0.,1.)
    return v*v*(3.-2.*v)
def box(a,l,h,u,v):
    return ease((a-l)/u)*ease((h-a)/v)
L=np.linalg.norm(p[:,-1]-p[:,0],axis=1)
r=np.random.default_rng(39993)
a,b,g,t,f=r.random((5,len(ix)))
sg=np.sign(.65*x+.35*X)
A=np.abs(X)
# Divide the bib into a soft foundation, a secondary layer of overlapping locks,
# flyaway fibres and an outer sweep. Unchanged bed of undercoat between locks.
fan=ease((A-32.)/45)
outer=ease((abs(x)-44)/29)*ease((abs(X)-60.)/25.)
weight=box(z,132,270,27,19)*box(Z,71,251,35,17)*ease((-y-106)/24.)*ease((L-7.)/16.)*ease((c[ix,0]-.42)/.18)
splay=ease((Z-159.)/50.)*ease((-y-185)/31.)*(1-outer)
front=ease((-y-152.)/35.)
mass=.68+.34*r.random(len(ix))
mass[f<.175]=.08
mass[f>.948]=.39
amp=weight*mass
# Follow the two diverging growth directions underneath the jaw. A few
# separate diagonal locks on the chest reach across the centre parting.
u=.69*X+.31*x+sg*(Z-181.)*(.10+.14*front+.16*splay)+.052*(Y+202.)
u+=1.05*np.sin(.086*X+.114*Z)+1.15*np.sin(.15*X+.067*Z-.044*Y)+.83*(a-.5)
centres=np.array([-117.,-102.,-92.,-81.,-65.,-55.,-37.,-22.,-9.,6.,24.,35.,52.,62.,78.,96.,106.,122.])
depth=np.array([2.,4.,9.,3.,8.,5.,8.,4.,9.,6.,10.,6.,7.,10.,3.,7.,6.,4.])
reach=np.array([1.,4.,-2.,4.,5.,-1.,6.,4.,-2.,6.,-1.,5.,3.,4.,-2.,4.,-2.,0.])
bend=np.array([-1.,3.,1.,-3.,-4.,-1.,2.,-5.,-3.,-3.,5.,-2.,5.,3.,1.,4.,2.,0.])
i=np.clip(np.searchsorted(centres,u),1,len(centres)-1)
x0=centres[i-1];x1=centres[i]
v=np.clip((u-x0)/(x1-x0),0,1)
q=ease((v-.36)/.28)
def lerp(vec):return vec[i]*q+vec[i-1]*(1.-q)
core=.5+.5*np.cos(6.2831853*v)
wave=np.sin(.23*X+.084*Z+.038*Y)+.6*np.sin(.094*X-.14*Z-.18*Y)
nudge=np.sin(.7*u+.08*Y+.15*Z+.57*sg)+.76*np.sin(.37*u+.19*Z+.2*Y)
height=1.22*lerp(depth)*(.33+.92*core)+1.40*wave
gather=lerp(centres)-u
dx=(.97*gather+lerp(bend)*(.47+.79*core)+1.08*nudge)*(1.-.63*outer)
dx+=sg*(4.9*splay-1.10-6.3*outer+.46*wave)+.98*(t-.5)
dy=-height*(1.-.32*outer)-.96*(g-.5)-2.3*outer
dz=1.3*wave-lerp(reach)*(.48+.65*core)+(.11+5.4*fan)+.55*nudge+1.91*(b-.5)
# Keep a clear lower jaw. The pale side wisps can drift upwards but
# the longer strands frame the neck without hanging across the paws.
dz+=2.14*splay+2.5*outer
D=np.zeros_like(p)
for j in [2,3,4]:
    rate=(j-1)/3.
    D[:,j]=np.stack([dx,dy,dz],axis=1)*rate**1.31
    D[:,j,0]+=np.sin(rate*np.pi)*(.73*wave+.4*nudge-.28*dx)
    D[:,j,1]-=np.sin(rate*np.pi)*(.77+.51*core+.08*height)
    D[:,j,2]+=np.sin(rate*np.pi)*(1.10*fan+.47*wave+.28*sg)
D*=amp[:,None,None]
# Soften the centre part under the chin and let the chest roll towards the
# breastbone. Shorten the broad outermost strands to show the brown shoulder.
skirt=weight*ease((214.-Z)/67.)*ease((L-24.)/22.)
apron=skirt*ease((-y-121.)/37.)
coregate=ease((63.-abs(X))/32.)*apron
spread=weight*ease((abs(X)-55.)/34.)*ease((abs(X)-abs(x)-1.)/13.)
outerTrim=weight*ease((abs(X)-71.)/23.)*ease((L-22.)/18.)
layer=sg*np.sin(.22*(X-.16*Z)+.04*Y+1.2*np.sin(.13*Z))
rib=np.sin(.20*(X+.12*Z)+.12*Y)+.71*np.cos(.46*u+.051*Z)
clump=1.+.32*np.sin(.36*u+.10*Z)
for j in [2,3,4]:
    v=(j-1)/3.
    D[:,j,0]+=v*(apron*(1.93*wave+2.8*layer)+sg*(coregate*5.7-outerTrim*5.6-spread*2.32))
    D[:,j,1]-=v*(coregate*(5.8+2.0*rib)+spread*2.5)
    D[:,j,2]+=v*(skirt*(4.5+1.79*rib+2.15*wave)+coregate*6.2*clump+outerTrim*4.2)
    D[:,j,0]+=v**1.66*(coregate*3.85*nudge+.83*(b-.5))
    D[:,j,0]-=v**1.82*sg*ease((abs(X)-69.)/23.)*weight*(1.38-.7*wave)
D[:,:,0]-=(.83*(b-.5)*(1-weight))[:,None]*np.array([0,0,1/3,2/3,1.])**1.66

desired=regulate(base,p+D,ix)
valid=np.linalg.norm(desired[:,-1]-p[:,-1],axis=1)>.45
valid &= ~np.isin(ix,json.loads((here/'protected.json').read_text()))
ids=ix[valid]
delta=(desired-p)[valid]
u=(p-p[:,:1])[valid];r=raw[ids].astype(float)*1000.
U,_,V=np.linalg.svd(u.transpose(0,2,1)@(r-r[:,:1]))
U[np.linalg.det(U@V)<0,:,-1]*=-1
out=raw.copy()
out[ids,2:]+=(delta[:,2:]@(U@V)*.001).astype(np.float32)
coat.data.attributes['position'].data.foreach_set('vector',out.ravel())
coat.data.update_tag();coat.update_tag();bpy.context.view_layer.update()
after=actual()
assert np.array_equal(raw[:,:2],out[:,:2])
err=abs(after[ids]*1000.-desired[valid]).max()
print('RUFF',len(ids),'tip displacement mm',np.quantile(np.linalg.norm(delta[:,-1],axis=1),[.1,.5,.95,1]),'transfer error',err)
assert err<.03
np.save(here/'ruff.npy',ids)
