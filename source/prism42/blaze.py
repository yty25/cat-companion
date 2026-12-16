"""Prism | refine the two cheek-facing edges of the blaze on the unposed groom.
Input is a Lumen 41 coat. All distances are local millimetres."""
import bpy
import numpy as np

def feather(u):
    t=np.clip(u,0.,1.)
    return t*t*(3-2*t)

def shape_blaze():
    hair=bpy.data.objects['Combed undercoat and guard hairs']
    att=hair.data.attributes
    pos=att['position'].data
    tint=att['root_tint'].data
    assert len(tint)==509091 and len(pos)==len(tint)*5
    p=np.empty((len(tint),5,3),np.float32)
    c=np.empty((len(tint),4),np.float32)
    pos.foreach_get('vector',p.ravel())
    tint.foreach_get('color',c.ravel())
    X,Y,Z=p[:,0].T*1000.
    ids=np.flatnonzero((Y<-228)&(Z>262)&(Z<305)&(abs(X)<16.))
    rgb=c[ids,:3].astype(float)
    s=p[ids]*1000.
    # A point just past the midshaft accounts for wisps fanning out above the eyes.
    x,y,z=(s[:,0]*.36+s[:,4]*.64).T
    a,b=np.random.default_rng(4276).random((2,len(ids)))
    noise=.27*np.sin(2.48*x-.56*z)+.20*np.sin(3.49*x-.94*z)+.77*(a-.5)
    u=abs(x)+noise
    h=z-275.8
    knots=[-12,-8,-6,-3,0,3,5,7,9,11,13,15,17,19,21,23,25,27,31]
    l=np.interp(h,knots,[10,9.55,9.4,9.28,9.2,9.85,11.14,11.65,10.85,9.94,8.64,6.87,5.54,3.97,3.52,2.19,1.0,.25,0])
    r=np.interp(h,knots,[10,9.8,9.74,9.47,9.43,10.12,10.77,11.73,12.07,12.28,11.52,10.81,10.13,7.29,5.61,4.85,2.94,.9,0])
    edge=np.where(x<0,l,r)-u
    # Leave the lid and lower cheek intact. Grade the seal notch on the viewer's left.
    band=feather((h+9.)/2.2)*feather((28.-h)/2.75)
    hook=feather((h+9.)/2.)*feather((3.-h)/3.5)*np.where(x<0,1.,.82)
    # A few darker wisps cut into the upper tip on the right of the forehead.
    hook+=.88*feather((h-20.)/3.)*feather((27.-h)/2.5)*(x>0.)
    seal=hook*feather((2.55+edge)/1.)*feather((rgb[:,0]-.035)/.25)*feather((-edge+.43)/1.10)
    snow=band*feather((h-10.)/4.5)*feather((2.65-edge)/1.)*feather((edge+.50)/1.10)*(1.-seal)
    warm=(.85+.21*b)[:,None]*[.773,.753,.745]
    cool=(.75+.48*b)[:,None]*[.021,.011,.011]
    rgb+=np.maximum(0,warm-rgb)*snow[:,None]*feather((.63-rgb[:,0])/.45)[:,None]
    rgb+=np.minimum(0,cool-rgb)*seal[:,None]
    unchanged=np.max(np.abs(c[ids,:3]-rgb),axis=1)<.01
    rgb[unchanged]=c[ids[unchanged],:3]
    count=np.sum(np.any(c[ids,:3]!=rgb.astype(np.float32),axis=1))
    c[ids,:3]=rgb
    tint.foreach_set('color',c.ravel())
    hair.data.update_tag();hair.update_tag();bpy.context.view_layer.update()
    print('Blaze | updated root tints',count,flush=True)
shape_blaze()
