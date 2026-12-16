"""Tint follicle groups through the forehead blaze and along the two lower mask scallops.
Coordinates in millimetres. No image mapping, groom displacement, or changes to skin and eyes."""
from pathlib import Path
import numpy as np,runpy,bpy
get=runpy.run_path(str(Path(__file__).resolve().with_name('furdata.py')))['get']
o=bpy.data.objects['Combed undercoat and guard hairs']
p,C=get(o.data)
s,_=get(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
def ramp(u):
    x=np.clip(u,0.,1.);return x*x*(3-2*x)
def window(x,a,b,r,s):
    return ramp((x-a)/r)*ramp((b-x)/s)
x,y,z=s[:,0].T*1000.
id=np.flatnonzero((y<-208)&(z>237)&(z<307)&(abs(x)<53))
a=s[id].astype(float)*1000.
u,v,w=(a[:,0]*.45+a[:,4]*.55).T
x,y,z=a[:,0].T
F=abs(u)
side=np.sign(u)
rng=np.random.default_rng(2624)
j,k,l=rng.random((3,len(u)))
shade=C[id,:3].astype(float)
# Broken parting, curving inwards on the cat's right (viewer's left)
crest=window(w,281.,306.,9.,5.)*window(-u,1.2,16.,1.6,3.)*ramp((-v-209.)/17)
edge=np.interp(w,[281.,286.,289.,292.,295.,298.,302.],[11.6,9.0,7.0,5.44,3.36,2.86,1.1])
noise=.51*np.sin(1.47*u+.41*w)+.27*np.sin(2.2*u-.29*w)+.24*np.sin(4.8*u-.66*w)
seal=crest*ramp((-u-edge+1.52+1.14*noise+1.55*(j-.5))/2.3)*ramp((shade[:,0]-.037)/.27)
shade+=seal[:,None]*((.73+.56*l[:,None])*[.017,.0071,.0075]-shade)
# Carry dark hair into the white cheek below the socket. Fade into sparse, honey-coloured ends.
wave=.64*np.sin(.85*F+.87*w+side*1.21)+.32*np.sin(.44*F+1.42*w)+.22*np.sin(.93*F+.3*w)
line=np.interp(F,[19,23,26,29,32,35,38,42,46],[265,264,261.7,258.1,255.,252.4,251.3,249,247.6])+side*1.03
band=window(w,244.,265.5,4,3.)*window(F,21.,49.,5.,5.)*ramp((-v-212)/14.)
inside=ramp((w-line+2.5+.74*wave+1.16*(k-.5))/3.)*band
bias=.90*window(F,22.,33.,4.,4.7)*(.80-.18*side)+.54*window(F,36.,47.,6.,5.)*(.78-.22*side)
dark=inside*bias*(.96+.04*l)
tone=np.minimum(shade,(.67+.36*j[:,None]+.18*wave[:,None])*[.02,.0097,.0092])
shade+=(tone-shade)*dark[:,None]
# A few longer white filaments crossing the lower edge.
snow=window(F,29.5,41.2,5.,4.5)*band*ramp((line+.2+.9*wave-w)/2.5)
shine=snow*(.21+.35*l**5.)
shade+=np.maximum(0,[.71,.67,.58]-shade)*shine[:,None]
C[id,:3]=shade
o.data.attributes['root_tint'].data.foreach_set('color',C.ravel())
o.data.update_tag();o.update_tag();bpy.context.view_layer.update()
print('Blaze and scallops',int((seal>.01).sum()),int((dark>.01).sum()),int((shine>.01).sum()))
