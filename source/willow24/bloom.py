"""Nasal bridge coat and stipple on the margin of the leather. Apply once on a neutral Veil master."""
from pathlib import Path
import bpy,os,runpy,numpy as np
def bloom(power):
    node=bpy.data.objects['Combed undercoat and guard hairs']
    mesh=node.data
    get=runpy.run_path(str(Path(__file__).resolve().parent/'furdata.py'))['get']
    p,c=get(mesh)
    q,_=get(node.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    x,y,z=q[:,0].T*1000
    ix=np.flatnonzero((abs(x-.42)<8.8)&(y<-248.)&(z>252.)&(z<267.))
    x,y,z=x[ix]-.42,y[ix],z[ix]
    def soft(x):
        a=x.clip(0.,1.);return a*a*(3.-2.*a)
    rng=np.random.default_rng(52017)
    def g(x):return np.exp(-x*x)
    hi=soft((z-252.)/2.85)*soft((267.-z)/7.5)
    haze=g(x/(5.9-.21*(z-255.)))*soft((8.8-abs(x))/3.2)
    noise=rng.normal(0,1,len(ix)).clip(-1.9,1.9)
    v=power*(haze*hi*soft((-y-248.)/6.))*(.91+.116*noise)
    tone=np.array([.655,.293,.32])[None,:]*(1.+noise[:,None]*.078)
    c[ix,:3]+=(v*(.28+.42*g((z-256.2)/2.65)))[:,None]*(tone-c[ix,:3])
    weight=v*g((z-255.6)/2.3)
    # Shorten the low, dense veil over the top of the nasal planum.
    # Isotropic local scaling retains its natural direction and the original attachment.
    p[ix,1:]=p[ix,:1]+(p[ix,1:]-p[ix,:1])*(1.-(.31*weight)[:,None,None])
    assert np.min(1.-.31*weight)>.41
    mesh.attributes['root_tint'].data.foreach_set('color',c.ravel())
    mesh.attributes['position'].data.foreach_set('vector',p.ravel());mesh.update_tag()
    nose=bpy.data.objects['Nose leather'].data
    attr=nose.attributes['Rose stipple'].data
    col=np.empty((len(attr),4),'f');attr.foreach_get('color',col.ravel())
    x,y,z=np.array([k.co for k in nose.vertices]).T*1000
    t=g((x-.4)/5.25)*g((z-255.12)/2.56)*soft((z-251.7)/2.9)
    col[:,:3]+=power*.59*t[:,None]*(np.array([.64,.234,.276])-col[:,:3])
    attr.foreach_set('color',col.ravel());nose.update()
    bpy.context.view_layer.update()
    print('BLOOM',len(ix),'max shortening',round(.31*max(weight),3),flush=True)
bloom(float(os.getenv('BLOOM','1')))
