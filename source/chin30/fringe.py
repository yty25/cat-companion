"""Lower lip transition: taper the short ventral guard hairs over the lip crease."""
from pathlib import Path
import runpy,bpy,numpy as np,json
d=Path(__file__).resolve().parent
ob=bpy.data.objects['Combed undercoat and guard hairs']
get=runpy.run_path(str(d/'furdata.py'))['get']
raw,tint=get(ob.data)
dep=bpy.context.evaluated_depsgraph_get()
before=get(ob.evaluated_get(dep).data)[0]
x,y,z=before[:,0].T*1000
k=np.flatnonzero((y<-237)&(z>233)&(z<254)&(abs(x)<27)&(tint[:,:3].min(1)>.38))
b=before[k].astype(float)*1000
x,y,z=b[:,0].T
X,Y,Z=b[:,-1].T
s=np.tanh(.34*X)
def bell(t):return np.exp(-t*t)
def ramp(t):
    a=t.clip(0.,1.)
    return a*a*(3.-2.*a)
a=ramp((abs(X)-1.25)/4.)*ramp((22.-abs(X))/7.)*ramp((-Y-247)/11.)
line=243.2+.45*s-.213*abs(X)
upper=ramp((z-line+.5)/3.)
h=bell((Z-line-1.36)/2.35)*upper
l=bell((Z-line+.88)/2.5)*(1-upper)
rng=np.random.default_rng(1731)
n=lambda:rng.normal(size=len(k)).clip(-2.,2.)
w=np.sin(.89*X+.22*z+1.8*np.cos(.7*Z))
f=(.79+.12*w+.22*n())*a
f*=np.where(rng.random(len(k))<.25,.12,1.)
v=np.column_stack([(.19*n()+.13*s)*(h+l),-(.37+.055*n())*(h+l),(.54+.12*n())*l-h*(1.13+.23*w-.15*s+.15*n())])*f[:,None]
step=np.diff(b,axis=1)
length=np.linalg.norm(step,axis=-1)
v*=np.minimum(1.,.193*length.sum(1)/np.maximum(np.linalg.norm(v,axis=-1),.0001))[:,None]
delta=v[:,None]*np.array([0.,.03,.27,.61,1.])[None,:,None]
for _ in range(7):
    m=np.diff(b+delta,axis=1)
    ratio=np.linalg.norm(m,axis=-1)/length
    bad=(ratio.max(1)>1.21)|(ratio.min(1)<.84)|(((m[:,1:]*m[:,:-1]).sum(2))<=0).any(1)
    delta[bad]*=.66
ok=(np.linalg.norm(delta[:,-1],axis=1)>.044)&~bad
ids=k[ok]
p=b[ok]-b[ok,:1]
q=raw[ids].astype(float)*1000
q-=q[:,:1].copy()
U,_,V=np.linalg.svd(p.transpose(0,2,1)@q)
U[np.linalg.det(U@V)<0,:,-1]*=-1
raw[ids,1:]+=(delta[ok,1:]@(U@V)*.001).astype(np.float32)
ob.data.attributes['position'].data.foreach_set('vector',raw.ravel())
ob.data.update_tag();ob.update_tag();bpy.context.view_layer.update()
after=get(ob.evaluated_get(dep).data)[0]
assert np.array_equal(before[:,0],after[:,0])
fit=np.linalg.norm(after[ids]*1000-b[ok]-delta[ok],axis=2).max()
report=dict(count=len(ids),fit_mm=float(fit),tip_mm=np.percentile(np.linalg.norm(after[ids,-1]-before[ids,-1],axis=1)*1000,[50,95,100]).tolist())
print('FRINGE',report,flush=True)
assert fit<.04
(d/'fringe.json').write_text(json.dumps(report,indent=2)+'\n')
