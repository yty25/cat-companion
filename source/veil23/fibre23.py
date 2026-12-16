"""Round isolated foldbacks on the neutral Plume22 master, before adding a pose.
Apply via runpy.run_path. No topology, surface attachment, UV or tint changes.
"""
def _fibre23():
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    ob=bpy.data.objects['Combed undercoat and guard hairs']
    coat=ob.data
    def coords(data):
        p=np.empty((len(data.points),3),'f')
        data.attributes['position'].data.foreach_get('vector',p.ravel())
        return p.reshape(-1,5,3)
    def live():
        return coords(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    def quality(p):
        seg=np.diff(p,axis=1)
        length=np.linalg.norm(seg,axis=2)
        turn=np.sum(seg[:,1:]*seg[:,:-1],axis=2)
        return turn/np.maximum(length[:,:-1]*length[:,1:],1.e-17),length

    raw=coords(coat)
    before=live()
    affected=(quality(before)[0]<0).any(1)
    ids=np.flatnonzero(affected)
    if not len(ids):
        print('FIBRE23 no reversals')
        return
    assert len(ids)<500, 'Expected the unposed Plume22 master'
    p=1000.*before[ids].astype('d')
    backup=p.copy()
    skin=bpy.data.objects['Feline skin'].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    surface=BVHTree.FromPolygons([v.co for v in skin.vertices],[tuple(f.vertices) for f in skin.polygons])
    def distance(point):
        q,no,_,_=surface.find_nearest(Vector(point*.001))
        v=np.array(no)
        return (point-1000.*np.array(q))@v,v
    # Keep the ends of all visible fibres. For buried free points project to
    # the surface, below the visible outer layers, leaving the root pinned.
    def lift(pts):
        for row in pts:
            for point in row[1:]:
                d,n=distance(point)
                if d<.002:
                    point+=(.016-d)*n
    lift(p)
    # A near U-turn can terminate very close to its root. End it along the
    # original outgoing direction, still below the old arc, to avoid collapse.
    chord=np.linalg.norm(p[:,-1]-p[:,0],axis=1)
    far=np.linalg.norm(p-p[:,:1],axis=2).argmax(1)
    reach=p[np.arange(len(p)),far]-p[:,0]
    small=chord<.26*np.linalg.norm(reach,axis=1)
    p[small,-1]+=.42*reach[small]
    # Average only the offending corner towards its opposite chord, stopping
    # once successive edges have a comfortable positive tangent dot product.
    for _ in range(35):
        cos,lens=quality(p)
        bad=(cos<.185)|(np.minimum(lens[:,1:],lens[:,:-1])<.025)
        if not bad.any():break
        idx,j=np.where(bad)
        p[idx,j+1]+=.28*((p[idx,j]+p[idx,j+2])*.5-p[idx,j+1])
        for pt in set(zip(idx,j)):
            mid=p[pt[0],pt[1]+1]
            d,n=distance(mid)
            if d<.002:mid+=(.006-d)*n
    missed=(quality(p)[0]<.10).any(1)|(quality(p)[1]<.025).any(1)
    if missed.any():
        u=np.array([0.,.34,.56,.78,1.])[None,:,None]
        # For a root just below skin whose tip curled back to its origin,
        # keep the outgoing part instead of burying the interior samples.
        p[missed]=backup[missed,:1]+u*.8*reach[missed,None]
    # Invert the local rotation of the live surface using a best fit of each
    # affected 5-point strand. Do not probe or modify any unselected fibres.
    A=backup-backup[:,:1]
    B=1000.*(raw[ids].astype('d')-raw[ids,:1])
    U,S,Vt=np.linalg.svd(A.transpose(0,2,1)@B)
    R=U@Vt
    flipped=np.linalg.det(R)<0.
    U[flipped,:,-1]*=-1.
    R=U@Vt
    revised=raw.copy()
    revised[ids,1:]+=((p[:,1:]-backup[:,1:])@R*.001).astype('f')
    assert np.array_equal(raw[:,0],revised[:,0])
    def apply(a):
        coat.attributes['position'].data.foreach_set('vector',a.ravel())
        coat.update_tag()
        ob.update_tag()
        bpy.context.view_layer.update()
    try:
        apply(revised)
        actual=live()
        assert np.isfinite(actual).all()
        assert quality(actual[ids])[1].min()>.000025
        assert np.max(np.abs(actual[:,0]-before[:,0]))<1.e-7
        assert np.array_equal(coords(coat),revised)
        assert np.all(quality(actual)[0]>=0) and np.all(quality(revised)[0]>=0)
        assert np.max(np.linalg.norm(actual[ids]*1000.-p,axis=2))<.01
        moved=np.linalg.norm(actual[ids]-before[ids],axis=2)*1000.
        print('FIBRE23',len(ids),'strands, fallback',missed.sum(),'max per-curve move mm',
              np.round(np.percentile(moved.max(1),[50,95,100]),4),'tip adjustments',
              (moved[:,-1]>.0001).sum(),'min angle cosine',quality(actual[ids])[0].min(),flush=True)
    except Exception:
        apply(raw)
        raise

_fibre23()
