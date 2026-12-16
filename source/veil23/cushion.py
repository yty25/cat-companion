"""Reform lip corners, feather under the pads, regrade the lower margin of the nose."""
import bpy,os,runpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

def sculpt(scale):
 def fade(a):
    b=np.clip(a,0,1)
    return b*b*(3.-2.*b)
 def g(a):return np.exp(-(a*a))
 def coords(m):
    p=np.empty((len(m.vertices),3),'f')
    m.vertices.foreach_get('co',p.ravel())
    return p.astype('d')*1e3
 def commit(m,p):
    assert np.all(np.isfinite(p))
    faces=[list(f.vertices) for f in m.polygons]
    tree=BVHTree.FromPolygons(p*.001,faces)
    assert not any(i<j and not set(faces[i]).intersection(faces[j]) for i,j in tree.overlap(tree))
    m.vertices.foreach_set('co',(p*.001).astype('f').ravel());m.update()
 dg=bpy.context.evaluated_depsgraph_get()
 skin=bpy.data.objects['Feline skin'].evaluated_get(dg).data
 bvh=BVHTree.FromPolygons([v.co for v in skin.vertices],[list(f.vertices) for f in skin.polygons])
 def dep(x,z):
    return 1000*bvh.ray_cast(Vector((x*.001,-.32,z*.001)),Vector((0,1,0)),.12)[0].y
 lip=bpy.data.objects['Philtrum and lip corners'].data
 e=coords(lip).reshape(3,42,8,3)
 for tube,s in [(e[0],-1.),(e[1],1.)]:
    center=tube.mean(1)
    rad=tube-center[:,None,:]
    a=np.abs(center[:,0]-.60)
    # The junction stays still. Let the two corners rise by slightly different amounts.
    lift=(1.46-s*.18)*fade((a-.47)/10.8)+.58*fade((a-7.8)/5.4)
    center[:,2]+=scale*lift
    center[:,1]=np.array([dep(x,z) for x,_,z in center])+.034
    tube[:]=center[:,None,:]+rad*(1.-.16*scale*fade((a-2.5)/6.8))[:,None,None]
 commit(lip,e.reshape(-1,3))
 pigment=lip.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color']
 val=np.array(pigment.default_value)
 pigment.default_value=val+(np.array([.402,.222,.229,1.])-val)*scale
 nose=bpy.data.objects['Nose leather'].data
 p=coords(nose)
 u=p[:,0]-.433
 z=p[:,2]
 f=g(u/2.85)*fade((252.-z)/3.75)*fade((z-247.46)/1.2)
 rows,cols=np.indices((49,97));f*=fade((np.minimum(rows,48-rows)/7).ravel())*fade((np.minimum(cols,96-cols)/10).ravel())
 p[:,0]+=scale*.155*u*f
 p[:,1]-=scale*.107*g(u/1.38)*f
 p[:,2]+=scale*.113*g(u/1.68)*f
 commit(nose,p)
 att=nose.attributes['Rose stipple'].data
 c=np.empty((len(att),4),'f');att.foreach_get('color',c.ravel())
 w=.32*fade((z-248.1)/2.8)*fade((258.-z)/4.3)*g(u/3.75)
 c[:,:3]+=scale*w[:,None]*(np.array([.653,.304,.32])-c[:,:3])
 att.foreach_set('color',c.ravel());nose.update()
 get=runpy.run_path(str(Path(__file__).resolve().parent/'furdata.py'))['get']
 ob=bpy.data.objects['Combed undercoat and guard hairs'];me=ob.data
 p,c=get(me);pose,_=get(ob.evaluated_get(dg).data)
 x,y,z=pose[:,0].T*1000.
 sel=np.flatnonzero((abs(x)<33.)&(y<-242.)&(z>228.)&(z<263.))
 x,y,z=x[sel],y[sel],z[sel]
 a=np.abs(x-.59);s=np.sign(x-.59)
 def rand():return rng.normal(size=len(x)).clip(-2.2,2.2)
 rng=np.random.default_rng(11035)
 # The previous dark edge followed the whole length of the mouth.
 # Bring the ivory from the chin across it except near the vertical cleft.
 drop=242.37-.309*a+.145*s
 window=fade((-y-243.)/7.6)*fade((30.-a)/7.1)
 shift=g((z-drop+.99)/2.70)*fade((a-.54)/7.8)*window*fade((20.-a)/9.)
 chin=g((z-237.3)/4.4)*g(a/11.7)*window
 mouth=g((z-242.1)/1.85)*g(a/3.15)*fade((a-.9)/1.8)*window
 ivory=np.array([.728,.666,.65])
 target=c[sel,:3].copy()
 weight=scale*(.85*shift+.234*chin+.18*mouth)*(.94+.06*rand())
 target+=weight[:,None].clip(0,.94)*(ivory-target)
 c[sel,:3]=target
 # Curve the ends over the former edge, keeping short guard hair separations.
 edge=fade((a-1.25)/9.2)*g((z-drop-1.18)/4.6)*window
 pad=g((a-11.)/9.2)*g((z-250.)/5.9)*window*fade((a-3.7)/3.4)
 under=g((z-237.45)/3.8)*g((a-7.1)/9.8)*window
 offset=np.zeros((len(x),3))
 offset[:,0]=s*(.35*edge+.47*pad+.29*under)*(.88+.18*rand())
 offset[:,1]=-.48*edge-.29*pad-.34*under
 offset[:,2]=(1.03*edge+.47*under+.25*pad)*(.91+.19*rand())
 # Soften the pad arc by varying length in narrow clumps.
 offset[:,2]+=.244*np.sin(.86*a+.65*z+.8*s)*pad
 t=np.linspace(.25,1.,4)
 q=p[sel].copy()
 q[:,1:]+=scale*.001*offset[:,None,:]*(t**1.43)[None,:,None]
 def turn(a):
    seg=np.diff(a,axis=1)
    return np.min(np.sum(seg[:,:-1]*seg[:,1:],axis=2),axis=1)
 def revise(q):
    me.attributes['position'].data.foreach_set('vector',q.ravel());me.update_tag();ob.update_tag();bpy.context.view_layer.update()
    return get(ob.evaluated_get(dg).data)[0]
 saved=p[sel].copy()
 p[sel]=q
 me.attributes['root_tint'].data.foreach_set('color',c.ravel())
 new=revise(p)
 mask=(turn(new[sel])<=0)|(turn(q)<=0)
 if mask.any():
    p[sel[mask]]=saved[mask]
    new=revise(p)
 assert np.all(turn(new[sel])>0) and np.array_equal(new[sel,0],pose[sel,0])
 print('CUSHION',len(sel),int(mask.sum()),'skipped',flush=True)
sculpt(float(os.getenv('CUSHION','.91')))
