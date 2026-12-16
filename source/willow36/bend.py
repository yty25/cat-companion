"""Restrict each displacement to gentle bends; flag sharp tips as a group."""
def regulate(points,p,ids):
    initial=points[ids].astype(float)*1000.
    diff=p-initial
    def lengths(path):
        v=np.diff(path,axis=1)
        L=np.linalg.norm(v,axis=2)
        b=np.sum(v[:,1:]*v[:,:-1],axis=2)/(L[:,1:]*L[:,:-1])
        return L,b.min(1)
    base,c=lengths(initial)
    work=p.copy()
    for j in range(8):
        L,b=lengths(work)
        bad=(b<np.minimum(c-.003,.78)) | np.any((L/base<.63) | (L/base>1.38),axis=1)
        if not np.any(bad):break
        diff[bad]*=.6
        work[bad]=initial[bad]+diff[bad]
    work[bad]=initial[bad]
    return work

import numpy as np
