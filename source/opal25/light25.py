"""Willow 24, seal-point face pattern. Call on the neutral cat before rigging.
The marker prevents a second application. The existing curves, skin, UVs and
binding data are retained. No image, reference file or other script is read.
"""
import bpy
import numpy as np

def _light25():
    fur = bpy.data.objects['Combed undercoat and guard hairs']
    data = fur.data
    marker = 'light25_blaze'
    if data.get(marker):
        print('LIGHT25 already applied')
        return
    def grab(obj, attr, field='vector', width=3):
        src=obj.attributes[attr].data
        a=np.empty((len(src),width),np.float32)
        src.foreach_get(field,a.ravel())
        return a
    def posed():
        graph=bpy.context.evaluated_depsgraph_get()
        return grab(fur.evaluated_get(graph).data,'position').reshape(-1,5,3)
    def smooth(x):
        x=np.clip(x,0.,1.)
        return (3.-2.*x)*x*x
    def gauss(x):
        return np.exp(-x*x)
    p=grab(data,'position').reshape(-1,5,3)
    c=grab(data,'root_tint','color',4)
    before=posed()
    assert len(c)==len(p)==len(before)==len(data.curves)
    x,y,z=before[:,0].T*100.
    sel=np.flatnonzero((abs(x)<5.24)&(y<-21.95)&(z>23.83)&(z<30.87))
    assert len(sel)>14000, "Apply to neutral Willow 24."
    x,y,z=x[sel],y[sel],z[sel]
    a=np.abs(x)
    s=np.sign(x)
    color=c[sel,:3].copy().astype(np.float64)
    q=p[sel,:1]
    d=p[sel]-q
    tip=(before[sel,-1]-before[sel,0])*100.
    t=np.array([0.,.255,.54,.81,1.])[None,:]
    rng=np.random.default_rng(2315)
    def noise():
        return np.clip(rng.normal(size=len(sel)),-2.25,2.25)
    def mix(value,weight):
        color[:]+=np.clip(weight,0.,1.)[:,None]*(value-color)
    face=smooth((-y-21.95)/.99)
    # Read the visible lock between its root and tip. The white blaze has a
    # rounded shoulder and two inward points of dark guard hair at different levels.
    X=x+.37*tip[:,0]
    Z=z+.53*tip[:,2]
    jitter=.032*noise()+.036*np.sin(9.4*X-3.8*Z)+.018*np.sin(27*X+7.2*Z)
    h=Z+jitter
    lower=[27.67,28.04,28.34,28.60,28.78,29.02,29.25,29.40,29.54,29.69,29.83,29.96,30.15,30.27]
    left=np.interp(h,lower,[1.01,1.015,1.08,1.024,.919,.697,.528,.407,.349,.312,.279,.153,.042,-.142])
    right=np.interp(h,lower,[1.,1.10,1.17,1.198,1.198,1.133,1.035,.894,.694,.436,.475,.444,.264,.023])
    left-=.088*gauss((h-29.46)/.137)
    right-=.190*gauss((h-29.65)/.117)
    edge=np.minimum(X+left,right-X)+.035*noise()+.041*np.sin(9.7*X+2.56*h)
    front=face*smooth((1.66-a)/.34)*smooth((z-27.62)/.54)*smooth((30.87-z)/.56)
    cover=smooth((.067-edge)/.119)
    brown=np.array([.016,.0083,.0072])*np.clip(1.+.27*noise(),.48,1.67)[:,None]
    ivory=np.array([.757,.741,.718])*np.clip(1.+.105*noise(),.75,1.23)[:,None]
    boundary=front*gauss(np.maximum(0.,np.abs(edge)-.21)/.32)
    mix(brown,boundary*cover)
    mix(ivory,boundary*(1.-cover)*.94)
    # Dark ribbons sweep partway over the narrower point. Scatter the tips
    # without moving the surface attachments or changing the curve radii.
    scalp=front*smooth((z-28.75)/.55)*gauss((z-29.48)/.57)
    locks=cover*scalp*gauss((edge+.09)/.39)
    hairside=np.tanh((X-.075)*11.)
    d[:,:,0]+=(.00025*scalp*np.sin(13.7*X+.98*h)-.00080*locks*hairside+.00015*noise()*scalp)[:,None]*t**1.54
    d[:,:,1]-=(.00062*locks)[:,None]*np.sin(2.74*t)
    d[:,:,2]-=(.00032*locks+.00099*scalp*(1.-cover)*smooth((z-29.37)/.34))[:,None]*t**1.35

    # Two separate warm grey bands curved along the brow. Their fine strands
    # share a hue locally but their frequency and length differ on opposite sides.
    xa=a+.29*tip[:,0]*s
    za=z+.31*tip[:,2]
    v=za-28.76-.365*(xa-2.05)+.075*(xa-2.)**2-.076*s
    brow=face*smooth((xa-1.097)/1.10)*smooth((4.79-xa)/1.17)*smooth((30.53-z)/.61)*smooth((z-28.05)/.43)
    brow*=gauss((x*.063+v-.239)/.773)*gauss((xa-2.91-.14*s)/1.42)
    phase=14.04*v+2.68*s+1.32*np.sin(xa*3.2+v+2.1*s)
    bands=np.sin(phase)+.63*np.sin(2.49*phase+.54*xa)+.34*np.sin(4.6*phase)
    clump=np.clip(1.+.293*bands+.46*noise(),.10,2.28)
    warm=np.array([.212,.173,.136])[None,:]*clump[:,None]
    mix(warm,brow*(.426+.052*s))
    fine=brow*np.maximum(0.,clump-1.47)
    d[:,:,0]+=(.00158*s*fine)[:,None]*t**1.47
    d[:,:,1]-=(.00112*fine)[:,None]*np.sin(2.15*t)
    d[:,:,2]+=(fine*(.00109+.00044*noise()))[:,None]*t**1.50

    # Soften the end of the dark mask as it enters the cheek without touching
    # the eye contour, nose bridge or the white whisker pads.
    lower=face*smooth((a-2.53)/1.13)*smooth((5.24-a)/.74)*smooth((z-23.83)/.68)
    lower*=smooth((26.78+.17*(a-3.5)-z)/1.57)*smooth((.19-color[:,0])/.12)
    haze=np.clip(.69+.32*noise()+.13*np.sin(9.4*z+2.4*a),.05,1.1)
    mix(np.array([.245,.169,.128])[None,:],lower*.83*haze)
    c[sel,:3]=color
    edits=(scalp>0.)|(fine>0.)
    # Thin, short undercoat at the base of a lock must not double back or overextend.
    def score(samples):
        u=np.diff(samples,axis=1)
        ln=np.linalg.norm(u,axis=2)
        dot=(u[:,:-1]*u[:,1:]).sum(2)
        return (dot/(ln[:,:-1]*ln[:,1:])).min(1),ln
    ix=sel[edits];old=p[ix].copy()
    dest=q[edits]+d[edits]
    dot,l=score(old)
    for amount in [1.,.68,.36,.15]:
        test=old+amount*(dest-old)
        cos,seg=score(test)
        ok=(cos>=np.minimum(dot,.28))&((seg/l).min(1)>.73)&((seg/l).max(1)<1.37)
        left=np.all(old==p[ix],axis=(1,2))
        p[ix[left&ok],1:]=test[left&ok,1:]
    print('BROW protected',len(ix)-np.any(p[ix]!=old,axis=(1,2)).sum(),flush=True)
    assert np.isfinite(p).all() and np.isfinite(c).all()
    assert np.array_equal(p[:,0],grab(data,'position').reshape(-1,5,3)[:,0])
    data.attributes['root_tint'].data.foreach_set('color',c.ravel())
    data.attributes['position'].data.foreach_set('vector',p.ravel())
    data.update_tag()
    fur.update_tag()
    bpy.context.view_layer.update()
    after=posed()
    error=float(np.max(np.abs(after[:,0]-before[:,0])))
    assert error<1.e-6
    data[marker]=1
    print('LIGHT25',len(sel),'selected,',np.count_nonzero(edits),'locks, root error',error,flush=True)
_light25()
