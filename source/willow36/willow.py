"""Sweep the temple undercoat laterally below the silver guards. Preserve the eye corner and hair roots."""
import bpy, numpy as np, runpy
from pathlib import Path
here=Path(__file__).resolve().parent
get=runpy.run_path(str(here/'furdata.py'))['get']
regulate=runpy.run_path(str(here/'bend.py'))['regulate']
o=bpy.data.objects['Combed undercoat and guard hairs']
P,C=get(o.data)
dep=bpy.context.evaluated_depsgraph_get()
live=get(o.evaluated_get(dep).data)[0]
def smooth(t):
    a=np.clip(t,0,1);return a*a*(3-2*a)
def box(x,a,b,u,v):
    return smooth((x-a)/u)*smooth((b-x)/v)
x,y,z=live[:,0].T*1000.
a=abs(x)
ids=np.flatnonzero(((z>278)&(z<306)&(a>13.6)&(a<48)&(y< -207))|((z>249)&(z<270)&(a>30)&(a<55)&(y< -212)))
p=live[ids].astype(float)*1000.
col=C[ids,:3].astype(float)
x,y,z=p[:,0].T
a=abs(x);side=np.sign(x)
u,v,w=p[:,-1].T
U=abs(u)
g=np.random.default_rng(63777)
r1,r2,r3,r4,r5=g.random((5,len(p)))
# Mask by the projected position inside a lock and by the position of its follicle in the skin.
F=.56*a+.44*U
H=.56*z+.44*w
brow=box(a,13.6,48,3.2,6)*box(z,278,306,4,6)*smooth((-y-207)/16.)
lane=H-289.-.47*(F-23)+.009*(F-27)**2+.65*side
wave=.59*np.sin(.77*lane+.105*F+.32*side+1.17*np.sin(.23*F+.24*H))+.41*np.sin(1.57*lane+.24*F+side*1.2)
shade=(.57+.27*wave+.12*(r1-.5))
base=smooth((293.6-H+.11*(F-23)+wave*2.)/5.)*smooth((31.5-F+1.8*wave)/6.3)
dark=brow*(base*.94+(1-base)*(.27+.39*shade))
guard=smooth((col[:,0]-.2)/.37)
dark*=1-guard*(.21+.36*r4)
light=smooth((F-23.)/9.)*smooth((45.-F)/6.)*box(H,281.,299.,4.,6.)
dark*= (.973+.027*r5)*(1-.71*light)
dark=np.clip(dark+.061*base*brow,0.,.996)

col=col*(1-dark[:,None])+np.asarray([.013,.0063,.006])*dark[:,None]
# Slightly cool the roots at the temple, retaining warm tips.
col[:,0]*=1.-brow*.08
col[:,2]*=1.+brow*.125
# The two visible streaks sit higher on the outside. A small dark strip just
# above the eyes separates them from the dark mask when the lids are raised.
inner=box(F,13.6,29.8,3.7,6.1)*box(H,281.9,297.5,4.8,7.5)*brow
veil=inner*(.64+.29*r3)*(1.-.58*guard)
col=col*(1.-veil[:,None])+veil[:,None]*[.012,.006,.006]
outer=box(F,30,44,6,5)*box(H,279,291.1,4,5.)*brow
col=col+outer[:,None]*[.029,.021,.016]
# Value variation follows individual locks, especially at the silvery tips.
ribbon=.68+.22*np.sin(.66*lane+.15*F+.97*side)+.15*wave
silver=(.36+.47*ribbon)*guard*brow
col*=1.-silver[:,None]*(.83-.64*r3[:,None]**4)

# Preserve the low crescent of white at the lower edge of the dark mask.
edge=box(a,30,55,6,8)*box(z,249,270,5,7)*smooth((-y-212)/13)
band=H-254.30+.12*(F-38.)+1.2*np.sin(.8*F+.36*H+.64*side)+.51*side
milk=smooth((3.2-band)/6.)*(.115+.62*r2**4.1)
tone=edge*(.42*smooth((F-36.)/8.)+.27*smooth((258-H)/6.))
col=col*(1-tone[:,None])+np.array([.133,.075,.051])*tone[:,None]
col+=(np.clip(edge*milk,0,1)[:,None])*np.maximum(0,[.62,.54,.43]-col)
# Break the oblique trailing point where the mask meets the whisker pad.
# Lighter hairs interleave with cool chocolate around an asymmetric arc.
pocket=box(F,31.5,48.,5.2,6.8)*box(H,247.,264.,6.,7.)*edge
cusp=H-256.8+.032*(F-39.)**2+.85*np.sin(1.1*F-.51*H+side)+.62*side
tuft=pocket*smooth((4.2-cusp)/6.4)
tint=tuft*(.33*r3**3.1+.034*r4)
col+=np.maximum(0,[.591,.496,.425]-col)*tint[:,None]
# Keep a rim of light broken into groups at the edge of the mask,
# with a rich dark return where it turns around the whisker pad.
baseRGB=C[ids,:3].astype(float)
where=z<273
blend=box(H,257.,271.,4.,6.)*smooth((F-36)/6.)*(.61+.22*wave)
blend+=.19*box(H,247.,257.,4.,4.)*smooth((F-39.)/6.)*r2**4
col[where]=baseRGB[where]+(col-baseRGB)[where]*blend[where,None]
rich=box(F,31.,48.,6.,6.)*box(H,251.,263.,4.,6.)*edge
brown=rich*(.46+.35*r3+.15*wave)*(1.-.51*smooth((F-39.)/5.))
col=col*(1.-brown[:,None])+brown[:,None]*[.009,.0045,.0047]
light=box(F,31.,39.8,4.,3.2)*box(H,246.,254.,3.,2.)*box(z,249.,265.,2.,4.)*smooth((-y-216)/9.)
border=box(F,39.0,51.,5.,5.)*box(H,245.,254.,3.,1.8)*box(z,249.,265.,2.,4.)*smooth((-y-216)/9.)
col*=1.-.19*border[:,None]
col+=light[:,None]*np.maximum(0,[.70,.64,.57]-col)*(.45+.32*r5[:,None])
# Deep umber fibres remaining just outside the white muzzle.
rim=box(F,29.,36.,2.8,4.)*box(H,258.,268.,4.,4.)*smooth((-y-226.)/9.)*smooth((z-251.)/4.)
col*=(1.-rim[:,None]*(.18+.26*r2[:,None]))
# Comb shorter lower fibres along the cheekbone, keeping high silver wisps free to fly.
arm=p[:,2:]-p[:,1:2]
d=np.hypot(arm[:,:,0],arm[:,:,2])
angle=np.arctan2(arm[:,:,2],arm[:,:,0]*side[:,None])
t=np.array([.36,.71,1.])
flow=brow*box(a,16.,45.,5.,6.)*box(z,281.5,303.,4.8,5.5)*smooth((w-z+.5)/2.7)
lo=smooth((298.-H)/10.)
turn=flow*(.36+.31*lo+.22*wave+.14*(r1-.5)+.045*side)*(1-.24*guard)
pivot=t**.69
angle-=turn[:,None]*pivot
angle+=.23*tuft[:,None]*t+ (edge*(.086*np.sin(.48*F+.22*H+.8*side)+.165*(r3-.5)))[:,None]*t
d*=1+((flow+edge)*(.19*(r5-.5)+.089*wave-.056))[:,None]*t
change=np.zeros_like(p)
change[:,2:,0]=d*np.cos(angle)*side[:,None]-arm[:,:,0]
change[:,2:,2]=d*np.sin(angle)-arm[:,:,2]
change[:,2:,1]=-((flow+edge)*(.18+.32*r4))[:,None]*t
peak=np.linalg.norm(change[:,-1],axis=1)
change*=np.minimum(1.,5.95/np.maximum(.001,peak))[:,None,None]
initial=P[ids].astype(float)*1000.
A=p-p[:,:1];B=initial-initial[:,:1]
Q,_,V=np.linalg.svd(A.transpose(0,2,1)@B)
Q[np.linalg.det(Q@V)<0,:,-1]*=-1
out=regulate(P,initial+change@(Q@V),ids)
select=(np.linalg.norm(out[:,-1]-initial[:,-1],axis=1)>.04)
P[ids[select],2:]=out[select,2:]*.001
np.save(here/'brows.npy',ids[select])

C[ids,:3]=np.clip(col,0,1)
o.data.attributes['position'].data.foreach_set('vector',P.ravel())
o.data.attributes['root_tint'].data.foreach_set('color',C.ravel())
o.data.update_tag();o.update_tag();bpy.context.view_layer.update()
print('TEMPLE',len(ids),'flow',sum(flow>.01),'edge',sum(edge>.01),'tip max mm',np.max(np.linalg.norm(out[:,-1]-initial[:,-1],axis=1)))
