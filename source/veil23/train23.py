"""Train 23. Apply once via runpy.run_path to the unposed Lid motion study.
The centerline, surface attachments and pigment are left intact. Work in
evaluated millimetres, then map deltas back through the local hair frames.
"""
def _train23():
    import bpy
    import numpy as np
    ob=bpy.data.objects['Combed undercoat and guard hairs']
    coat=ob.data
    def attr(d,k,n):
        a=d.attributes[k].data
        buf=np.empty((len(a),n),'f')
        a.foreach_get('vector',buf.ravel())
        return buf
    def points(d):
        return attr(d,'position',3).reshape(-1,5,3)
    def live():
        return points(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    def fade(x):
        x=np.clip(x,0.,1.)
        return x*x*(3.-2.*x)
    def shape(p):
        v=np.diff(p,axis=1)
        l=np.linalg.norm(v,axis=2)
        c=np.sum(v[:,1:]*v[:,:-1],axis=2)/np.maximum(1.e-15,l[:,1:]*l[:,:-1])
        return c,l
    raw=points(coat)
    orig=live()
    uv=attr(coat,'surface_uv_coordinate',2)
    # The posterior UV island spans both sides of the curved tip.
    ids=np.flatnonzero((uv[:,1]>.843)&(orig[:,0,1]>.242)&(raw[:,0,1]>.234))
    assert 34000<len(ids)<48000, 'Expected the neutral V23 study'
    p=orig[ids].astype('d')*1000.
    root=p[:,0]
    x,y,z=root.T
    v=uv[ids,1].astype('d')
    old=p-p[:,:1]
    origlen=shape(old)[1].sum(axis=1)
    rng=np.random.default_rng(136249)
    def noise():return rng.normal(size=len(v)).clip(-2.4,2.4)
    # Tuft fields are continuous across the UV seam. Distort the coordinates
    # to give the locks irregular spacing along the sweep of the tail.
    def field(u,scale,seed):
        a=u/scale
        ijk=np.floor(a).astype(int)
        f=fade(a-ijk)
        lut=np.random.default_rng(seed).normal(size=(43,43,43)).clip(-2.1,2.1)
        result=np.zeros(len(a))
        for offset in np.ndindex(2,2,2):
            i,j,k=((ijk+offset)%43).T
            result+=lut[i,j,k]*np.prod(np.where(offset,f,1.-f),axis=1)
        return 1.32*result
    flow=root.copy()
    flow[:,0]+=.24*z+3.5*np.sin(.10*y)
    flow[:,1]-=.39*x+3.*np.sin(.14*z)
    flow[:,2]+=.27*y-.19*x
    wide=field(flow,24,118)
    lock=field(flow,11.7,223)
    fan=field(flow,14.8,802)
    fray=field(flow,6.8,430)
    roll=field(flow,19.2,324)
    ramp=fade((v-.843)/.034)*fade((y-242.)/30.)
    bend=fade((v-.878)/.055)
    hook=fade((v-.937)/.036)
    out=fade((y-383.)/37.)*fade((x-50.)/49.)
    top=fade((z-52.)/35.)
    low=fade((45.-z)/23.)
    # Keep a soft undercoat between the more conspicuous outer locks.
    tier=rng.random(len(v))
    fly=(tier>.936)
    main=(tier<.785)
    amount=ramp*np.where(main,.82+.27*rng.random(len(v)),np.where(fly,1.13,.11+.13*rng.random(len(v))))
    amount*=.48+.52*fade((origlen-14.+hook*8.)/16.)
    phase=(.059*y-.022*x+.025*z)
    t=np.arange(5)[None,:]/4.
    arc=np.sin(np.pi*t)*t**.72
    end=t**1.52
    # A broad sweep through the shaft, peeling into lighter, broken ends.
    length=.145+.078*wide+.095*lock+.048*fray+.071*noise()+.115*fly
    length+=hook*.67
    outer=out*(.66+.34*top)
    dx=(2.8+4.1*fan+2.8*fray+1.5*noise())+bend*(5.1+4.7*roll)
    dy=(3.1+2.2*lock+2.8*roll+1.4*noise())+bend*(1.8+4.7*fan)
    dz=(-2.8+3.5*roll+3.1*lock+1.2*noise())-3.7*bend
    # Fan long dark feathers along the outside of the bend; the short
    # terminal curl remains visible from three-quarter and rear views.
    crest=np.exp(-((z-49.)/18.)**2)
    plume=out*(20.+14.6*crest+6.6*wide+8.3*lock+3.9*fray+6.9*fly)
    # Drape the longer outer ribbons towards the ground with a shared,
    # curving profile, while a few low wisps slip free beside them.
    rim=fade((y-385.)/31.)*fade((x-48.)/40.)
    fall=rim*(17.3+14.*top+8.4*roll+3.7*fray+3.*noise()-7.1*low)
    dz-=fall
    dx-=rim*4.
    dy-=2.1*rim*top
    dy+=plume
    dx+=hook*(11.1+4.8*lock)
    dy-=hook*(9.4+5.3*roll)
    dz+=outer*(4.*fan-6.3*top+3.6*low)-hook*(8.6+3.2*fan)
    # Crown loft in front of the returning tip. Relax the lower train
    # so that gravity and the floor keep it narrower near the ground.
    loft=fade((v-.854)/.03)*(1.-fade((v-.910)/.026))*top
    dz-=fade((v-.886)/.023)*(1.-fade((v-.932)/.018))*top*4.8
    dz+=loft*(-4.6+1.5*fan+1.2*np.sin(phase))-5.2*fade((v-.951)/.021)
    lift=(1.8+2.6*roll+1.8*fray+5.9*outer)*(.26+.74*top)
    delta=old*length[:,None,None]*t[:,:,None]**.49
    delta[:,:,0]+=dx[:,None]*end+(.2+2.7*fan[:,None])*arc
    delta[:,:,1]+=dy[:,None]*end+(1.3+2.8*lock[:,None])*arc
    delta[:,:,2]+=dz[:,None]*end+lift[:,None]*arc+fall[:,None]*(end-t**2.17)
    delta*=amount[:,None,None]
    # A bounded stroke avoids converting short velvet to isolated needles.
    topmove=np.linalg.norm(delta,axis=2).max(1)
    limit=np.minimum(59.,origlen*2.03)
    delta*=(1.+(topmove/limit)**6)[:,None,None]**(-1./6.)
    # Keep the bend over the top of the shaft soft. Its upper arc should
    # not fight the upward hook of the core when read in silhouette.
    crestline=fade((z-54.)/34.)*fade((y-316.)/52.)
    crestline*=1.-fade((y-397.)/30.)
    crestline=np.maximum(crestline,fade((v-.935)/.025)*fade((z-76.)/13.))
    delta*=1.-.64*crestline[:,None,None]
    delta[:,:,2]-=crestline[:,None]*(1.8+2.7*hook[:,None])*t**1.83
    # A surface check is important where the train returns on itself.
    # Keep any long silk from passing through the inside of the curl.
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    skin=bpy.data.objects['Feline skin'].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tree=BVHTree.FromPolygons([v.co for v in skin.vertices],[tuple(face.vertices) for face in skin.polygons])
    def clear(a):
        def sample(q):
            r=Vector(q)
            near,n,_,_=tree.find_nearest(r)
            return (r-near).dot(n)*1000.,*n
        return np.asarray([sample(q) for q in (.001*a[:,1:]).reshape(-1,3)]).reshape(-1,4,4)
    initial=clear(p)
    outward=initial[:,0,1:]
    vel=np.sum(delta*outward[:,None],axis=2)
    original_height=np.sum(old*outward[:,None],axis=2)
    # Redirect only fibres headed into the base surface. The small
    # opening is deliberately less than the depth of the undercoat.
    missing=np.maximum(0.,t*2.-vel-original_height)
    delta+=outward[:,None]*missing[:,:,None]
    # Preserve an asymptotic gap above the studio floor, including loose
    # ends. Ease the fall without giving every grounded strand the same cut.
    target=p+delta
    a=target[:,:,2]
    near=a<5.
    # A little more room before the outer bend for the tail-lift pose.
    pad=.33+.47*rng.random(len(v))[:,None]+1.14*fade((.895-v[:,None])/.01)
    target[:,:,2]=np.where(near,pad+(5.-pad)*np.exp(np.minimum(0.,(a-5.)/(5.-pad))),a)
    # Preserve the natural outward first tangent. Reject self-folded
    # or visibly overextended variations by locally backing off the stroke.
    for _ in range(14):
        c,l=shape(target)
        bad=(c.min(1)<.22)|(l.min(1)<.56)|(l.sum(1)>87.)
        if not bad.any():break
        target[bad]=p[bad]+.72*(target[bad]-p[bad])
    # Bend away from the local cage. Drop a stroke if it would kink the
    # strand or punch through an adjacent part of the changing surface.
    k=np.arange(len(v))
    for iteration in range(6):
        hit=clear(target[k])
        under=hit[:,:,0]<.035
        if not under.any():break
        rows=under.any(1)
        if iteration<5:
            offset=np.where(under,.39-hit[:,:,0],0.)[:,:,None]*hit[:,:,1:]
            target[k,1:]+=offset
        else:
            target[k[rows]]=p[k[rows]]
        k=k[rows]
    c,l=shape(target)
    bad=(c.min(1)<.20)|(l.min(1)<.55)|(l.sum(1)>90.)
    target[bad]=p[bad]
    # Cardinal splines can overshoot below their lowest control point.
    # Check the equivalent cubic Bezier hull, including the incoming
    # handle of the penultimate control. Keep the rail clear of z=0.
    zt=target[:,:,2]
    for _ in range(4):
        slope=np.gradient(zt,axis=1)
        slope[:,[0,-1]]*=.5
        low=np.minimum(zt[:,:-1]+slope[:,:-1]/3.,zt[:,1:]-slope[:,1:]/3.)
        bump=np.maximum(0.,.27-low)
        zt[:,1:]+=np.maximum(bump,np.pad(bump[:,1:],((0,0),(0,1))))
    # The surface-deform modifier changes local orientation at each root.
    A=old
    B=1000.*(raw[ids].astype('d')-raw[ids,:1])
    U,_,Vt=np.linalg.svd(A.transpose(0,2,1)@B)
    U[np.linalg.det(U@Vt)<0,:,-1]*=-1
    R=U@Vt
    revised=raw.copy()
    revised[ids,1:]+=((target[:,1:]-p[:,1:])@R*.001).astype('f')
    assert np.array_equal(raw[:,0],revised[:,0])
    def apply(q):
        coat.attributes['position'].data.foreach_set('vector',q.ravel())
        coat.update_tag()
        ob.update_tag()
        bpy.context.view_layer.update()
    try:
        apply(revised)
        post=live()
        actual=post[ids]*1000.
        c,l=shape(actual)
        assert np.isfinite(actual).all() and c.min()>.15
        assert np.array_equal(points(coat),revised)
        assert np.abs(post[:,0]-orig[:,0]).max()<1.e-7
        error=np.linalg.norm(actual-target,axis=2).max()
        print('TRAIN23',len(ids),'max frame error mm',error,'height mm',actual[:,:,2].min(),'min cos',c.min(),'longest',l.sum(1).max(),'under 1mm',int((actual[:,:,2].min(1)<1).sum()),'length mm',np.round(np.percentile(l.sum(1),[5,50,95]),2),flush=True)
        assert error<.03 and actual[:,:,2].min()>.26
    except Exception:
        apply(raw)
        raise
_train23()
