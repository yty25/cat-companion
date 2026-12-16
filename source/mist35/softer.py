"""Short pale crest and dark, hued guard hairs at the border."""
import bpy,runpy,numpy as np
from pathlib import Path
get=runpy.run_path(str(Path(__file__).parent/'furdata.py'))['get']
o=bpy.data.objects['Combed undercoat and guard hairs']
points,rgba=get(o.data)
x,y,z=points[:,0].T*1000.
ids=np.flatnonzero((y< -231)&(np.abs(x)<14.)&(z>280.)&(z<305.5))
p=points[ids].astype(float)*1000.
col=rgba[ids,:3].astype(float)
x,y,z=p[:,0].T;u,v,w=p[:,4].T
def ease(f):
    f=np.clip(f,0.,1.)
    return f*f*(3.-2.*f)
rng=np.random.default_rng(3516)
rnd,dust,lock,tip=rng.random((4,len(ids)))
a=np.abs(x)
zone=ease((z-280)/6.)*ease((14-a)/4.)*ease((305.5-z)/4.)
pale=ease((col[:,0]-.15)/.46)
# The protruding light ends are interrupted by shorter locks and sable tips.
lift=ease((z-287.)/9.)*zone*pale
amount=(.10+.34*rnd+.082*np.sin(x*.88+z*.44))*lift
for i in (2,3,4):
    t=(i-1)/3.
    along=p[:,i]-p[:,1]
    p[:,i]-=along*amount[:,None]*(.79+t*.21)
    p[:,i,0]+=zone*t**1.5*(.20*np.sin(1.55*x+.43*z)+.38*(lock-.5)+.135*(x>0))
u,v,w=p[:,4].T
# Vary the width and opacity of the transition with the grain.
end=302.45-.53*np.abs(u-.8)+.78*np.sin(x*1.76+.58*z)
atten=ease((w-end+1.5)/3.55)
edge=np.interp(z,[280,285,288,291,293,295,297,299,301],[11.,10.7,9.4,7.7,6.6,4.65,3.45,1.92,.04])
near=ease((2.8-np.abs(edge-a))/2.8)
fade=zone*pale*np.maximum(atten,(.13+.54*dust**3)*near)
hue=zone*near*(1.-pale)*ease((299.-z)/3)*(.02+.32*tip**6)
col=col*(1.-fade[:,None])+fade[:,None]*[.023,.011,.01]+hue[:,None]*[.80,.72,.62]
"""Restrict each displacement to gentle bends; flag sharp tips as a group."""
def regulate(points,p,ids):
    initial=points[ids].astype(float)*1000.
    diff=p-initial
    def lengths(path):
        v=np.diff(path,axis=1)
        L=np.linalg.norm(v,axis=2)
        b=np.sum(v[:,1:]*v[:,:-1],axis=2)/(L[:,1:]*L[:,:-1])
        return L,b.min(1)
    base,c=lengths(initial)
    work=p.copy()
    for j in range(8):
        L,b=lengths(work)
        bad=(b<np.minimum(c-.003,.78)) | np.any((L/base<.63) | (L/base>1.38),axis=1)
        if not np.any(bad):break
        diff[bad]*=.6
        work[bad]=initial[bad]+diff[bad]
    work[bad]=initial[bad]
    return work
p=regulate(points,p,ids)
points[ids,2:]=p[:,2:]*.001
rgba[ids,:3]=np.clip(col,0.,1.)
o.data.attributes['position'].data.foreach_set('vector',points.ravel())
o.data.attributes['root_tint'].data.foreach_set('color',rgba.ravel())
o.data.update_tag();o.update_tag();bpy.context.view_layer.update()
