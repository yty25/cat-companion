"""Shared target, per-eye aim in head space. No Python expressions or frame callbacks in the blend."""
import bpy
from mathutils import Matrix,Vector
O=bpy.data.objects
skin=O['Feline skin']
centre=(O['Eye.L'].location+O['Eye.R'].location)*.5
def head_matrix():
    mod=next((m for m in O['Eye.L'].modifiers if m.type=='ARMATURE'),None)
    if not mod:return Matrix.Identity(4),None
    arm=mod.object
    h=arm.pose.bones['Head']
    return arm.matrix_world@h.matrix@h.bone.matrix_local.inverted()@arm.matrix_world.inverted(),arm

def attach(origin):
    # Bind to the local frame of the same bone that has unit weights on the eyes.
    B,arm=head_matrix()
    if arm:
        origin.parent=arm
        origin.parent_type='BONE'
        origin.parent_bone='Head'
        bpy.context.view_layer.update()
    origin.matrix_world=B@Matrix.Translation(centre)
    bpy.context.view_layer.update()

def install(offset=(0.,-.68,0.),active=False):
    c=bpy.data.collections.new('41 • Focus')
    bpy.context.scene.collection.children.link(c)
    def empty(name,kind,r):
        assert name not in O
        ob=O.new(name,None)
        c.objects.link(ob)
        ob.empty_display_type=kind;ob.empty_display_size=r;ob.hide_render=True
        return ob
    B,arm=head_matrix()
    target=empty('Gaze Target','SPHERE',.018)
    target.show_in_front=True
    target.location=B@(centre+Vector(offset))
    target['Follow']=1. if active else 0.
    target.id_properties_ui('Follow').update(min=0.,max=1.,default=0.,description='0 manual gaze, 1 follow this point with both irises')
    origin=empty('Focus • head frame','PLAIN_AXES',.004)
    attach(origin)
    traveller=empty('Focus • local coordinates','PLAIN_AXES',.002)
    traveller.parent=origin
    tr=traveller.constraints.new('COPY_LOCATION')
    tr.name='Read target in head coordinates'
    tr.target=target
    for ob in [origin,traveller]:
        ob.hide_select=True
        ob.empty_display_size=.0001
    bpy.context.view_layer.update()
    for side in 'LR':
        tree=O['Eye.'+side].data.materials[0].node_tree
        n=tree.nodes
        def node(kind,key,x,y,op=None):
            a=n.new('ShaderNode'+kind)
            a.name='Focus • '+key;a.label=key
            a.location=(x,-5080+y)
            if op:a.operation=op
            return a
        def feed(a,b,i=0,out=0):tree.links.new(a.outputs[out],b.inputs[i])
        def read(socket,key):
            driver=socket.driver_add('default_value').driver
            driver.type='AVERAGE'
            v=driver.variables.new()
            if key=='Follow':
                v.type='SINGLE_PROP'
                v.targets[0].id=target
                v.targets[0].data_path='["Follow"]'
            else:
                v.type='TRANSFORMS'
                t=v.targets[0]
                t.id=traveller;t.transform_type='LOC_'+key
                t.transform_space='LOCAL_SPACE'
        coords=node('CombineXYZ','Head space',-1840,-150)
        for i,key in enumerate('XYZ'):read(coords.inputs[i],key)
        delta=node('VectorMath','From '+side,-1600,-200,'SUBTRACT')
        delta.inputs[1].default_value=O['Eye.'+side].location-centre
        feed(coords,delta)
        unit=node('VectorMath','Optical axis',-1390,-200,'NORMALIZE')
        feed(delta,unit)
        split=node('SeparateXYZ','Direction',-1180,-200)
        feed(unit,split)
        axes=node('CombineXYZ','Iris plane',-960,-240)
        feed(split,axes,0,0);feed(split,axes,1,2)
        # 8.76 mm centre-to-iris distance, 18.25 mm per UV unit.
        ray=node('VectorMath','Project',-752,-240,'SCALE')
        feed(axes,ray);ray.inputs['Scale'].default_value=.48
        hi=node('VectorMath','Positive limits',-538,-240,'MINIMUM')
        feed(ray,hi);hi.inputs[1].default_value=(.08,.06,0)
        lo=node('VectorMath','Negative limits',-329,-240,'MAXIMUM')
        feed(hi,lo);lo.inputs[1].default_value=(-.08,-.06,0)
        # A target behind the head or almost between the eyes returns to manual control.
        front=node('MapRange','Front half space',-1000,93)
        front.interpolation_type='SMOOTHERSTEP'
        front.inputs[1].default_value=-.025;front.inputs[2].default_value=-.112
        depth=node('SeparateXYZ','Depth',-1400,137)
        feed(coords,depth);feed(depth,front,0,1)
        on=node('Math','Follow',-620,127,'MULTIPLY')
        feed(front,on);read(on.inputs[1],'Follow')
        blend=node('MixRGB','Manual to target',-30,-73)
        blend.blend_type='MIX';blend.use_clamp=False
        feed(on,blend);feed(n['Look | UV range'],blend,1);feed(lo,blend,2)
        feed(blend,n['Look | Sample'],1)
    bpy.context.view_layer.update()
    return target
