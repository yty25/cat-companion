"""Transfer eyelid strain across loops above the upper rim without moving rim vertices."""
import numpy as np
def solve(p,q,e,side,ratio=1.36):
    d=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
    l=side=='L'
    movable=np.r_[np.arange(703,713),np.arange(723,733),np.arange(382,388),np.arange(407,413)] if l else np.r_[np.arange(601,611),np.arange(621,631),np.arange(352,358),np.arange(373,379)]
    keep=np.zeros(len(p),bool)
    keep[movable]=True
    ii,ij=e.T
    use=keep[ii]|keep[ij]
    i,j=e[use].T
    d=d[use,None]
    # Projection onto per-edge linearised length bounds. Keep a light smoothness term on the offsets.
    u=q.copy()
    for k in range(260):
        edge=u[j]-u[i]
        m=np.linalg.norm(edge,axis=1)[:,None]
        correction=np.maximum(m-ratio*d,0.)*edge/m
        offset=u-q
        g=correction+(.021 if k<190 else .001)*(offset[j]-offset[i])
        change=-offset*(.008 if k<190 else .0001)
        np.add.at(change,i,g)
        np.add.at(change,j,-g)
        u[movable]+=.38*change[movable]
    return u
if __name__=='__main__':
    a=np.load('relax.npz')
    p,e=a['p'],a['e']
    def norm(q):return np.linalg.norm(q[e[:,0]]-q[e[:,1]],axis=1)
    for side in 'LR':
        q=a[side]
        for r in [1.51,1.4,1.36,1.25]:
            u=solve(p,q,e,side,r)
            f=norm(u)/norm(p);d=np.linalg.norm(u-q,axis=1)
            print(side,r,f.min().round(4),f.max().round(4),e[np.argmax(f)],d.max().round(4),np.argmax(d))
            if r==1.4:print([(int(i), (u[i]-q[i]).round(2).tolist()) for i in np.where(d>.45)[0]])
