"""Compare stable structural attributes with a reconstruction made from the published scripts."""
from pathlib import Path
import numpy as np,hashlib,bpy,json,os
O=bpy.data.objects
body=O['Feline skin']; fur=O['Combed undercoat and guard hairs']
def sig(a):
 return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def attr(geo,key,field,n):
 f=geo.attributes[key].data
 p=np.empty((len(f),n),np.float32)
 f.foreach_get(field,p.ravel());return sig(p)
def mesh(key):
 ob=O[key]
 return sig(np.array([tuple(v.co) for v in ob.data.vertices],np.float32))
d=dict(mesh=mesh('Feline skin'),cage_faces=len(body.data.polygons),vertices=len(body.data.vertices),skin_weights=hashlib.sha256(str([[(g.group,g.weight) for g in v.groups] for v in body.data.vertices]).encode()).hexdigest(),coat=attr(fur.data,'position','vector',3),tint=attr(fur.data,'root_tint','color',4),pupil_L=mesh('Eye.L'),pupil_R=mesh('Eye.R'),shapes={k.name:sig(np.array([tuple(p.co) for p in k.data],np.float32)) for k in body.data.shape_keys.key_blocks})
def graph(m):
 t=m.node_tree
 nodes={n.name:[n.type,getattr(n,'operation',None),getattr(n,'feature',None),getattr(n,'layer_name',None),getattr(n,'blend_type',None),[(i.identifier, list(i.default_value) if hasattr(i.default_value,'__len__') and not isinstance(i.default_value,str) else i.default_value) for i in n.inputs if i.enabled and hasattr(i,'default_value')]] for n in t.nodes}
 links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links)
 return dict(nodes=nodes,links=links)
for name in ['Nose leather','Philtrum and lip corners','Nostril 1','Nostril -1']:
 ob=O[name]
 d[name]={'coords':mesh(name),'material':graph(ob.data.materials[0]),'tints':{a.name:attr(ob.data,a.name,'color',4) for a in ob.data.color_attributes}}
for side in ('L','R','cornea'):
 n=(bpy.data.materials['Moist cornea'] if side=='cornea' else O['Eye.'+side].data.materials[0]).node_tree.nodes
 d['iris_'+side]=[(k.name,[(v.name,v.links[0].from_node.name if v.links else str(v.default_value) if type(v.default_value) in [float,int] else str(tuple(v.default_value)) if hasattr(v.default_value,'__len__') else None) for v in k.inputs if v.enabled and hasattr(v,'default_value')]) for k in n]
for side in 'LR':
 obj=O['Tear meniscus.'+side]
 k=obj.data.shape_keys
 d['tear_'+side]=dict(mesh=mesh(obj.name),shapes={b.name:[b.relative_key.name,sig(np.array([tuple(pt.co) for pt in b.data],np.float32))] for b in k.key_blocks},drivers={fc.data_path:[fc.driver.variables[0].targets[0].data_path,[list(pt.co) for pt in fc.keyframe_points]] for fc in k.animation_data.drivers})
for side in 'LR':
 a=O['Ear velvet.'+side].data
 d['ear_'+side]=dict(mesh=mesh('Pinna.'+side),coat=attr(a,'position','vector',3),uv=attr(a,'surface_uv_coordinate','vector',2),radius=attr(a,'radius','value',1),tint=attr(a,'root_tint','color',4))
Path(os.getenv('REPORT')).write_text(json.dumps(d,indent=2)+'\n')
print('Checked',d['vertices'],d['cage_faces'],len(d['shapes']),len(fur.data.curves),flush=True)
