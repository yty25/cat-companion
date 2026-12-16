"""Fit the existing ten-sided tear rings to both surfaces, retaining topology and the original taper.
All solves in world mm. Single-property drivers on relative keys also run with autoexec disabled.
"""
from pathlib import Path
import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
O=bpy.data.objects;skin=O['Feline skin']
keys=skin.data.shape_keys
def set_lids(x):
    for s in 'LR':keys.key_blocks['Relax.'+s].value=x
    bpy.context.view_layer.update()
def surface(o):
    obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],[tuple(f.vertices) for f in obj.data.polygons])
def signed(tree,c):
    p,n,_,_=zip(*(tree.find_nearest(v*.001) for v in c))
    n=np.array(n)
    return n,np.sum((c-1000*np.array(p))*n,axis=1)
def resolve(rings,face,cornea):
    start=rings.mean(1);c=start.copy();r=rings-start[:,None,:]
    # Move the ring centre in the two-normal plane, leaving its tangential coordinate free.
    for i in range(12):
        ns,ds=signed(face,c);nc,dc=signed(cornea,c)
        N=np.stack([ns,nc],1)
        span=np.max(r@N.transpose(0,2,1),axis=1)
        goal=span*np.array([.22,.34])
        delta=goal-np.stack([ds,dc],1)
        steps=(np.linalg.pinv(N,rcond=.02)@delta[:,:,None]).squeeze(2)
        offset=(c-start)+.79*steps
        offset[1:-1]+=.13*(offset[2:]+offset[:-2]-2*offset[1:-1])
        c=start+offset
    return c[:,None,:]+r
def put(block,v):block.foreach_set('co',np.ascontiguousarray(v*.001,'f').ravel())
orig={};clear={};morph={};report={}
for s in 'LR':
    o=O['Tear meniscus.'+s]
    assert np.allclose(np.array(o.matrix_world),np.eye(4)) and not o.data.shape_keys
    orig[s]=np.array([v.co[:] for v in o.data.vertices]).reshape(125,10,3)*1000.
    clear[s]=surface(O['Corneal film.'+s])
assert skin.modifiers[0].show_viewport and skin.modifiers[0].levels==skin.modifiers[0].render_levels
stops=[0.,.42,.71,.87,1.]
for x in stops:
    set_lids(x)
    face=surface(skin)
    for s in 'LR':morph[s,x]=resolve(orig[s],face,clear[s])
set_lids(0.)
for s in 'LR':
    o=O['Tear meniscus.'+s]
    v=morph[s,0.];u=morph[s,1.]
    put(o.data.vertices,v);o.data.update()
    base=o.shape_key_add(name='Basis',from_mix=False)
    prior=base
    for index,(x0,x1) in enumerate(zip(stops,stops[1:])):
        k=o.shape_key_add(name='Follow.'+s+'.'+str(index+1),from_mix=False)
        k.relative_key=prior;prior=k
        k.slider_min=-.5;k.slider_max=1.
        put(k.data,morph[s,x1])
        fc=k.driver_add('value');dr=fc.driver;dr.type='AVERAGE'
        var=dr.variables.new();var.type='SINGLE_PROP';var.name='lid'
        tar=var.targets[0];tar.id_type='KEY';tar.id=keys;tar.data_path='key_blocks["Relax.'+s+'"].value'
        # Native linear ramp per interval. The first interval extrapolates to the wide-eyed stop.
        for mod in list(fc.modifiers):fc.modifiers.remove(mod)
        for x,y in ([(-.15,-.15/x1)] if index==0 else [])+[(x0,0.),(x1,1.)]:
            fc.keyframe_points.insert(x,y)
        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        fc.extrapolation='CONSTANT';fc.update()
    o['purpose']='Lower tear reservoir, follows the ipsilateral Relax control'
    def shift(a,b):return float(np.max(np.linalg.norm(a-b,axis=2)))
    report[s]=dict(max_rest_adjustment_mm=shift(v,orig[s]),max_key_travel_mm=shift(v,u),
                   shortest_interval_mm=float(min(np.linalg.norm(np.diff(p.mean(1),axis=0),axis=1).min() for p in [u,v])))
    print('TEAR',s,report[s],flush=True)
    assert np.isfinite([u,v]).all() and report[s]['shortest_interval_mm']>.015
for value in [0.,-.15,.73,1.,0.]:
    set_lids(value)
    for s in 'LR':
        weights=[k.value for k in list(O['Tear meniscus.'+s].data.shape_keys.key_blocks)[1:]]
        assert abs(np.dot(weights,np.diff(stops))-value)<1.e-5,(s,value,weights)
Path(__file__).with_name('meniscus.json').write_text(json.dumps(report,indent=2)+'\n')
