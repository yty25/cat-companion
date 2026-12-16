"""Sable, wheaten brow filaments and the two small forks of the blaze.
Coordinates in mm, working directly on the five-point guide curves."""
import numpy as np

def comb(base,old):
    p=base.astype('d')*1000.
    rgb=old[:,:3].astype('d')
    x,y,z=p[:,0].T
    a=np.abs(x); sign=np.sign(x)
    def ease(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    def window(x,a,b,l,r):
        return ease((x-a)/l)*ease((b-x)/r)
    def bell(t):return np.exp(-np.minimum(t*t,60))
    rng=np.random.default_rng(561018)
    rand,noise,fine,dither=rng.uniform(size=(4,len(x)))
    loc=window(y,-256,-200,9,24)*window(z,278,311,9,8)
    line=z-286.1-.32*(a-17)+.006*(a-21)**2
    # Dark leather showing at the lateral ear roots. Recede the projecting tufts.
    rim=window(a,32,60,12,6)*window(z,279,314,11,10)*window(y,-238,-182,16,24)
    rim*=.82+.18*np.sin(.54*a+.33*z+.17*y)
    rgb*=1-rim[:,None]*np.array([.87,.88,.84])
    pad=window(a,13,43,9,11)*loc*bell((line-2.4)/9.)
    split=.5+.5*np.sin(1.49*line+.14*a+.14*y+.5*sign+.7*np.sin(.455*a+.55*y))
    streak=pad*(.24+.81*split**1.6)*(.62+.65*rand)
    rgb+=streak[:,None]*np.array([.151,.103,.050])
    # Individual long pale brow fibres rise towards the ears. Leave their
    # roots and first free control in place, feather the tips at different heights.
    tuft=pad*(.18+.82*split**2.5)
    bristle=(noise<(.044*tuft))&(a<33)&(z<299)&(z>285)
    accent=bristle&(dither>.8)
    lift=(.60+.54*fine)*bristle*(1.+.51*accent)
    pale=(.175+.23*fine+.24*accent)*bristle
    rgb+=pale[:,None]*[1.,.88,.73]
    # Split the central white tip into unequal locks and stagger the border.
    top=window(z,284,304,5,3)*ease((-y-230)/7)*ease((14-a)/4)
    curve=np.interp(z,[284,288,291,293,295,297,298,300,301,303],[10.6,9.4,7.7,6.7,4.4,3.4,2.7,1.9,1,.05])
    edge=curve+.48*np.sin(z*1.1+sign*1.8)+.25*np.sin(.73*z+.7*y+x)
    edge+=1.42*bell((z-295-sign*1.1)/1.3)-1.65*bell((z-293-sign)/.99)
    # Deliberately preserve a dark notch between the two white tips.
    gap=ease((z-296)/3.5)*bell(((x+.3)-.16*(z-296))/1.26)
    white=ease((edge-a+.55+(dither-.5)*1.7)/1.16)*(1.-gap)
    blaze=white[:,None]*np.array([.787,.762,.733])+(1-white)[:,None]*[.022,.011,.011]
    mix=top*.982
    rgb=rgb*(1-mix[:,None])+blaze*(.85+.31*noise[:,None])*mix[:,None]
    # Keep the lower eye patch distinct from the overlying wheat coloured tips.
    mask=window(z,248,288,17,8)*window(y,-254,-207,11,18)*window(a,19,50,10,13)*ease((.41-old[:,0])/.23)
    rgb*=1-mask[:,None]*np.array([.35,.42,.38])
    # Tapered, shallow rows around the whisker pad. Follow the local whisker slope.
    muzzle=window(z,237,264,8,7)*window(a,4,30,9,12)*ease((-y-236)/13)*ease((old[:,0]-.46)/.24)
    track=z-.125*a+.002*a*a+.26*np.sin(.38*a+.34*z+sign)
    seam=(.5+.5*np.sin(track*2.37+sign*.55))**3
    rgb*=1-(muzzle*(.036+.194*seam)*(.34+noise))[:,None]*[.74,.89,.97]
    # Only move the longer free section, keeping the fur attached and the short
    # down around the eye sockets still.
    for i,t in [(2,1/3),(3,2/3),(4,1.)]:
        q=p[:,i]
        b=p[:,i]-p[:,0]
        q-=b*(.43*rim*ease((t+.2)/1.18))[:,None]
        q[:,0]+=sign*t**1.28*(lift*(9.3+6.2*rand)+pad*(.27+.68*split))
        q[:,1]-=lift*t*(2.7+1.7*rand)+pad*t*.92
        q[:,2]+=lift*(t*(9.6+10.2*dither+2.9*sign+2*np.sin(.26*z+.23*x))-t**2*(6.4+4.7*rand))+pad*t*(.95+2.3*split)
        q[:,2]+=t**1.6*top*white*(.38+1.78*rand)*ease((z-289.)/9.)
    new=old.copy();new[:,:3]=np.clip(rgb,0,1)
    return (p*.001).astype('f'),new,dict(bristles=int(bristle.sum()),longest=int(accent.sum()))
