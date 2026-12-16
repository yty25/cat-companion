"""Loose white nap underneath the whisker pads. Keep the first two controls.
Run on neutral Glass 33, before posing. Returns ids and report without saving.
All design coordinates are in millimetres in the neutral evaluated groom.
"""
import bpy
import numpy as np


def _pad():
    fur=bpy.data.objects['Combed undercoat and guard hairs']
    skin=bpy.data.objects['Feline skin']
    assert fur.data.surface==skin and not any(m.type=='ARMATURE' for m in skin.modifiers)
    def read(data,att='position',stride=3,prop='vector'):
        attr=data.attributes[att].data
        v=np.empty((len(attr),stride),np.float32)
        attr.foreach_get(prop,v.ravel())
        return v
    def actual():
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        return read(fur.evaluated_get(dg).data).reshape(-1,5,3)
    def replace(raw):
        fur.data.attributes['position'].data.foreach_set('vector',raw.ravel())
        fur.data.update_tag()
        fur.update_tag()
        return actual()
    def ease(u):
        u=np.clip(u,0.,1.)
        return u*u*(3.-2.*u)
    def measure(a):
        d=np.diff(a,axis=1)
        L=np.linalg.norm(d,axis=2)
        return L,np.min(np.sum(d[:,1:]*d[:,:-1],axis=2)/(L[:,1:]*L[:,:-1]),axis=1)
    raw=read(fur.data).reshape(-1,5,3)
    uv=read(fur.data,'surface_uv_coordinate',2)
    col=read(fur.data,'root_tint',4,'color')
    before=actual()
    x,y,z=(before[:,0]*1000).T
    k=np.flatnonzero((z>240.)&(z<254.)&(y<-242.)&(abs(x)<35.)&(col[:,:3].min(1)>.56))
    src=before[k].astype(float)*1000.
    x,y,z=src[:,0].T
    X,Y,Z=src[:,-1].T
    L,c=measure(src)
    length=L.sum(axis=1)
    side=np.sign(x)
    u=abs(x)
    # Preserve the philtrum and short guard band along the upper lip.
    a=ease((z-240.)/1.7)*ease((254.-z)/5.)*ease((-y-242.)/7.)
    a*=ease((u-3.2)/5.)*ease((34.8-abs(X))/5.)*ease((length-2.2)/2.2)
    a*=ease((side*(X-x)-1.)/2.)*ease((z-Z+1.)/2.8)
    rng=np.random.default_rng(19744332)
    jitter=lambda:rng.normal(0.,1.,len(k)).clip(-2.5,2.5)
    # Let the down under the whisker rows fade into the longer cheek nap.
    # A few airy guards carry past the lower margin without a shared curl.
    r=rng.random(len(k))
    guard=r>.917
    drift=.19*np.sin(x*.58+(z-244.)*.42)+.12*np.sin(y*1.21-.23*x+.35*z)
    margin=ease((249.-Z)/6.)
    # Hand-set soft swells along the lower boundary. Avoid evenly spaced teeth.
    dip=.53*np.exp(-((X+16.2)/3.7)**2)+.81*np.exp(-((X-19.)/4.2)**2)
    dip+=.38*np.exp(-((X+25.1)/4.3)**2)+.28*np.exp(-((X-12.5)/2.1)**2)
    drift+=.16*np.sin(.91*x-.33*z-.45*y)
    dx=.31+.52*jitter()+drift+.19*margin+guard*(1.72+.53*jitter())
    dz=-.12-(.42+dip)*margin-.81*jitter()+drift-guard*(1.42+.66*jitter())
    dy=-.29-.34*jitter()-.22*margin-guard*(.67+.39*jitter())
    d=np.zeros_like(src)
    d[:,4]=np.stack([side*dx,dy,dz],axis=1)
    d[:,2]=d[:,4]*.237
    d[:,3]=d[:,4]*.605
    d[:,3,1]-=.054+.044*jitter()
    d[:,3,2]+=.061*jitter()
    a*=np.where(r<.11,.14,1.)
    d*=a[:,None,None]
    # Protect tangent continuity and bound the extra length of a guard.
    for _ in range(8):
        new,curve=measure(src+d)
        ratio=new/L
        span=new.sum(1)/length
        bad=(ratio.min(1)<.82)|(ratio.max(1)>1.82)|(span>np.where(guard,1.47,1.35))|(span<.89)|(curve<np.minimum(c-.004,.84))
        if not bad.any():break
        d[bad]*=.79
    d[bad]=0.
    active=(np.linalg.norm(d[:,4],axis=1)>.075)
    active &= (np.abs(src[:,:,0]).max(1)<35.)&(np.abs((src+d)[:,:,0]).max(1)<34.98)
    ids=k[active]
    left=src[active]
    delta=d[active]
    # Map the offsets back through the local surface attachment.
    u=left-left[:,:1]
    r=raw[ids].astype(float)*1000.
    U,_,V=np.linalg.svd(u.transpose(0,2,1)@(r-r[:,:1]))
    U[np.linalg.det(U@V)<0,:,-1]*=-1
    work=raw.copy()
    work[ids,2:]+=(delta[:,2:]@(U@V)*.001).astype(np.float32)
    assert np.array_equal(raw[:,:2],work[:,:2]) and np.isfinite(work).all()
    assert np.array_equal(np.flatnonzero(np.any(work!=raw,axis=(1,2))),ids)
    try:
        after=replace(work)
        assert np.array_equal(before[:,:2],after[:,:2])
        assert np.array_equal(read(fur.data,'surface_uv_coordinate',2),uv)
        assert np.array_equal(read(fur.data,'root_tint',4,'color'),col)
        amended=after[ids].astype(float)*1000.
        assert np.abs(amended-left-delta).max()<.03
        reach=np.linalg.norm(amended[:,-1]-left[:,-1],axis=1)
        new,cs=measure(amended)
        ratio=new.sum(1)/length[active]
        report=dict(changed=int(len(ids)),tip_median_mm=float(np.median(reach)),tip_p95_mm=float(np.quantile(reach,.95)),tip_max_mm=float(reach.max()),min_length_ratio=float(ratio.min()),max_length_ratio=float(ratio.max()),min_cos=float(cs.min()),min_original_length_mm=float(length[active].min()),max_root_z_mm=float(left[:,0,2].max()))
        return ids,report
    except BaseException:
        replace(raw)
        raise


ids,report=_pad()
