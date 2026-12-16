"""Opal 25 | natural cheek fringes. Run once on the neutral master.
No file, pose, topology, follicle or material changes. Distances in mm.
"""
def _locks26():
    import bpy
    import numpy as np
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    coat=bpy.data.objects['Combed undercoat and guard hairs']
    data=coat.data
    def read(d,k,n,prop='vector'):
        a=d.attributes[k].data
        p=np.empty((len(a),n),'f')
        a.foreach_get(prop,p.ravel())
        return p
    def pts(d):return read(d,'position',3).reshape(-1,5,3)
    def actual():return pts(coat.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    def ease(u):
        u=np.clip(u,0.,1.)
        return u*u*(3.-2.*u)
    def bell(u):return np.exp(-u*u)
    def metrics(p):
        e=np.diff(p,axis=1)
        lengths=np.linalg.norm(e,axis=2)
        cos=np.sum(e[:,1:]*e[:,:-1],axis=2)/np.maximum(lengths[:,:-1]*lengths[:,1:],1.e-15)
        return cos,lengths
    raw=pts(data)
    uv=read(data,'surface_uv_coordinate',2)
    tint=read(data,'root_tint',4,'color')
    before=actual()
    X,Y,Z=before[:,0].T*1000.
    extent=np.linalg.norm(before[:,-1]-before[:,0],axis=1)*1000.
    lateral=np.minimum(abs(X),abs(raw[:,0,0])*1000.)
    orbit=np.hypot(abs(X)-19.,Z-275.5)
    # Restrict the pass to the lateral cheeks below the temples.
    band=ease((lateral-29.)/5.)*ease((orbit-14.)/5.)*ease((-Y-179.)/23.)
    band*=ease((np.minimum(Z,raw[:,0,2]*1000.)-236.)/10.)
    band*=ease((286.-Z)/12.)*ease((extent-2.4)/2.8)
    ids=np.flatnonzero(band>.003)
    assert 5000<len(ids)<82000
    source=before[ids].astype('d')*1000.
    x,y,z=source[:,0].T
    d=source-source[:,:1]
    dx,dy,dz=d[:,-1].T
    L=extent[ids]
    n=len(ids)
    rng=np.random.default_rng(358912)
    def jitter():return rng.standard_normal(n).clip(-2.15,2.15)
    def random():return rng.random(n)
    tier=random()
    guards=tier>.906
    hold=tier<.23
    left=x<0.
    sign=np.sign(x)
    a=abs(x)
    w=band[ids]
    t=np.array([0.,.25,.5,.75,1.])[None]
    end=t**1.66
    bend=np.sin(np.pi*t)*t**.76
    # Biased, locally coherent flows. Each guide has a separate reach,
    # twist and amount of clearance over the undercoat.
    fan=ease((a-32.)/21.)
    seam=bell((z-254.+.12*(a-50.))/10.)
    measure=z+.52*(a-40.)+.11*(y+227.)+1.14*jitter()
    measure+=2.*np.sin(.15*x+.084*z)+1.1*np.sin(.14*y-.08*x)
    phase=.46*measure+.69*np.sin(.155*measure+.14*x)+.4*sign
    part=np.cos(phase)+.44*np.sin(1.62*phase+.1*x)
    fringe=np.sin(phase)+.31*np.cos(1.78*phase+.082*y)
    bulge=np.cos(.21*measure+.065*x+.1*y)
    clear=np.sin(.174*measure+.107*x)
    strength=w*np.where(hold,.14+.17*random(),.81+.35*random())
    amp=strength*(.4+.6*fan)*(1.-.53*ease((z-262.)/13.))
    # A soft lift under the short malar coat, then longer relaxed
    # drapes across the side of the neck. White fibres fan out between.
    white=ease((tint[ids,0]-.39)/.25)
    hem=ease((a-36.)/18.)*seam
    drop=(1.85+1.45*part+.91*bulge+.83*jitter()+guards*3.3)
    drop+=hem*(1.65+left*1.3)-3.05*seam*(1.-fan)-2.85*white*seam
    sweep=.46+1.35*fringe+1.42*clear+.88*jitter()+2.4*seam*white
    loft=.86+1.61*part+.94*clear+.72*jitter()+1.47*seam*white
    curl=1.32+.93*fringe+.81*clear+.38*jitter()
    delta=np.empty_like(d)
    delta[:,:,0]=sign[:,None]*(sweep[:,None]*end+curl[:,None]*bend)
    delta[:,:,1]=-loft[:,None]*end-(.7+.94*fringe+.84*bulge)[:,None]*bend
    delta[:,:,2]=-drop[:,None]*end+(1.4+.69*fringe+.67*clear)[:,None]*bend
    delta*=amp[:,None,None]
    # Let several locks break off over the backing layer. Uneven burial
    # of the ends gives these clumps a natural edge across both cheeks.
    blade=np.zeros((n,3))
    for at,h,width,depth,swing,descent in [
        (-58,269,5.6,2.3,-1.9,3.5),(-54,259,4.2,3.9,-.6,4.3),
        (-47,255,4.5,2.7,2.6,2.9),(-51,246,4.6,2.9,2.8,-2.2),
        (-62,252,5.3,2.8,-2.1,4.1),(62,267,5.4,2.8,-1.7,4.1),
        (54,264,3.8,3.2,1.8,1.8),(49,258,3.6,2.1,-1.,3.9),
        (54,250,4.4,1.3,3.1,-1.8),(62,255,4.2,3.1,-2.2,3.)]:
        A=(x-at+sign*(.23*(z-h)+.13*(y+218.))+.83*jitter())/width
        B=(z-h+1.27*jitter())/8.4
        where=np.exp(-1.17*(A*A+B*B))
        blade[:,0]+=where*(sign*swing-2.19*A)
        blade[:,1]-=where*depth
        blade[:,2]-=where*(descent+1.04*B)
    delta+=blade[:,None,:]*amp[:,None,None]*(end+.35*bend)[:,:,None]
    delta[:,1]*=.46
    # Move the brown/ivory break up at the inner edge and let the dark
    # arc soften through the outer guard hairs, lower on the left.
    aa=a+.68*(dx+delta[:,-1,0])*sign
    zz=z+.68*(dz+delta[:,-1,2])
    lower=251.1-.52*(aa-39.)+.006*(aa-47.)**2
    lower-=left*(1.35+3.16*ease((aa-37.)/14.))
    lower+=1.02+.66*fringe+.73*clear+.75*jitter()
    crisp=1.-ease((aa-39.)/23.)
    fade=1.-ease((aa-56.)/18.)
    edge=ease(.5+(lower-zz)/(12.-7.*crisp))
    quiet=np.where(hold,.26,.93)
    old=tint[ids,:3].astype(float)
    color=old.copy()
    dark=bell((aa-36.)/8.5)*bell((zz-265.)/10.8)*(1.-white)
    color*=1.-((.65+.15*left)*dark)[:,None]
    warm=bell((aa-55.)/10.)*bell((zz-257.)/12.)*(1.-white)
    color*=1.+(.28*warm)[:,None]
    chest=np.array([.79,.76,.72])[None]*(1.+.066*jitter())[:,None]
    milk=fade*edge*quiet*(1.-white)
    color+=(chest-color)*milk[:,None]
    shade=bell((aa-55.)/10.)*bell((zz-248.)/8.)*(1.-edge)
    color+=(np.array([.23,.147,.11])[None]-color)*(shade*(.61+.27*left)*quiet*white)[:,None]
    paint=tint.copy()
    paint[ids,:3]=(old+(color-old)*w[:,None]).clip(.0005,1.)
    peak=np.linalg.norm(delta,axis=2).max(1)
    limit=np.minimum(10.,L*.47)
    delta*=(1.+(peak/limit)**5)[:,None,None]**(-.2)
    # Back off locally if a lock crosses a fold in the cheek mesh or
    # changes tangent direction too abruptly. Existing roots stay fixed.
    skin=bpy.data.objects['Feline skin'].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tree=BVHTree.FromPolygons([v.co for v in skin.vertices],[tuple(f.vertices) for f in skin.polygons])
    def clearance(a):
        def gap(p):
            v=Vector(p)
            q,no,_,_=tree.find_nearest(v)
            return 1000.*(v-q).dot(no)
        return np.asarray([gap(p) for p in (a[:,1:]*.001).reshape(-1,3)]).reshape(len(a),-1)
    clear=clearance(source)
    ids2=np.arange(n)
    for it in range(7):
        target=source[ids2]+delta[ids2]
        cos,l=metrics(target)
        bad=(cos.min(1)<.36)|(l.min(1)<.25)
        bad|=(clearance(target)<np.minimum(.018,clear[ids2]-.002)).any(1)
        ids2=ids2[bad]
        if not len(ids2):break
        delta[ids2]*=.51
    delta[ids2]=0.
    # If a pre-existing occluded tip is already buried, do not move it.
    # This also keeps strands on the hidden underside completely native.
    reject=(clear<.015).any(1)
    # Check the first span at its midpoint as well, where short grazing
    # strands can touch the skin between otherwise clear control points.
    for sample in (source,source+delta):
        middle=.5*(sample[:,0]+sample[:,1])
        reject|=clearance(np.stack([sample[:,0],middle],axis=1)).reshape(-1)<.004
    delta[reject]=0.
    paint[ids[reject]]=tint[ids[reject]]
    # Undo the evaluated surface rotation of each fibre without changing
    # its UV coordinates or using temporary meshes.
    rest=1000.*(raw[ids].astype('d')-raw[ids,:1])
    U,S,Vt=np.linalg.svd(d.transpose(0,2,1)@rest)
    U[np.linalg.det(U@Vt)<0.,:,-1]*=-1.
    R=U@Vt
    revised=raw.copy()
    revised[ids,1:]+=((delta[:,1:]@R)*.001).astype('f')
    def apply(p,c):
        data.attributes['root_tint'].data.foreach_set('color',c.ravel())
        data.attributes['position'].data.foreach_set('vector',p.ravel())
        data.update_tag()
        coat.update_tag()
        bpy.context.view_layer.update()
    try:
        apply(revised,paint)
        updated=actual()
        final=updated[ids]*1000.
        assert np.array_equal(pts(data),revised)
        assert np.array_equal(raw[:,0],revised[:,0]) and np.max(abs(before[:,0]-updated[:,0]))<1.e-7
        assert np.array_equal(uv,read(data,'surface_uv_coordinate',2))
        assert np.array_equal(paint,read(data,'root_tint',4,'color'))
        assert np.isfinite(updated).all() and metrics(updated)[0].min()>0
        assert np.max(np.linalg.norm(final-source-delta,axis=2))<.04
        print('LOCKS26',np.any(revised!=raw,axis=(1,2)).sum(),'modified, tip change mm',
              np.round(np.percentile(np.linalg.norm(final[:,-1]-source[:,-1],axis=1),[50,95,100]),3),
              'pigment',np.any(paint!=tint,axis=1).sum(),'unmodified',np.all(revised[ids]==raw[ids],axis=(1,2)).sum(),flush=True)
    except Exception:
        apply(raw,tint)
        raise
_locks26()
