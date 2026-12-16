"""The photographed eye has an uneven, misty ring. Avoid a flat, constant edge."""
import bpy,numpy as np,os
def aperture(k):
 nt=bpy.data.materials['Moist cornea'].node_tree
 nt.nodes['Glossy BSDF'].inputs['Roughness'].default_value=.060+.011*k
 for name,mod in [('MULTIPLY',(.78,1.,.772)),('MULTIPLY.003',(.90,1.,.84)),('MULTIPLY.006',(.922,1.,.933))]:
    port=nt.nodes[name].inputs[1]
    port.default_value=np.array(port.default_value)*(1.+k*(np.array(mod)-1.))
 for name,mod in [('MULTIPLY.001',1.22),('MULTIPLY.004',1.35),('MULTIPLY.007',1.185)]:
    nt.nodes[name].inputs[1].default_value*=1.+(mod-1.)*k
 nt.nodes['POWER'].inputs[1].default_value=6.7-1.6*k
 # Let soft peripheral fill follow the moving light cards.
 for name,v in [('Window • opening',1.42),('Window • linen',2.6),('Side light • glass',2.75),('Window • reveal',1.097),('Reading lamp • wax shade',1.23)]:
    pane=bpy.data.objects[name]
    tree=pane.data.materials[0].node_tree
    n=next(n for n in tree.nodes if n.type=='EMISSION')
    f=next(f for f in tree.animation_data.drivers if f.data_path==n.inputs[1].path_from_id('default_value'))
    f.driver.expression=str(round(1.+k*(v-1.),4))+'*('+f.driver.expression+')'
 bpy.context.view_layer.update()
def grade(side,k):
 # Work from the existing procedurally generated iris map, in material coordinates.
 img=bpy.data.images['eye-'+side+'.png']
 w,h=img.size;rgba=np.empty((h,w,4),'f');img.pixels.foreach_get(rgba.ravel())
 j,i=np.indices((h,w),dtype='f')
 x=((i+.5)/w-.5)*2.34;y=((j+.5)/h-.5)*2.34
 r=np.hypot(x,y);phi=np.arctan2(y,x)
 def f(u):
    z=u.clip(0.,1.);return z*z*(3.-2.*z)
 def g(u):return np.exp(-u*u)
 # Vary the limbus depth across sectors, keeping the dark border.
 s=1 if side=='L' else -1
 field=.29*np.sin(7*phi+s+3*r)+.33*np.sin(19*phi+1.8*s-9*r)+.27*np.sin(37*phi+6*r)+.11*np.cos(57*phi-9*r)
 mask=f((r-.585)/.103)*f((1.061-r)/.079)
 rgb=rgba[:,:,:3]
 upper=f((y+.195+.078*x*s)/.621)
 gleam=g((r-.834+.023*field)/.135)
 inner=g((r-.714-.014*field)/.069)
 outer=g((r-.942+.009*field)/.06)
 adjust=(.29*upper+.045*field+.06*inner-.047*outer)*mask
 target=rgb*(1.+adjust[:,:,None])+(.013+.034*upper+.033*gleam+.012*field)[:,:,None]*mask[:,:,None]*np.array([.61,.86,.98])
 rgb+=k*(target-rgb)
 img.pixels.foreach_set(rgba.clip(0.,1.).ravel());img.update();img.pack();img.filepath_raw='//mist-'+side+'.png'
k=float(os.getenv('MIST','.855'))
aperture(k)
for side in 'LR':grade(side,k)
