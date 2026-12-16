"""Redistribute only the existing Neck / Chest influences of the Veil 23 shoulders.
Call once on its neutral master using runpy.run_path. No rig, render or file writes.
"""
import bpy
import numpy as np


def _shoulder24():
    skin=bpy.data.objects["Feline skin"]
    mesh=skin.data
    groups=skin.vertex_groups
    n,h,c=[groups[key].index for key in ("Neck","Head","Chest")]
    assert len(mesh.vertices)==7722 and not skin.data.is_editmode
    p=np.array([v.co for v in mesh.vertices],np.float64)*1000.
    x,y,z=p.T
    e=np.array([edge.vertices for edge in mesh.edges])
    def weights():
        values=np.zeros((len(mesh.vertices),len(groups)),np.float64)
        for vertex in mesh.vertices:
            assert len(vertex.groups)<=4
            for g in vertex.groups:
                values[vertex.index,g.group]=g.weight
        return values
    w=weights()
    a=abs(x)
    poses=[
     (22.,0.,0.,12.,0.),
     (-22.,0.,0.,-12.,0.),
     (0.,-16.,0.,0.,-8.),
     (0.,18.,0.,0.,7.),
     (18.,-13.,8.,9.,-6.),
     (-18.,-13.,-8.,-9.,-6.),
     (19.,14.,-9.,10.,6.),
     (-19.,14.,9.,-10.,6.)]

    # DQ skinning in the reference bone frames, at head and neck rotations in degrees.
    def unitq(axis,angle):
        v=np.array(axis)/np.linalg.norm(axis)
        t=np.deg2rad(angle)*.5
        return np.r_[np.cos(t),np.sin(t)*v]
    def prod(q,r):
        scalar=q[...,0:1]*r[...,0:1]-(q[...,1:]*r[...,1:]).sum(axis=-1,keepdims=True)
        vector=q[...,0:1]*r[...,1:]+q[...,1:]*r[...,0:1]+np.cross(q[...,1:],r[...,1:])
        return np.concatenate([scalar,vector],axis=-1)
    def rot(q,p):return p+2*np.cross(q[...,1:],q[...,0:1]*p+np.cross(q[...,1:],p))
    def make(yaw,pitch,roll,ny,npitch,axis=None):
        q=prod(unitq([0,0,1],ny),unitq([1,0,0],npitch))
        if axis is not None:q=unitq([axis,0,1],ny)
        u=prod(prod(unitq([0,0,1],yaw),unitq([1,0,0],pitch)),unitq([0,1,0],roll))
        c=np.array([0,-110,250]);head=np.array([0,-188,288])
        t=c-rot(q,c);ht=t+rot(q,head-rot(u,head))
        v=prod(q,u)
        return np.array([q-[1.,0,0,0],v-[1.,0,0,0],.5*prod(np.r_[0.,t],q),.5*prod(np.r_[0.,ht],v)])
    def project(xyz,N,H,m):
        q1,q2,d1,d2=m
        q=np.array([1.,0,0,0])+N[:,None]*q1+H[:,None]*q2
        d=N[:,None]*d1+H[:,None]*d2
        norm=np.sqrt((q**2).sum(axis=-1,keepdims=True))
        unit=q/norm
        return rot(unit,xyz)+2*prod(d/norm,unit*[1,-1,-1,-1])[:,1:]
    def smoothstep(v):
        u=np.clip(v,0.,1.);return u*u*(3.-2.*u)

    # Distance-aware Laplacian on the weight field, compensating for the head
    # rotation without altering Head or any foreleg influence.
    def smooth(weight=1.,steps=6,power=1.4):
        ia,ib=np.vstack([e,e[:,::-1]]).T
        length=np.linalg.norm(p[ia]-p[ib],axis=1)
        g=1./length**power
        t=np.bincount(ia,g)
        mask=smoothstep((a-30.)/27.)*smoothstep((z-93.)/30.)*smoothstep((245.-z)/39.)*smoothstep((-y-62.)/25.)*smoothstep((y+177.)/33.)
        mask*=(w[:,n]>0.)&(w[:,c]>0.)
        f=w[:,n].copy()
        for _ in range(steps):
            q=f+w[:,h]*weight
            avg=np.bincount(ia,q[ib]*g)/t
            f=np.clip(f+.58*mask*(avg-q),np.maximum(0.,w[:,n]-.12),w[:,n]+np.minimum(.12,w[:,c]-.0000001))
        W=w.copy();W[:,n]=f;W[:,c]+=w[:,n]-f
        return W

    # Project the smoothed field into a bounded range. Minimise excess local strain
    # across the eight ordinary rotations and mirrored high-angle regression poses.
    # Only vertices where both influences already exist may exchange any weight.
    def solve(base, cap=.119, upper=1.38, lower=.69, steps=66, anchor=.015):
        mask=smoothstep((a-24.)/25.)*smoothstep((z-93.)/24.)*smoothstep((200.-z)/43.)*smoothstep((-y-60.)/24.)*smoothstep((y+192.)/29.)
        mask*=(w[:,n]>0.)&(w[:,c]>0.)
        sel=np.flatnonzero(np.any(mask[e]>0,axis=1))
        pts,local=np.unique(e[sel],return_inverse=True)
        i,j=local.reshape(-1,2).T
        length=np.linalg.norm(p[pts[i]]-p[pts[j]],axis=1)
        V=p[pts]
        N=base[pts,n]
        H=w[pts,h]
        bottom=w[pts,n]-np.minimum(cap*mask[pts],w[pts,n]*.996)
        top=w[pts,n]+np.minimum(cap*mask[pts],w[pts,c]*.996)
        cur=np.clip(N,bottom,top)
        matrices=[(make(*t),lower,upper) for t in poses]
        for side in (1.,-1.):
            for yaw,pitch,T,B,floor,ceiling in [(13,16,32,.26,.555,1.51),(13,16,44,.26,.485,1.69),(32,19,14,.5,.585,1.56)]:
                matrices.append((make(side*yaw,pitch,0,side*T,0,side*B),floor,ceiling))
        for step in range(steps):
            grad=(cur-N)*anchor
            denom=np.full(len(N),anchor)
            for m,lo,hi in matrices:
                pos=project(V,cur,H,m)
                v=pos[i]-pos[j]
                ratio=np.linalg.norm(v,axis=1)/length
                over=ratio-np.clip(ratio,lo,hi)
                check=(over!=0)
                if not check.any():continue
                dv=(project(V,cur+.00001,H,m)-pos)*100000.
                q=v[check]/(length[check]**2*ratio[check])[:,None]
                ii=i[check];jj=j[check]
                g1=np.sum(q*dv[ii],axis=1)
                g2=-np.sum(q*dv[jj],axis=1)
                np.add.at(grad,ii,over[check]*g1)
                np.add.at(grad,jj,over[check]*g2)
                np.add.at(denom,ii,g1*g1)
                np.add.at(denom,jj,g2*g2)
            cur=np.clip(cur-.337*grad/denom,bottom,top)
        result=w.copy()
        result[pts,n]=cur
        result[pts,c]+=w[pts,n]-cur
        return result

    result=solve(smooth(1.6,6))
    changed=np.flatnonzero(abs(result[:,n]-w[:,n])>1.e-6)
    assert len(changed)>0 and np.all(w[changed,n]>0.) and np.all(w[changed,c]>0.)
    result[changed,c]+=1.-result[changed].sum(axis=1)
    assert np.all(np.isfinite(result)) and np.min(result)>=0.
    assert np.max(abs(result-w))<.1191
    for index in changed:
        for channel in [n,c]:
            groups[channel].add([int(index)],float(result[index,channel]),'REPLACE')
    mesh.update()
    skin.update_tag()
    bpy.context.view_layer.update()
    after=weights()
    assert np.array_equal(w>0.,after>0.)
    assert np.max(abs(after[changed].sum(axis=1)-1.))<1.e-6
    assert np.array_equal(np.delete(after,[n,c],axis=1),np.delete(w,[n,c],axis=1))
    assert np.array_equal(np.where(abs(result[:,n]-w[:,n])>1.e-6)[0],
                          np.flatnonzero(np.any(after!=w,axis=1)))
    print("SHOULDER24",len(changed),"vertices. Peak transfer",float(np.max(abs(after-w))),flush=True)


_shoulder24()
