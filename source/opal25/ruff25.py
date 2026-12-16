"""Willow 24 | free-point pass for the white bib. Run once on the neutral
master before posing. No principal mesh, material, UV or follicle changes.
Only Blender and its bundled NumPy are used. Distances below are in mm.
"""
def _ruff25():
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
    upper=np.maximum(raw[:,0,2]*1000.,Z)
    extent=np.linalg.norm(before[:,-1]-before[:,0],axis=1)*1000.
    # Short chin fur, face, forelegs and the coloured mantle stay intact.
    band=ease((230.6-upper)/7.)*ease((Z-133.)/27.)*ease((-Y-112.)/22.)
    band*=ease((94.-abs(X))/14.)*ease((tint[:,0]-.46)/.28)*ease((extent-17.)/16.)
    ids=np.flatnonzero(band>.004)
    assert 18000<len(ids)<64000
    source=before[ids].astype('d')*1000.
    x,y,z=source[:,0].T
    d=source-source[:,:1]
    dx,dy,dz=d[:,-1].T
    L=extent[ids]
    n=len(ids)
    rng=np.random.default_rng(423576)
    def jitter():return rng.standard_normal(n).clip(-2.15,2.15)
    def random():return rng.random(n)
    tier=random()
    guards=tier>.929
    body=tier<.754
    alpha=band[ids]*np.where(body,.84+.19*random(),np.where(guards,.68,.12+.09*random()))
    sign=np.tanh(x/25.)
    lateral=ease((abs(x)-40.)/31.)
    top=ease((z-174.)/35.)

    t=np.array([0.,.25,.5,.75,1.])[None]
    end=t**1.58
    bend=np.sin(np.pi*t)*t**.77
    # A strand belongs to an overlapping shelf of coat, and a smaller lock
    # running on a bias through the shelf. The underlayer stays much looser.
    rho=x+.46*sign*(y+193.)+.24*sign*(z-196.)
    rho+=1.15*jitter()+2.05*np.sin(.098*x+.123*z)+1.63*np.cos(.073*y-.109*x)
    rho+=.18*dx
    # Unequal partings. Length, lateral swing and depth vary independently.
    cuts=np.array([-145,-119,-103,-97,-86,-77,-71,-56,-46,-37,-31,-14,-6,4,
                      15,23,34,48,54,68,79,87,99,116,143.])
    ii=np.searchsorted(cuts[1:-1],rho)
    half=.5*(cuts[ii+1]-cuts[ii])
    middle=cuts[ii]+half
    u=np.clip((rho-middle)/half,-1.,1.)
    def guide():return rng.normal(size=len(cuts)).clip(-1.8,1.8)[ii]
    group=guide()
    sway=guide()
    depth=guide()
    angle=.056*z+.032*y-.075*middle
    breaker=.7*np.sin(.102*x+.077*z+.22*group)+.55*np.cos(.083*z-.095*y)
    # Long loose feathers overlapping beneath shorter shoulder locks.
    c=np.array([
        # x    z   width  height    sweep  relief  drape  arc
        [-75,215,10,13,-7,  3,  8,-3],[-60,213,10,11,-9, 6, -5,-5],
        [-47,221,11,10,-6, 4,-10, 2],[-34,217, 8,12,-7, 8,  9,-3],
        [-20,214, 8,12,-3, 3, -6, 3],[ -8,216, 9,12, 5, 6, 12,-3],
        [  7,213, 8,11,-6,-2,  5, 4],[ 18,218, 9,13, 1, 6, 10, 4],
        [ 31,211, 8,13, 7, 0, -6,-1],[ 45,218,12,11, 9, 7,  4, 2],
        [ 60,218,11,10,12, 1,-11, 3],[ 72,212,11,11, 2, 6, -3, 5],
        [-71,196, 8,14,-3, 0, -7, 2],[-58,192,13,16,-2, 8, 13, 2],
        [-40,192,10,15, 5,-1, -9, 3],[-25,193, 9,14,-7, 5, 8,-2],
        [-12,190, 9,12,-3, 4,  6, 4],[  2,192, 8,11,-5, 7, -5, 2],
        [ 12,193, 8,14, 4, 2, 10,-1],[ 26,194,10,14, 4, 5,  8, 2],
        [ 42,192,10,13, 9, 1, -8, 6],[ 58,197,12,10, 5, 9,  6,-4],
        [ 71,193,10,13, 9, 3, -8, 2],[-43,170,13,13,-3, 5, 6,  1],
        [-21,166,10,15, 5, 6, -7, 3],[ -6,169,13,14,-4, 1, 9,  -1],
        [  9,169, 9,11,-6, 8,  5, 3],[ 20,171,11,12, 6, 7,-6,   1],
        [ 36,172,12,12,-4, 1, 3,  -3],[ 53,177, 9,14, 1, 2,-8,   3]
    ],float)
    # Smooth interpolation, with direction drawn from the closest locks.
    blend=np.zeros((n,5))
    xp=x+1.34*jitter();zp=z+1.53*jitter()
    for xx,zz,w,h,sw,fr,down,arc in c:
        a=(xp-xx+.21*(zp-zz)*np.tanh(xx/35.))/w
        b=(zp-zz)/h
        q=np.exp(-1.53*(a*a+b*b))
        blend[:,0]+=q
        blend[:,1]+=q*(sw-.53*a*w)
        blend[:,2]+=q*fr
        blend[:,3]+=q*(down-2.*abs(a))
        blend[:,4]+=q*arc
    sweep,loft,drop,curl=(blend[:,1:]/(.27+blend[:,:1])).T
    # Diverge at the top of the breast, then sweep in slightly underneath.
    sweep+=2.5*sway+1.3*breaker+2.*np.sin(angle)-.63*half*u
    loft+=2.05*depth+2.6*np.sin(angle*1.8)-1.6*u*u
    drop+=3.8*group+2.8*breaker+2.1*np.sin(.37*middle-.052*y)
    # Off-axis, shallow fold below the chin. Keep the upper lip of this
    # parting full so its shadow fades before reaching the muzzle.
    split=x+1.8+.18*(z-209.)+.072*dx
    space=bell(split/6.)*bell((z-210.)/15.)
    sweep+=2.7*space*np.tanh(split/2.)
    loft-=3.5*space
    drop-=2.6*space
    sweep-=sign*(.5+2.6*(1.-top))*(1.-lateral)
    sweep+=sign*lateral*(.7+1.8*np.cos(.24*y+.09*z))
    spread=1.-.5*ease((abs(x+dx)-85.)/14.)
    # A second fine break runs obliquely across the broad parting.
    phi=.63*rho+.79*np.sin(.16*z-.14*x)+.13*z
    scallop=np.sin(phi)+.32*np.cos(1.41*phi)
    sweep+=1.66*scallop+1.*jitter()
    loft+=1.78*np.cos(phi)+.95*jitter()
    drop+=2.95*scallop+1.4*jitter()
    drop+=guards*(4.+4.*random())
    sweep+=guards*(2.75*jitter()+sign*2.3)
    swing=curl+1.9*np.sin(angle)+.81*jitter()
    lift=1.8+.27*loft+1.35*np.cos(phi*.74)+.76*jitter()
    delta=np.empty_like(d)
    delta[:,:,0]=(sweep*spread)[:,None]*end+(swing*spread)[:,None]*bend
    delta[:,:,1]=-loft[:,None]*end-lift[:,None]*bend
    delta[:,:,2]=-drop[:,None]*end+(1.1*breaker+.74*sway)[:,None]*bend
    delta*=alpha[:,None,None]
    delta[:,1]*=.33
    # Let some of the long shoulder cover slip over its neighbouring fan.
    # These vary in reach independently from the undercoat. Seeded, narrow
    # guides are deliberately staggered in depth rather than mirrored.
    fs=ease((abs(x)-34.)/24.)*ease((z-163.)/20.)
    wing=tier>.52
    offset=x+.28*(y+173.)*sign+.21*(z-204.)*sign+1.5*jitter()
    q=.255*offset+.107*z+.97*np.sin(.13*offset-.062*z)
    narrow=np.maximum(0.,np.cos(q))**2
    narrow2=np.maximum(0.,np.sin(q*1.72+.13*y))**3
    wisps=band[ids]*fs*wing*(.91*narrow+.30*narrow2)
    bow=np.sin(3.7*t)*t**.55

    # A few long pale locks bow sideways, tapering into fine broken ends.
    delta[:,:,0]+=(wisps*sign*(7.2+1.8*jitter()))[:,None]*bend
    delta[:,:,0]+=(wisps*sign*(3.1+5.5*np.sin(.12*y)+1.5*jitter()))[:,None]*end
    delta[:,:,1]-=(wisps*(6.7+2.9*jitter()))[:,None]*end
    delta[:,:,2]+=(wisps*(6.2+11.*np.sin(.070*y+.118*x)+2.7*jitter()))[:,None]*end
    # Counter the rounded, continuous edge on the lower shoulder.
    hem=band[ids]*fs*ease((abs(x+dx)-67.)/25.)*(1.-.8*narrow)
    delta[:,:,0]-=(hem*sign*(4.2+1.67*np.sin(.16*z)))[:,None]*end
    delta[:,:,2]+=(hem*(5.6-8.3*np.sin(1.45*q)))[:,None]*end
    # Short upper ribbons drape across the broader folds, then separate
    # near the sternum, visible as a soft change of direction rather than
    # another long vertical parting.
    throat=top*bell((x+3.)/34.)*band[ids]*body
    slip=throat*(.31+.69*np.sin(.19*x+.24*z+.14*y)**2)
    delta[:,:,0]+=(slip*(2.65+2.8*breaker))[:,None]*bow
    delta[:,:,1]-=(slip*(1.7+1.25*breaker))[:,None]*bend
    delta[:,:,2]-=(slip*(2.9*np.cos(.31*x-.24*z)+1.1*jitter()))[:,None]*end
    # A few long groups collect and overlap across the sternum. Their
    # unequal lean opens a short, off-centre part, as on the upright cat.
    zfront=source[:,:,2]
    gx=source[:,:,0]
    plane=source[:,:,1]
    track=gx+.21*(zfront-182.)*np.tanh(gx/33.)+.075*(plane+182.)
    track+=2.05*np.sin(.12*zfront+.063*gx)+jitter()[:,None]*.78
    chest=ease((69.-abs(x))/26.)*ease((z-161.)/25.)*band[ids]
    front=chest[:,None]*(.94-.69*guards[:,None])*(.35+.65*body[:,None])*t**1.24
    separation=track-(.085*(zfront-206.)+3.3)
    gap=bell(separation/6.7)*bell((zfront-183.)/24.)
    delta[:,:,0]+=front*gap*np.tanh(separation/2.)*5.5
    delta[:,:,1]+=front*gap*4.1
    for at,w,lower,h,lean,depth,tip in [
        (-48,6.7,162,28,-4.,4.5,6.),(-32,6.4,188,26,-2.5,4.7,-4.4),
        (-22,5.5,162,29, 2.8,7.7,6.7),(-7,6.2,178,31,-4.6,6.5,8.7),
        (14,5.8,167,32,2.7,7.2,7.3),(25,5.1,188,22,4.3,4.5,-3.2),
        (37,7.3,175,29,-1.4,6.9,6.1),(56,6.2,172,24,3.1,5.8,-2.4)]:
        where=track-at-lean*.24*np.cos(.115*zfront)
        g=front*bell(where/w)*bell((zfront-lower)/h)
        delta[:,:,0]+=g*(lean-.97*where)
        delta[:,:,1]-=g*depth
        delta[:,:,2]-=g*tip
    peak=np.linalg.norm(delta,axis=2).max(1)
    limit=np.minimum(18.,L*.4)
    delta*=(1.+(peak/limit)**5)[:,None,None]**(-.2)
    # Back off locally if a lock crosses a fold in the chest mesh or
    # changes tangent direction too abruptly. Existing roots stay fixed.
    skin=bpy.data.objects['Feline skin'].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tree=BVHTree.FromPolygons([v.co for v in skin.vertices],[tuple(f.vertices) for f in skin.polygons])
    def clearance(a):
        def gap(p):
            v=Vector(p)
            q,no,_,_=tree.find_nearest(v)
            return 1000.*(v-q).dot(no)
        return np.asarray([gap(p) for p in (a[:,1:]*.001).reshape(-1,3)]).reshape(-1,4)
    clear=clearance(source)
    ids2=np.arange(n)
    for it in range(7):
        target=source[ids2]+delta[ids2]
        cos,l=metrics(target)
        bad=(cos.min(1)<.36)|(l.min(1)<.53)
        bad|=(clearance(target)<np.minimum(.018,clear[ids2]-.002)).any(1)
        ids2=ids2[bad]
        if not len(ids2):break
        delta[ids2]*=.51
    delta[ids2]=0.
    # Repair the few pre-existing hairs that curl into the body, keeping
    # the same attachment. If that would introduce a kink, leave the
    # entire original strand untouched and exempt it from the edit.
    kk=np.flatnonzero((clear<.065).any(1))
    for attempt in range(3):
        if not len(kk):break
        for i in kk:
            for j in range(1,5):
                p=Vector((source[i,j]+delta[i,j])*.001)
                q,no,_,_=tree.find_nearest(p)
                dep=(p-q).dot(no)*1000.
                if dep<.04:delta[i,j]+=(.12-dep)*np.asarray(no)
        co,le=metrics(source[kk]+delta[kk])
        bad=(co.min(1)<.36)|(le.min(1)<.53)
        delta[kk[bad]]=0.
        kk=kk[~bad]
        kk=kk[(clearance(source[kk]+delta[kk])<.017).any(1)]
    delta[kk]=0.
    # Undo the evaluated surface rotation of each fibre without changing
    # its UV coordinates or using temporary meshes.
    rest=1000.*(raw[ids].astype('d')-raw[ids,:1])
    U,S,Vt=np.linalg.svd(d.transpose(0,2,1)@rest)
    U[np.linalg.det(U@Vt)<0.,:,-1]*=-1.
    R=U@Vt
    revised=raw.copy()
    revised[ids,1:]+=((delta[:,1:]@R)*.001).astype('f')
    def apply(p):
        data.attributes['position'].data.foreach_set('vector',p.ravel())
        data.update_tag()
        coat.update_tag()
        bpy.context.view_layer.update()
    try:
        apply(revised)
        updated=actual()
        final=updated[ids]*1000.
        assert np.array_equal(pts(data),revised)
        assert np.array_equal(raw[:,0],revised[:,0]) and np.max(abs(before[:,0]-updated[:,0]))<1.e-7
        assert np.array_equal(uv,read(data,'surface_uv_coordinate',2))
        assert np.array_equal(tint,read(data,'root_tint',4,'color'))
        assert np.isfinite(updated).all() and metrics(updated)[0].min()>0
        assert np.max(np.linalg.norm(final-source-delta,axis=2))<.04
        print('RUFF25',np.any(revised!=raw,axis=(1,2)).sum(),'modified, tip change mm',
              np.round(np.percentile(np.linalg.norm(final[:,-1]-source[:,-1],axis=1),[50,95,100]),3),
              'max height mm',upper[ids].max(),'unmodified',np.all(revised[ids]==raw[ids],axis=(1,2)).sum(),flush=True)
    except Exception:
        apply(raw)
        raise
_ruff25()
