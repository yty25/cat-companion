import bpy,numpy as np
o=bpy.data.objects["Combed undercoat and guard hairs"]
def read(attr,prop,n):
    a=np.empty((len(attr),n),np.float32);attr.foreach_get(prop,a.ravel());return a
def get(coat):
    pos=read(coat.attributes['position'].data,'vector',3).reshape(-1,5,3)
    rgb=read(coat.attributes['root_tint'].data,'color',4)
    return pos,rgb
if __name__=='__main__':
 p,r=get(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
 x,y,z=p[:,0].T*100
 t=p[:,4]*100
 print('h,x from face, root y, median tip dx/dy/dz, RGB')
 for hi in [31,30,29,28,27,26,25,24,23,22,21]:
    for lo in [0.,1.,2.,3.,4.,5.,6.]:
        k=(z>=hi)&(z<hi+1)&(x>lo)&(x<lo+1)&(y<-16)
        if sum(k)<60:continue
        k&=(y<np.quantile(y[k],.48))
        print('%d %d'%(hi,lo),np.round(np.median(np.c_[y[k],t[k]-p[k,0]*100,r[k,:3]],axis=0),2))
