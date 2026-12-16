"""Dry winter ruff. Shape the two distal controls of long white fibres only.
Run on neutral Lace 32, before posing. Returns ids and report without saving.
All design coordinates are in millimetres in the neutral evaluated groom.
"""
import bpy
import numpy as np


def _bib():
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
    k=np.flatnonzero((z>143.)&(z<228.)&(y<-122.)&(col[:,:3].min(1)>.52))
    src=before[k].astype(float)*1000.
    x,y,z=src[:,0].T
    X,Y,Z=src[:,-1].T
    L,c=measure(src)
    length=L.sum(axis=1)
    a=ease((z-143.)/10.)*ease((228.-z)/13.)*ease((-y-122.)/25.)*ease((209.-Z)/26.)
    a*=ease((length-26.)/16.)*ease((z-Z-16.)/12.)*ease((col[k,:3].min(1)-.52)/.14)
    # Taper the reach as the coat rolls around the sides.
    side=ease((np.abs(X)-48.)/48.)
    sx=np.sign(X)
    # Open irregular vertical partings. Follow each local lock rather than
    # forcing a common radial origin on both halves of the chest.
    rng=np.random.default_rng(130982)
    jitter=lambda:rng.normal(0.,1.,len(k)).clip(-2.,2.)
    phase=1.36*np.sin(.078*Z+.051*X-.036*Y)+.88*np.sin(.166*Z-.083*X)
    u=.94*X+.06*src[:,3,0]+sx*(Z-143.)*.136+phase+.45*jitter()
    centres=np.array([-112.,-98.,-89.,-76.,-58.,-46.,-29.,-18.,-4.,13.,23.,39.,56.,65.,80.,91.,105.,119.])
    loft=np.array([.5,2.,4.,8.,3.,7.,6.,2.,10.,2.,6.,5.,10.,3.,6.,3.,6.,2.])
    fall=np.array([-1.,3.,-2.,6.,-2.,3.,6.,-.8,7.,.4,4.,6.,2.,-2.,5.,0.,4.,1.])
    lean=np.array([0.,2.,4.,-1.,2.,-2.,1.,-4.,3.,-4.,1.,-3.,-3.,-2.,-4.,0.,-4.,0.])
    l=np.clip(np.searchsorted(centres,u),1,len(centres)-1)
    lo,hi=centres[l-1],centres[l]
    t=np.clip((u-lo)/(hi-lo),0.,1.)
    blend=ease((t-.425)/.15)
    axis=lo+(hi-lo)*blend
    interp=lambda p:p[l-1]*(1.-blend)+p[l]*blend
    core=.5+.5*np.cos(t*(2.*np.pi))
    # Leave down between the clumps and vary a few sparse outer guard tips.
    role=rng.random(len(k))
    a*=np.where(role<.113,.24,np.where(role>.94,.60,.98+.06*jitter()))
    drop=interp(fall)*(.67+.60*core)+2.85*core+.88*jitter()-1.2
    push=interp(loft)*(.19+1.27*core)+.49*jitter()+.71
    dx=1.14*(axis-u)+interp(lean)*(.61+.56*core)+.46*jitter()
    dx+=sx*side*push*.65
    bow=1.3*np.sin(.19*u+.06*Y)*core+.43*jitter()
    d=np.zeros_like(src)
    d[:,4]=np.stack([dx,-push*(1.-.32*side),-drop],axis=1)
    d[:,3]=d[:,4]*.47
    d[:,3,0]+=bow
    d[:,3,1]-=.32*push
    d[:,3,2]+=.51*jitter()
    d*=a[:,None,None]
    # Retain lightness of the guard hairs, cap the bend at the join.
    for _ in range(7):
        new,curve=measure(src+d)
        ratio=new/L
        span=new.sum(1)/length
        bad=(ratio.min(1)<.77)|(ratio.max(1)>1.375)|(span>1.162)|(span<.92)|(curve<np.minimum(c-.005,.70))
        if not bad.any():break
        d[bad]*=.76
    d[bad]=0.
    active=(np.linalg.norm(d[:,4],axis=1)>.21)
    # Avoid the short transition to the forelegs. Fibres pointing back
    # towards a forearm can brush the leg during neck rotation.
    active &= (Y < -132.) | (Z > 135.)
    # Two existing tips enter the left wrist. Open the curves toward
    # the chest front, keeping a small drop and their first three points.
    for index in (415074,100355,309599):
        m=np.flatnonzero(k==index)
        assert len(m)==1
        active[m]=True
        d[m]=0.
        if index==309599:
            d[m,3]=(0.45,-.86,.12)
            d[m,4]=(1.4,-1.85,.73)
        else:
            d[m,3]=(-.5,-2.7,-.3)
            d[m,4]=(-1.5,-7.1,-4.38)
    ids=k[active]
    left=src[active]
    delta=d[active]
    # Map the offsets back through the local surface attachment.
    u=left-left[:,:1]
    r=raw[ids].astype(float)*1000.
    U,_,V=np.linalg.svd(u.transpose(0,2,1)@(r-r[:,:1]))
    U[np.linalg.det(U@V)<0,:,-1]*=-1
    work=raw.copy()
    work[ids,3:]+=(delta[:,3:]@(U@V)*.001).astype(np.float32)
    assert np.array_equal(raw[:,:3],work[:,:3]) and np.isfinite(work).all()
    assert np.array_equal(np.flatnonzero(np.any(work!=raw,axis=(1,2))),ids)
    try:
        after=replace(work)
        assert np.array_equal(before[:,:3],after[:,:3])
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


ids,report=_bib()
