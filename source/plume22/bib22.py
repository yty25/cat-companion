"""Recomb the white lower throat and breast of a neutral Focus 21.
Run once with runpy.run_path on the untouched armature-ready asset.
Only free control points in the approved low collar region are edited.
"""
def _bib22():
    import bpy
    import numpy as np
    ob=bpy.data.objects['Combed undercoat and guard hairs']
    coat=ob.data
    def attr(data,name,width,field='vector'):
        a=data.attributes[name].data
        v=np.empty((len(a),width),'f')
        a.foreach_get(field,v.ravel())
        return v
    def points(data):return attr(data,'position',3).reshape(-1,5,3)
    def live():return points(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    def fade(u):
        u=np.clip(u,0.,1.)
        return u*u*(3.-2.*u)
    def bell(a):return np.exp(-a*a)
    source=points(coat)
    uv=attr(coat,'surface_uv_coordinate',2)
    colors=attr(coat,'root_tint',4,'color')
    actual=live()
    roots=actual[:,0]*1000.
    x,y,z=roots.T
    strand=1000.*(actual[:,-1]-actual[:,0])
    length=np.linalg.norm(strand,axis=1)
    # Apply the vertical cutoff both before and after surface deformation.
    highest=np.maximum(z,source[:,0,2]*1000.)
    region=fade((230.97-highest)/7.8)*fade((z-108.)/35.)
    region*=fade((-y-102.)/29.)*fade((94.-abs(x))/13.)
    region*=fade((colors[:,0]-.38)/.28)*fade((length-8.)/13.)
    sel=np.flatnonzero(region>.002)
    assert (highest[sel]<231.).all()
    w=region[sel]
    x,y,z=roots[sel].T
    d=(actual[sel,1:]-actual[sel,:1])*1000.
    length=length[sel]
    n=len(sel)
    rng=np.random.default_rng(120680)
    def noise():return rng.standard_normal(n).clip(-2.39,2.39)
    def draw():return rng.uniform(0.,1.,n)
    t=np.array([.25,.50,.75,1.])[None,:]
    sign=np.tanh(x/26.)
    lateral=fade((abs(x)-39.)/39.)
    crown=fade((z-181.)/34.)
    low=fade((186.-z)/42.)
    # Signed arclength across the conical ruff, accounting for the flank.
    s=x+.34*sign*(y+186.)+.14*(z-195.)*sign
    s+=2.9*np.sin(.063*z+.073*x)-2.0*np.cos(.13*x-.058*z)
    s+=noise()*.81
    # Fine locks fall at different angles within a wider parent parting.
    # Spacing is asymmetric about the shallow split just left of the chin.
    cuts=np.array([-136,-122,-111,-101,-95,-84,-76,-65,-60,-47,-38,-30,
                   -15,-8,2,9,19,32,38,49,61,68,74,89,98,110,125,139.])
    centers=.5*(cuts[1:]+cuts[:-1])
    i=np.searchsorted(cuts[1:-1],s)
    u=np.clip((s-centers[i])/((cuts[i+1]-cuts[i])*.5),-1.,1.)
    centre=centers[i]
    axis=np.tanh(centre/26.)
    phase=.067*z-.044*y
    def guide():
        return rng.normal(size=len(centers)).clip(-1.78,1.78)[i]
    # Preserve a broad undercoat and scattered guards between the locks.
    tier=draw()
    main=tier<.73
    guard=tier>.945
    spread=np.where(main,.79+.26*draw(),np.where(guard,.65,.15+.24*draw()))
    mass=w*spread*(.52+.48*fade((length-12.)/21.))
    # Taper the bib below the widest point. Keep a few longer tips on each side.
    span=(.2+.8*fade((length-15.)/25.))
    oldx,oldy,oldz=d[:,-1].T
    dx=(-sign*lateral*(4.3+2.0*low)-.22*oldx
        +3.6*guide()+2.6*np.sin(.166*centre+phase*.57)+1.8)
    forward=2.2+4.2*guide()+1.9*np.sin(.061*centre+phase)
    # Do not push forward the existing roll directly beneath the jaw.
    apron=crown*fade((-y-190.)/16.)
    dy=-forward*(1.-.86*apron)+3.8*apron
    # Coherent fall lengths alternate with shorter sections of undercoat.
    # The lowest central locks are kept lifted clear of the forelegs.
    drop=4.+7.1*guide()+3.7*np.sin(.45*centre+phase)
    drop+=crown*(5.+2.5*bell(x/33.))-low*10.
    drop+=guard*(3.+4.*draw())+.17*(oldz+32.)
    rise=np.clip(.57*forward+1.9*guide(),-4.5,5.6)
    # Sweep the shoulder feathers in arcs with a varied break and weighted ends.
    swing=2.8*guide()+1.85*np.cos(.116*centre+.098*z)
    side=sign*lateral
    dx+=side*(.77*forward+3.7*guide())
    dy+=side*.24*swing
    lock=mass*np.where(guard,.17,1.)
    taper=1.0-u*u
    # Focus the ends towards their guides, vertically staggered across each lock.
    cross=u*(cuts[i+1]-cuts[i])*.31
    dx-=cross*(1.-.23*lateral)
    dy-=cross*side*.43
    drop+=3.8*taper-1.7
    base=mass*span
    arc=np.sin(np.pi*t)*t**.35
    end=t**1.48
    delta=np.zeros_like(d)
    delta[:,:,0]=(base*(dx+1.3*noise()))[:,None]*end+(base*(swing+side*rise*.65))[:,None]*arc
    delta[:,:,1]=(base*(dy+noise()))[:,None]*end-(base*(rise+1.1))[:,None]*arc
    delta[:,:,2]=-(base*(drop+1.55*noise()))[:,None]*end+(base*.6*rise)[:,None]*arc
    # The length of the basal segment stays near the original. Small bends run
    # across the width of a lock and end in a few softer, separated filaments.
    curl=.62*noise()+np.cos(.38*centre+.13*z)
    spring=(np.sin(5.1*t)*t**.6)
    delta[:,:,0]+=(lock*curl)[:,None]*spring
    delta[:,:,1]-=(lock*.70*curl)[:,None]*spring
    delta[:,:,2]+=(lock*.91*curl)[:,None]*spring
    # Irregular overlapping fans. Entries are local guide centres (x,z),
    # projected tips (x,z), forward reach and guide influence radius in mm.
    locks=np.array([
       [-68,220,-91,166,8,10],[-54,219,-71,183,9,9],[-39,213,-60,171,12,12],
       [-23,216,-51,188,11,10],[-12,219,-28,180,7,8],[2,216,8,173,9,8],
       [11,222,24,188,8,7],[19,213,46,174,13,11],[35,217,58,187,8,9],
       [53,213,68,169,11,12],[67,220,88,180,7,9],[76,216,96,158,5,10],
       [-71,199,-86,157,8,9],[-58,202,-74,142,10,10],[-46,197,-49,147,12,11],
       [-30,193,-50,155,7,10],[-17,197,-24,145,12,10],[-4,192,-11,155,13,8],
       [9,196,19,138,14,10],[24,199,31,157,12,10],[39,192,57,143,12,12],
       [53,198,64,155,11,9],[66,197,79,146,7,10],[76,192,91,144,6,8],
       [-60,176,-65,125,7,9],[-43,176,-57,137,13,11],[-30,177,-35,121,9,8],
       [-12,173,-31,132,12,9],[4,176,9,122,7,9],[18,170,19,113,12,10],
       [35,174,50,119,12,10],[53,178,59,139,8,10],[65,171,76,129,5,11],
       [-39,154,-44,112,11,10],[-19,157,-27,94,9,12],[-5,153,-2,107,7,8],
       [18,148,36,96,7,10],[41,151,42,108,13,9]])
    nearest=np.full(n,5.)
    index=np.zeros(n,np.int32)
    x1=x+noise()*.92
    z1=z+noise()*1.37+.064*x
    for j,(xx,zz,tx,tz,f,r) in enumerate(locks):
        metric=((x1-xx)/r)**2+((z1-zz)/(r*1.25))**2
        best=metric<nearest
        index[best]=j
        nearest[best]=metric[best]
    xx,zz,tx,tz,f,r=locks[index].T
    # Leave the troughs covered by original short hairs; let long sections overlap.
    top=1.-fade((nearest-.15)/.76)
    motion=w*top*np.where(tier<.66,.81+.19*draw(),.06)
    motion*=.6+.4*fade((length-14.)/18.)
    guide_dx=tx-xx-.82*(x-xx)-oldx+noise()*.94
    guide_dz=tz-zz-.13*(z-zz)-oldz+noise()*2.8
    guide_dy=-f*.62-oldy*.47+noise()*1.5
    edge=fade((abs(x)-38.)/37.)
    guide_dx-=sign*edge*5.1
    broken=np.sin(.316*x+.082*z+.068*y+1.16*np.sin(.134*z+.118*x))
    guide_dx+=2.35*broken-2.1*np.sin(.169*z+.047*x)
    guide_dz+=5.3*broken+5.9*np.cos(.278*xx+.016*zz)+edge*5.1
    guide_dy+=2.65*broken
    sweep=motion[:,None,None]
    guide_delta=np.stack([guide_dx,guide_dy,guide_dz],1)
    # Differing bends open shallow shadows along the interlock.
    curve=np.stack([.14*(tx-xx)+.8*noise(),-.24*f+noise()*.89,
                    2.3*np.cos(.15*xx+.044*zz)+.7*noise()],1)
    delta*=.19
    delta+=sweep*(guide_delta[:,None,:]*end[:,:,None]+curve[:,None,:]*arc[:,:,None])
    # Gentle, non-periodic compression of the visible tips along hanging locks.
    p=roots[sel,None]+d+delta
    tx,ty,tz=p.transpose(2,0,1)
    tp=tx+.34*(tz-182.)*np.tanh(tx/42.)-.27*(ty+190.)*np.tanh(tx/55.)
    tp+=2.88*np.sin(.064*tz+.118*tx-.032*ty)+1.26*np.sin(.06*ty+.16*tz)
    ll=.36*tp+.56*np.sin(.84*tp+.036*tz)
    amount=(w*np.where(tier<.8,1.,.14)*span)[:,None]*t**1.45
    delta[:,:,0]-=(np.sin(ll)*3.58+np.cos(1.7*ll+.22)*1.16)*amount
    delta[:,:,1]-=(np.cos(ll)*3.58+np.sin(1.7*ll+.22)*1.02)*amount
    delta[:,:,2]-=(np.cos(ll+.22)*4.12+np.sin(1.7*ll+.22)*1.63)*amount
    # Break the smooth shoulder silhouette with narrow overlapping flares.
    # Their spread and droop are different on the two sides of the chest.
    delta*=.87
    free=(tier>.695)&(tier<.945)
    for cx,cz,tx,tz,forward in [
            (-78,223,-100,179,2),(-69,211,-100,159,4),(-73,188,-86,132,9),
            (-61,183,-81,139,8),(-74,202,-92,151,3),
            (74,218,102,162,8),(70,206,95,145,7),(76,193,94,147,4),
            (60,187,85,144,12),(48,214,79,177,7)]:
        area=((x1-cx)/8.15)**2+((z1-cz)/9.7)**2
        influence=w*free*(1.-fade((area-.22)/1.26))
        ex=(tx-x)+noise()*2.15
        ez=(tz-z)+noise()*5.25
        ey=-forward+noise()*2.37
        travel=np.stack([ex,ey,ez],1)
        path=travel[:,None,:]*t[:,:,None]
        crest=np.stack([ex*.27,-2.5+noise(),-ez*.107],1)
        path+=crest[:,None,:]*np.sin(np.pi*t)[:,:,None]
        delta+=(path-d-delta)*influence[:,None,None]
    # Clamp the contribution on short fibres and preserve existing root shape.
    extent=np.max(np.linalg.norm(delta,axis=2),axis=1)
    delta*=np.minimum(1.,.76*length/np.maximum(.001,extent))[:,None,None]
    delta[:,0]*=.57
    def quality(p):
        v=np.diff(p,axis=1,prepend=np.zeros_like(p[:,:1]))
        h=np.linalg.norm(v,axis=2)
        co=(v[:,1:]*v[:,:-1]).sum(2)/np.maximum(1.e-6,h[:,1:]*h[:,:-1])
        return (co.min(1)<.39)|(h.min(1)<.52)
    for _ in range(4):
        k=quality(d+delta)
        if not k.any():break
        delta[k]*=.58
    delta[quality(d+delta)]=0
    result=source.copy()
    result[sel,1:]+=delta*.001
    assert np.isfinite(result).all() and np.array_equal(result[:,0],source[:,0])
    assert np.array_equal(result[highest>=231.],source[highest>=231.])
    def write(p):
        coat.attributes['position'].data.foreach_set('vector',p.ravel())
        coat.update_tag()
        ob.update_tag()
        bpy.context.view_layer.update()
    try:
        write(result)
        modified=live()
        assert np.array_equal(points(coat)[:,0],source[:,0])
        assert np.array_equal(uv,attr(coat,'surface_uv_coordinate',2))
        assert np.array_equal(colors,attr(coat,'root_tint',4,'color'))
        disp=np.linalg.norm(modified[:,0]-actual[:,0],axis=1)
        assert disp.max()<1.e-7
        distance=np.linalg.norm(modified[sel,-1]-actual[sel,-1],axis=1)*1000.
        print('BIB22',len(sel),'curves; maximum root height mm',highest[sel].max(),
              'root shift m',disp.max(),'tip distance mm',np.quantile(distance,[.50,.95,1.]),
              'moving >1 mm',sum(distance>1.),flush=True)
    except Exception:
        write(source)
        raise


_bib22()
