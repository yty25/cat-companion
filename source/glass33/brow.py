"""Local brow groom on the Lace 32 master. Root positions, first free
controls, surface attachments, iris shells and pinnae stay untouched."""
import bpy
import numpy as np

def _refine(coat):
    def read(attr,prop,n):
        a=np.empty((len(attr),n),np.float32)
        attr.foreach_get(prop,a.ravel())
        return a
    def ease(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    def window(x,a,b,l,r):
        return ease((x-a)/l)*ease((b-x)/r)
    P=coat.attributes['position'].data
    C=coat.attributes['root_tint'].data
    guides=read(P,'vector',3).reshape(-1,5,3)
    color=read(C,'color',4)
    assert guides.shape==(509091,5,3)
    x,y,z=guides[:,0].astype(float).T*1000.
    a,s=np.abs(x),np.sign(x)
    # Recover just the original 67 supraorbital guard strands selected by
    # Lace 32. Use their identifiers to keep all neighbouring short fur still.
    u,noise,v,j=np.random.default_rng(561018).uniform(size=(4,len(x)))
    line=z-286.1-.32*(a-17)+.006*(a-21)**2
    pad=window(a,13,43,9,11)*window(y,-256,-200,9,24)*window(z,278,311,9,8)*np.exp(-np.minimum(((line-2.4)/9.)**2,60))
    stripe=.5+.5*np.sin(1.49*line+.14*a+.14*y+.5*s+.7*np.sin(.455*a+.55*y))
    guard=(noise<.044*pad*(.18+.82*stripe**2.5))&(a<33)&(z<299)&(z>285)
    I=np.flatnonzero(guard)
    assert len(I)==67
    # Break the uniform pale beds into wisps with darker troughs between them.
    # Avoid changing the forks of the blaze, ear leather and dark canthi.
    phase=(z-288.)-.67*(a-20)+.015*(a-24)**2+.75*s+.54*np.sin(.46*x+.22*z)
    trough=(.5+.5*np.sin(phase*1.03+1.2))**1.7
    base=window(z,282.8,305.,5.8,7.)*window(a,14.4,41.,5.8,6.)*ease((-y-226.)/9.)
    bed=base*ease((color[:,0]-.044)/.065)*np.sqrt(pad)
    fade=bed*(.22+.275*trough)*(.72+.47*v)*np.where(guard,.45,1.)
    short=np.flatnonzero(fade>.003)
    color[short,:3]*=(1-fade[short,None]*[1.00,.944,.744])
    # Rotate the free ends in the plane of the eye, grouping neighbours by
    # the arc of their follicles. The left fan rises higher near the bridge.
    # A few long guard hairs arc above the rim.
    p=guides[I].astype(float)*1000.
    d=p[:,2:]-p[:,1:2]
    side=s[I,None]
    angle=np.arctan2(d[:,:,2],side*d[:,:,0])
    crest=phase[I,None]
    shift=.13*np.sin(.64*crest+.23*x[I,None])+.11*(u[I,None]-.5)
    tilt=.046-.111*side+.124*np.tanh((25.-a[I,None])/4.)
    lift=(j[I,None]-.5)*.14+shift+tilt
    lift+=.105*np.where((j[I,None]>.8)&(side<0.),1.,0.)
    # A few outer, low fibres droop back towards the temples. Keep the
    # inner pale arches distinct from this shorter outer layer.
    lift-=.137*ease((a[I,None]-24.)/6.)*(side<0.)*ease((293.-z[I,None])/6.)
    t=np.array([1/3,2/3,1.])
    length=1.+(((v[I,None]-.56)*.29)+.071*np.cos(crest*.81)-.055)*t
    r=np.hypot(d[:,:,0],d[:,:,2])*length
    curve=.11*np.cos(.45*x[I,None]+.55*crest)+.055
    newangle=angle+(lift+curve*(1.-t))*(.44+.56*t)
    d[:,:,0]=side*r*np.cos(newangle)
    d[:,:,2]=r*np.sin(newangle)
    d[:,:,1]-=(.35+.68*u[I,None])*t+.55*np.sin(.7*crest)*t*t
    q=p.copy()
    q[:,2:]=q[:,1:2]+d
    guides[I,2:]=q[:,2:]*.001
    delta=np.diff(q,axis=1)
    L=np.linalg.norm(delta,axis=2)
    unit=delta/L[:,:,None]
    bend=(unit[:,1:]*unit[:,:-1]).sum(2).min()
    assert bend>.05 and np.isfinite(q).all()
    P.foreach_set('vector',guides.ravel())
    C.foreach_set('color',color.ravel())
    coat.update_tag()
    brow=bed>.72
    return I,dict(brow_guards=int(len(I)),brow_color=int(len(short)),brow_min_turn_cos=float(bend),
        brow_core_linear_fade=float(np.mean(fade[brow])),brow_tip_mm=float(np.max(np.linalg.norm(q[:,-1]-p[:,-1],axis=1))),
        brow_min_length_mm=float(L.sum(1).min()),brow_max_length_mm=float(L.sum(1).max()))

ids,report=_refine(bpy.data.objects['Combed undercoat and guard hairs'].data)
