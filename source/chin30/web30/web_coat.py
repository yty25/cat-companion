"""Derive lightweight textured clumps from the native sculpted coat for WebGL."""
from pathlib import Path
import bpy, numpy as np
D=Path(__file__).resolve().parent
import runpy
import hashlib,json
master=Path(bpy.data.filepath).resolve()
assert master.name=='companion-chin30.blend'
checksum=hashlib.sha256(master.read_bytes()).hexdigest()
print('READ-ONLY SOURCE',master.name,checksum)
assert bpy.context.scene.name=='Companion | Chin 30'
assert len(bpy.data.images)==13 and all(i.packed_file for i in bpy.data.images)
manifest={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images}
checks=runpy.run_path(str(D/"check_master.py"))["verify"](master,manifest)
# The source image pool is exactly the packed master. No external masks or photography.

bpy.context.scene.cycles.device='CPU'

cat=bpy.data.collections['Feline']
obj=bpy.data.objects['Combed undercoat and guard hairs']
coat=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
rng=np.random.default_rng(5331)
def read(attribute,prop,n):
    a=np.empty((len(attribute),n),np.float32);attribute.foreach_get(prop,a.ravel());return a
pos=read(coat.attributes['position'].data,'vector',3).reshape(-1,5,3)
rgb=read(coat.attributes['root_tint'].data,'color',4)
# Include a separate sample from each pinna. Otherwise the long body
# fur would dominate the importance sampling and the ear rims go bald.
body_count=len(pos)
for ear in ['R','L']:
    data=bpy.data.objects['Ear velvet.'+ear].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    pos=np.concatenate((pos,read(data.attributes['position'].data,'vector',3).reshape(-1,5,3)))
    rgb=np.concatenate((rgb,read(data.attributes['root_tint'].data,'color',4)))
length=np.linalg.norm(pos[:,4]-pos[:,0],axis=1)
prob=np.clip(length/.017,.40,2.5).astype(float)
head=(pos[:,0,1]<-.206)&(pos[:,0,2]>.224)
prob[head]*=1.73
prob[body_count:]*=2.4
idx=rng.choice(len(pos),36600,replace=False,p=prob/prob.sum())
# A polyline with only two segments can turn a curved chest lock into an elbow.
# Dampen the second difference and carry a portion through to the free end.
def comb_web(tracks):
    c=tracks[:,[0,2,4],:].copy()
    x,y,z=c[:,0].T
    def fade(u):
        t=np.clip(u,0.,1.)
        return t*t*(3.-2.*t)
    bib=fade((.267-z)/.026)*fade((z-.121)/.064)*fade((-y-.096)/.057)
    side=fade((np.abs(x)-.013)/.042)
    lon=fade((np.linalg.norm(c[:,2]-c[:,0],axis=1)-.009)/.011)
    basin=(.16+.8*side)*bib*lon
    k=c[:,1]-.5*(c[:,0]+c[:,2])
    c[:,1]-=(.814*basin)[:,None]*k
    c[:,2]+=(.289*basin)[:,None]*k
    return c
p=comb_web(pos[idx]); tint=rgb[idx]
def normalized(t): return t/np.maximum(1e-9,np.linalg.norm(t,axis=1,keepdims=True))
t=normalized(p[:,2]-p[:,0])
# Each ribbon follows its native strand. Vary the plane around the strand so
# the silhouette remains populated from the front, either profile and the rear.
b=normalized(np.cross(t,np.array([.1,.7,.7])));c=normalized(np.cross(t,b))
phi=rng.uniform(0,np.pi,(len(idx),1));side=b*np.cos(phi)+c*np.sin(phi)
half_width=np.clip(length[idx]*.047,.00035,.00150)*rng.uniform(.72,1.24,len(idx))
half_width*=np.where((p[:,0,2]<.253)&(p[:,0,1]<-.13)&(abs(p[:,0,0])>.045),.822,1.)
width=side*half_width[:,None]; factor=np.array([.74,1,.24])[None,:,None]
mid=p-width[:,None,:]*factor;op=p+width[:,None,:]*factor
v=np.stack((mid,op),axis=2).reshape(-1,3)
N=len(idx); f=(np.arange(N)[:,None,None]*6+np.array([[0,1,3,2],[2,3,5,4]])[None]).reshape(-1,4)
mesh=bpy.data.meshes.new('Web coat');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
ob=bpy.data.objects.new('Web coat',mesh);cat.objects.link(ob)
attr=mesh.color_attributes.new(name='Coat tint',type='BYTE_COLOR',domain='POINT')
attr.data.foreach_set('color',np.repeat(tint,6,axis=0).ravel())
mesh.color_attributes.active_color=attr
layer=mesh.uv_layers.new(name='Strands')
layer.data.foreach_set('uv',np.tile(np.array([(0,1),(1,1),(1,.5),(0,.5),(0,.5),(1,.5),(1,0),(0,0)],np.float32),(N,1)).ravel())
mat=bpy.data.materials['Guard coat'].copy();mat.name='Web pigment and fibres'
tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE');assert tex.image==bpy.data.images['strand.png'] and tex.image.packed_file
mesh.materials.append(mat)
exec(compile((D/'morph_web.py').read_text(),'morph_web.py','exec'))
eye_materials=[bpy.data.objects['Eye.'+suffix].data.materials[0] for suffix in ('L','R')]
for eye in eye_materials:
    shader=eye.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Coat Weight'].default_value=.012
    shader.inputs['Coat Roughness'].default_value=.26
bpy.ops.object.select_all(action='DESELECT')
for part in cat.objects:
    if part.type=='MESH' and not part.hide_render and not part.name.startswith('Corneal film'):
        part.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(D/'companion-chin30.glb'),export_format='GLB',use_selection=True,export_apply=False,export_morph=True,export_morph_normal=True,export_try_sparse_sk=True,export_try_omit_sparse_sk=False,export_animations=False)
import runpy
runpy.run_path(str(D/'edge_sampling.py'),run_name='__main__')
runpy.run_path(str(D/'seal.py'),run_name='__main__')

assert hashlib.sha256(master.read_bytes()).hexdigest()==checksum
(D/'origin.json').write_text(json.dumps(dict(master=master.name,master_sha256=checksum,blender=bpy.app.version_string,body_curves=body_count,all_curves=len(pos),sampled_cards=len(idx),**checks),indent=2)+'\n')
