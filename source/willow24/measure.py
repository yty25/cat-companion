"""Aperture of each eye as seen through a fixed perspective lens. Physical BVH, no photograph."""
from pathlib import Path
import bpy,json,sys,numpy as np,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(__file__).resolve().parent
s=bpy.context.scene
def measure():
 cam=s.camera
 cam.data.dof.use_dof=False
 bpy.context.view_layer.update()
 dep=bpy.context.evaluated_depsgraph_get()
 def shell(name):
    o=bpy.data.objects[name].evaluated_get(dep)
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 face=shell('Feline skin')
 start=cam.matrix_world.translation
 direction=cam.matrix_world.to_3x3()
 fl=cam.data.lens*1200./cam.data.sensor_width
 report={}
 for eye,xc,yc in [('R',265,625),('L',544,658)]:
    surface=shell('Corneal film.'+eye);iris=shell('Eye.'+eye)
    w,h=214,194
    mask=np.zeros((h,w),'b')
    for j in range(w):
        for i in range(h):
            ray=direction @ Vector(((j-w//2+xc-450.)/fl,(600.-i+h//2-yc)/fl,-1.))
            dis=surface.ray_cast(start,ray,.3)[3]
            if not dis:continue
            skin=face.ray_cast(start,ray,.3)[3] or 1.
            if dis>=skin:continue
            mask[i,j]=1
            if (iris.ray_cast(start,ray,.3)[3] or 1.)<skin:mask[i,j]=2
    info={}
    for i,label in [(1,'cornea'),(2,'iris')]:
        m=mask>=i
        yy,xx=np.nonzero(m)
        assert len(xx)>40 and min(xx)>0 and min(yy)>0 and max(xx)<w-1 and max(yy)<h-1
        info[label]=dict(area_px=int(m.sum()),width=int(np.ptp(xx)+1),height=int(np.ptp(yy)+1),centre_x=round(float(xx.mean())+xc-w//2,1),centre_y=round(float(yy.mean())+yc-h//2,1),max_chord_px=int(m.sum(axis=0).max()))
    print('APERTURE',eye,info,flush=True)
    report[eye]=info
 return report
