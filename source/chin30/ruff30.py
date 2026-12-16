"""Optional grooming pass on Dew 29, run once in the neutral master, before posing.
Changes the last three control points of long ivory bib hairs only. No render or save.
All design units below are millimetres. The companion list is created beside this file.
"""
from pathlib import Path
import bpy
import numpy as np

def _ruff30():
    ob=bpy.data.objects['Combed undercoat and guard hairs']
    skin=bpy.data.objects['Feline skin']
    assert not any(m.type=='ARMATURE' for m in skin.modifiers)
    assert skin.modifiers['Subdivision | editable cage'].show_viewport
    assert not ob.data.get('ruff30')
    def read(data,key='position',n=3,prop='vector'):
        a=data.attributes[key].data
        result=np.empty((len(a),n),np.float32)
        a.foreach_get(prop,result.ravel())
        return result
    def actual():
        bpy.context.view_layer.update()
        return read(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data).reshape(-1,5,3)
    def update(p):
        ob.data.attributes['position'].data.foreach_set('vector',p.ravel())
        ob.data.update_tag()
        ob.update_tag()
        return actual()
    def smooth(u):
        u=np.clip(u,0.,1.)
        return u*u*(3.-2.*u)
    def lengths(q):
        d=np.diff(q,axis=1)
        L=np.linalg.norm(d,axis=2)
        cos=(d[:,1:]*d[:,:-1]).sum(2)/(L[:,1:]*L[:,:-1])
        return L,cos.min(1)
    raw=read(ob.data).reshape(-1,5,3)
    uv=read(ob.data,'surface_uv_coordinate',2)
    tint=read(ob.data,'root_tint',4,'color')
    before=actual()
    def neck(p):
        x,y,z=p[:,0].T*1000.
        return (abs(x)>10)&(y<-70)&(y>-206)&(z>154)
    assert neck(before).sum()==87035
    k=np.flatnonzero(neck(before)&neck(raw)&(before[:,0,2]<.219)&(raw[:,0,2]<.219)&(tint[:,:3].min(1)>.43))
    b=before[k].astype(float)*1000.
    x,y,z=b[:,0].T
    X,Y,Z=b[:,-1].T
    L,cos=lengths(b)
    length=L.sum(1)
    # Taper the mask inside the region, avoiding the short fur on the front legs.
    a=smooth((z-154.)/6.)*smooth((219.-z)/7.)*smooth((-y-112.)/15.)
    a*=smooth((abs(x)-10.)/6.)*smooth((length-23.)/16.)*smooth((z-Z-18.)/14.)
    a*=smooth((tint[k,:3].min(1)-.43)/.19)*smooth((184.-Z)/31.)
    rng=np.random.default_rng(80306)
    def noise():return np.clip(rng.normal(size=len(k)),-2.,2.)
    # Loose fibres between locks and a few longer flyaways.
    role=rng.random(len(k))
    a*=np.where(role<.15,.17,np.where(role>.92,.56,.94+.09*noise()))
    s=np.sign(x)
    track=.72*X+.28*b[:,3,0]+.14*(Z-145.)*s+1.2*noise()+.039*(Y+156.)
    track+=1.32*np.sin(.107*Z+.057*X+.12*Y)
    # Uneven, staggered locks. Each has an axis, width, sweep, outward bow and fall.
    knots=np.array([
       (-96,6, -1.7,2.1, 2.0),(-85,5, -4.5,4.8, 4.7),
       (-74,4, -1.9,1.8,-1.7),(-63,6, -1.2,5.7, 5.9),
       (-48,5, -3.2,4.1,-1.8),(-38,4,  1.1,4.2, 3.7),
       (-25,7, -2.1,6.2, 6.8),(-12,4, -2.2,2.5, 1.2),
       ( 17,6,  1.5,3.8, 2.7),( 32,6, -1.8,5.9, 6.4),
       ( 43,4,  2.0,2.0,-1.4),( 54,7,  1.8,6.2, 4.2),
       ( 67,4, -1.6,2.8, 2.0),( 78,6,  3.8,4.8, 6.3),
       ( 94,5,  2.8,3.4, 1.1),(104,4,  1.8,3.8, 4.6)])
    sweep=np.zeros(len(k)); loft=sweep.copy(); fall=sweep.copy()
    for centre,w,lean,depth,drop in knots:
        u=(track-centre)/w
        core=np.exp(-u**2)
        lock=core*(.87+.12*np.sin(.09*Z+.078*centre)+.08*noise())
        sweep+=lock*lean-.58*w*u*np.exp(-.52*u*u)
        loft+=lock*depth
        fall+=lock*drop
    ripple=np.sin(.54*track+.074*Z+.86*np.cos(.132*Y))
    fly=role>.92
    sweep+=.74*ripple+.44*noise()+fly*(2.7*s+1.25*noise())
    loft+=.8+.65*np.sin(.233*track+.06*Y)+.51*noise()
    fall+=-.93+.97*ripple+.56*noise()+fly*(3.9+.9*noise())
    edge=smooth((abs(X)-46.)/41.)
    # The outer fan opens laterally, while the central tips come forward.
    def column(x):return x[:,None]
    t=np.array([0.,0.,.245,.638,1.])
    arc=np.array([0.,0.,.36,.73,.0])
    d=np.stack([column(sweep+.42*edge*s*loft)*t+column(1.21*s*edge-.46*sweep)*arc,
                -column(loft*(1.-.33*edge))*t-column(.26*loft)*arc,
                -column(fall)*t+column(.28*ripple)*arc],axis=2)
    d*=a[:,None,None]
    shift=np.linalg.norm(d,axis=2).max(1)
    d*=np.minimum(1.,np.minimum(.18*length,8.7)/np.maximum(shift,.001))[:,None,None]
    # Back off a strand locally instead of introducing sharp bends.
    for __ in range(5):
        new,cs=lengths(b+d)
        ratio=new/L; total=new.sum(1)/length
        bad=(ratio.max(1)>1.185)|(ratio.min(1)<.85)|(cs<np.minimum(cos-.002,.71))|(total>1.111)|(total<.929)
        if not bad.any():break
        d[bad]*=.69
    d[bad]=0
    # Existing contact in the deep tilt: open this single hooked guard a little farther.
    d[k==281821]*=1.52
    ok=np.linalg.norm(d,axis=2).max(1)>.19
    ids=k[ok]
    # Undo UV attachment rotations to map back into the editable groom.
    old=raw[ids].astype(float)*1000.
    src=b[ok]
    p=src-src[:,:1]
    q=old-old[:,:1]
    U,_,V=np.linalg.svd(p.transpose(0,2,1)@q)
    U[np.linalg.det(U@V)<0,:,-1]*=-1
    work=raw.copy()
    work[ids,2:]+=(d[ok,2:]@(U@V)*.001).astype(np.float32)
    try:
        after=update(work)
        assert np.max(np.linalg.norm(after[ids]*1000.-src-d[ok],axis=2))<.03
        assert np.array_equal(ids,np.flatnonzero(np.any(raw!=work,axis=(1,2))))
        assert np.array_equal(after[:,:2],before[:,:2])
        assert np.array_equal(raw[:,:2],work[:,:2])
        assert np.array_equal(uv,read(ob.data,'surface_uv_coordinate',2))
        assert np.array_equal(tint,read(ob.data,'root_tint',4,'color'))
        assert np.isfinite(after).all()
        shift=np.linalg.norm(after[ids,-1]-before[ids,-1],axis=1)*1000.
        r=lengths(after[ids])[0].sum(1)*1000./length[ok]
        print('RUFF30',len(ids),'tip mm at 50/95/100%',np.percentile(shift,[50,95,100]),'length ratio',r.min(),r.max(),'max root mm',max(z[ok].max(),old[:,0,2].max()),flush=True)
        np.save(Path(__file__).with_name('ruff-ids.npy'),ids)
        ob.data['ruff30']=1
    except Exception:
        update(raw)
        raise

_ruff30()
