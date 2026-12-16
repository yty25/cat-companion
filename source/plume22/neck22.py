"""Blend upper-neck skin influences over a wider arc. Run once before posing."""
import bpy
import numpy as np


def _neck22():
    skin=bpy.data.objects['Feline skin']
    groups=skin.vertex_groups
    vs=skin.data.vertices
    n=len(vs)
    p=np.empty((n,3),np.float32)
    vs.foreach_get('co',p.ravel())
    x,y,z=p.T*100.
    a=abs(x)
    w=np.zeros((n,len(groups)),np.float64)
    for v in vs:
        for g in v.groups:w[v.index,g.group]=g.weight
    H,N,C=[groups[name].index for name in ('Head','Neck','Chest')]
    def smooth(v):
        u=np.clip(v,0.,1.)
        return u*u*(3.-2.*u)
    def softline(v,k=.15):
        u=np.clip(v,0.,1.)
        return np.where(u<k,.5*u*u/k,np.where(u>1.-k,1.-k-.5*(1.-u)**2/k,u-.5*k))/(1.-k)
    # Focus on the compression zone on either side of the shoulder.
    mask=smooth((a-.56)/3.1)*smooth((z-15.15)/7.17)*smooth((32.1-z)/2.7)
    mask*=smooth((y+20.25)/1.22)*smooth((-y-5.82)/2.4)
    ids=np.flatnonzero(mask>0.)
    lower=smooth((24.0-z)/6.8)
    head_end=10.85+2.66*lower
    head=softline((-y-head_end)/(20.11-head_end),.083)
    spine=softline((-y-6.17)/13.17,.106)
    # Relax the desired control fractions along neighbouring loops, tapering
    # the solve to zero before it reaches the skull or the upper foreleg.
    e=np.empty((len(skin.data.edges),2),np.int32)
    skin.data.edges.foreach_get("vertices",e.ravel())
    ia,ib=np.vstack([e,e[:,::-1]]).T
    total=np.bincount(ia,minlength=n)
    solved=w[:,[H,N]].copy()
    target=np.stack([head,np.maximum(0.,spine-head)],axis=1)
    solved+=mask[:,None]*(target-solved)
    for _ in range(3):
        avg=np.stack([np.bincount(ia,solved[ib,j],minlength=n) for j in range(2)],axis=1)/total[:,None]
        solved+=.47*mask[:,None]*(avg-solved)
    for i in ids:
        old=w[i]
        b=old.copy()
        b[H]=b[N]=0.
        if b.sum()<1.e-7:b[C]=1.
        b/=b.sum()
        b*=max(0.,1.-solved[i].sum())
        b[H],b[N]=solved[i]
        u=b
        # Tiny leaked head weights would displace a genuine scapular or
        # upper-limb influence at a four-group vertex. Transfer those to Neck.
        if np.count_nonzero(u)>4 and u[H]<.028:
            u[N]+=u[H]
            u[H]=0.
        if np.count_nonzero(u)>4 and u[N]<.011:
            u[C]+=u[N]
            u[N]=0.
        reserve=u[H]+u[N]
        secondary=u.copy()
        secondary[H]=secondary[N]=0.
        width=4-int(u[H]>0.)-int(u[N]>0.)
        secondary[np.argsort(secondary)[:-width]]=0.
        if secondary.sum()>0.:secondary*=max(0.,1.-reserve)/secondary.sum()
        secondary[H],secondary[N]=u[H],u[N]
        u=secondary/secondary.sum()
        keep=np.flatnonzero(u>0.)
        for j in np.flatnonzero((old>0.)&(u<=0.)):groups[int(j)].remove([int(i)])
        for j in keep:
            if u[j]>0.:groups[int(j)].add([int(i)],float(u[j]),'REPLACE')
    skin.data.update()
    skin.update_tag()
    bpy.context.view_layer.update()
    changed = [vs[int(i)] for i in ids]
    assert all(1 <= len(v.groups) <= 4 and abs(sum(g.weight for g in v.groups)-1.)<1.e-6 for v in changed)
    print('NECK22 changed' ,len(ids),flush=True)


_neck22()
