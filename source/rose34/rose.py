"""Fine nasal planum relief, mucosa and labial seam. All coordinates in millimetres."""
import bpy,numpy as np
def new(tree,t,name,x,y):
 n=tree.nodes.new('ShaderNode'+t)
 n.name=n.label='Rose | '+name
 n.location=(x,y)
 return n
def soften(x):
 a=x.clip(0,1)
 return a*a*(3-2*a)
def tint():
 nose=bpy.data.objects['Nose leather']
 a=nose.data.attributes['Rose stipple']
 assert a.domain=='POINT' and len(a.data)==4753
 c=np.empty((4753,4),'f')
 a.data.foreach_get('color',c.ravel())
 old=c.copy()
 P=np.array([v.co for v in nose.data.vertices])*1000
 X,Y,Z=P.T
 x=X-.42
 dx=x+.033*np.sin(Z*1.5)
 # Shape the groove between the paired lobes and the turn above the tip.
 # Limit it to the interior, away from both nares and the skin attachment.
 q=P.copy()
 rows,cols=np.indices((49,97))
 protect=soften(rows.ravel()/6.)*soften((48.-rows.ravel())/9.)
 protect*=soften((3.67-np.abs(dx))/1.54)
 bowl=np.exp(-((Z-253.6)/2.75)**2)
 pair=np.exp(-((abs(dx)-1.49)/.96)**2)
 line=np.exp(-(dx/(.375+.08*np.cos(Z)))**2)
 q[:,1]+=(.048*line-.099*pair)*bowl*protect
 q[:,2]+=protect*(.11*pair-.098*line)*np.exp(-((Z-252.0)/2.17)**2)
 q[:,0]-=dx*.128*soften((253.02-Z)/2.16)*protect
 from mathutils.bvhtree import BVHTree
 poly=[list(f.vertices) for f in nose.data.polygons]
 tree=BVHTree.FromPolygons((q*.001).astype('f').tolist(),poly)
 assert not any(i<j and set(poly[i]).isdisjoint(poly[j]) for i,j in tree.overlap(tree))
 assert np.max(np.abs(q[protect==0]-P[protect==0]))==0
 assert np.max(np.linalg.norm(q-P,axis=1))<.31
 nose.data.vertices.foreach_set('co',(q*.001).astype('f').ravel())
 nose.data.update()
 # Add a softly broken narrower pigment column where the two lobes meet.
 fade=soften((255.4-Z)/3.2)
 crease=np.exp(-np.square(dx/(.195+.043*(Z-249))))*fade
 pale=soften((Z-253.7)/4.4)
 edge=soften((abs(x)-2.2)/3.9)
 f=(.93+.12*pale+.052*edge-.136*crease)
 c[:,:3]*=f[:,None]
 c[:,:3]+=np.array([.012,.012,.007])*fade[:,None]
 c[:,1]+=.007
 c[:,2]-=.011
 c=np.clip(c,0.,1.)
 a.data.foreach_set('color',c.ravel())
 tree=nose.data.materials[0].node_tree
 bs=tree.nodes['Principled BSDF']
 bs.inputs['Specular IOR Level'].default_value=.39
 bs.inputs['Subsurface Weight'].default_value=.128
 bs.inputs['Subsurface Scale'].default_value=.00061
 n=tree.nodes['Noise Texture']
 n.inputs['Scale'].default_value=68.
 n.inputs['Roughness'].default_value=.485
 n.inputs['Distortion'].default_value=.116
 b=tree.nodes['Bump']
 b.inputs['Strength'].default_value=.34
 b.inputs['Distance'].default_value=.000035
 # Jittered tiny islands at submillimetre scale. Generated coordinates follow the mesh.
 tex=new(tree,'TexCoord','Rest surface',-1460,-410)
 scale=new(tree,'VectorMath','In plane spacing',-1230,-430)
 scale.operation='MULTIPLY';scale.inputs[1].default_value=(1.68,.91,1.1)
 tree.links.new(tex.outputs['Generated'],scale.inputs[0])
 p=new(tree,'TexVoronoi','Papillae',-990,-410)
 p.feature='DISTANCE_TO_EDGE'
 p.inputs['Scale'].default_value=23.7
 p.inputs['Randomness'].default_value=.94
 tree.links.new(scale.outputs[0],p.inputs[0])
 def remap(key,source,low,high,x,y):
    r=new(tree,'MapRange',key,x,y)
    r.interpolation_type='SMOOTHERSTEP'
    r.inputs[1].default_value=.0;r.inputs[2].default_value=.228
    r.inputs[3].default_value=low;r.inputs[4].default_value=high
    tree.links.new(source,r.inputs[0])
    return r.outputs[0]
 height=remap('Soft pits',p.outputs['Distance'],.0,1.,-730,-382)
 sheen=remap('Moisture',p.outputs['Distance'],.449,.281,-730,-687)
 tree.links.new(sheen,bs.inputs['Roughness'])
 relief=new(tree,'Bump','Leather',-475,-433)
 relief.inputs['Strength'].default_value=.53;relief.inputs['Distance'].default_value=.000023
 tree.links.new(height,relief.inputs['Height'])
 tree.links.new(b.outputs[0],relief.inputs['Normal'])
 tree.links.new(relief.outputs[0],bs.inputs['Normal'])
 # Colour breakup follows the cellular relief, including a wider, irregular wash.
 pigment=new(tree,'MixRGB','Fine pigment',-437,-802)
 pigment.blend_type='MULTIPLY'
 pigment.inputs[0].default_value=.12
 tone=remap('Pigment islands',p.outputs['Distance'],.49,1.11,-736,-986)
 tree.links.new(tree.nodes['Color Attribute'].outputs[0],pigment.inputs[1])
 tree.links.new(tone,pigment.inputs[2])
 tree.links.new(pigment.outputs[0],bs.inputs['Base Color'])
 # A touch of warm subsurface colour remains in the philtrum and alar openings.
 for name,color,rough,sss in [('Philtrum and lip corners',(.211,.092,.102,1.),.845,.137),('Nostril 1',(.172,.045,.053,1.),.59,.068),('Nostril -1',(.172,.045,.053,1.),.59,.068)]:
    m=bpy.data.objects[name].data.materials[0]
    k=m.node_tree.nodes['Principled BSDF']
    k.inputs['Base Color'].default_value=color
    k.inputs['Subsurface Weight'].default_value=sss
    k.inputs['Subsurface Scale'].default_value=.00042
    k.inputs['Roughness'].default_value=rough
 # A fine shadow follows the centre of the vertical groove, fading into each lip.
 seam=bpy.data.objects['Philtrum and lip corners']
 mt=seam.data.materials[0].node_tree
 v=seam.data.color_attributes.new(name='Furrow',type='FLOAT_COLOR',domain='POINT')
 pts=np.array([i.co for i in seam.data.vertices]).reshape(3,42,8,3)*1000
 vec=pts-pts.mean(2,keepdims=True)
 r=np.sqrt(np.sum(vec**2,axis=-1))
 depth=-vec[:,:,:,1]/np.maximum(r,.0001)
 degree=.93+.12*np.sin(np.linspace(.1,2.,42))[None,:,None]-.20*depth
 base=np.array([.29,.124,.126])
 tint=degree[:,:,:,None]*base
 blend=soften(np.arange(42)/13.)
 tint[2]*=1.+blend[:,None,None]*(.145-.54*depth[2,:,:,None]**2)
 rgba=np.ones((1008,4),'f');rgba[:,:3]=tint.reshape(-1,3)
 v.data.foreach_set('color',rgba.ravel())
 col=new(mt,'VertexColor','Seam shadow',-522,182);col.layer_name='Furrow'
 mt.links.new(col.outputs[0],mt.nodes['Principled BSDF'].inputs['Base Color'])
 bpy.context.view_layer.update()
 return dict(vertices=int(np.any(q!=P,axis=1).sum()),peak_mm=float(np.linalg.norm(q-P,axis=1).max()),tint_changed=int(np.any(old!=c,axis=1).sum()),max_diff=float(abs(old-c).max()))
report=tint()
