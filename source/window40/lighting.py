"""Lossless sparse expression offsets and four direct/ambient exposure samples per fibre."""
import numpy as np,json,hashlib,sys
from pathlib import Path
from scipy.ndimage import gaussian_filter
d=Path(sys.argv[1] if len(sys.argv)>1 else 'web40')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'full')
out.mkdir(exist_ok=True,parents=True)
a=json.loads((d/'fur.json').read_text())
n=a['strands']
def raw(key):
 b=(d/a[key]['file']).read_bytes()
 assert hashlib.sha256(b).hexdigest()==a[key]['sha256']
 return np.frombuffer(b,'<f4')
xyzr=raw('neutral')[:n*20].reshape(n,5,4)
delta=raw('relax').reshape(n,15)
idx=np.flatnonzero(np.any(delta!=0,axis=1)).astype('<u4')
buf=idx.tobytes()+delta[idx].tobytes()
file=out/'companion-window40-motion.bin'
file.write_bytes(buf)
restored=np.zeros_like(delta)
restored[np.frombuffer(buf,'<u4',len(idx))]=np.frombuffer(buf,'<f4',offset=len(idx)*4).reshape(-1,15)
assert len(idx)==32955 and np.array_equal(restored,delta)
print(len(idx),'sparse exact',len(buf),flush=True)
# Project the complete groom into soft, directional depth maps. This provides
# low frequency self-shadowing for each strand without baking a viewpoint.
p=xyzr[:,[0,1,3,4],:3].reshape(-1,3)
r=np.linspace(0,1,4)
density=np.zeros(len(p))
def lighting(x,y,z,weight):
 v=np.array([x,y,z]);v=v/np.linalg.norm(v)
 u=np.cross([0,1,0],v);u=u/np.linalg.norm(u)
 q=np.cross(v,u)
 P=p@np.stack([u,q,v]).astype('f').T
 x,y,t=P.T
 x=np.rint((x-x.min())*850).astype(int)
 y=np.rint((y-y.min())*850).astype(int)
 m=np.full((y.max()+1,x.max()+1),-.95,'f')
 np.maximum.at(m,(y,x),t)
 m=gaussian_filter(np.maximum(m,0.)+np.where(m>-.95,np.minimum(m,0.),0.),1.45)/np.maximum(.000001,gaussian_filter((m>-.95).astype('f'),1.45))
 a=np.maximum(m[y,x]-t,0.)
 vis=.61*np.exp(-a*148)+.39*np.exp(-a*32.)
 density[:]+=weight*vis
for light in [(-.62,.8,1,.21),(.52,.64,1,.13),(0,.19,1,.125),(-1,.28,.2,.084),(1,.24,.16,.071),(-.64,1,-.6,.1),(.69,.7,-.77,.095),(.08,1,.09,.13),(-.2,-.05,-1,.055)]:
 lighting(*light)
k=np.rint(np.clip(density,0.,1.)*255).astype(np.uint8)
s=out/'companion-window40-light.bin'
s.write_bytes(k.tobytes())
print(np.percentile(k,[5,25,50,75,95]))
(out/'lighting.json').write_text(json.dumps({'strands':n,'moved':len(idx),'offsets':'uint32 ids, then five float32 XYZ deltas per moved strand','exposure':'uint8 at control 0,1,3,4','files':{z.name:hashlib.sha256(z.read_bytes()).hexdigest() for z in [s,file]}},indent=2)+'\n')
