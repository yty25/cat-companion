"""Run only in a checked, read-only Window 40 export session."""
from pathlib import Path
import bpy, hashlib, json, numpy as np

objects=bpy.data.objects
skin=objects['Feline skin']
keys=skin.data.shape_keys.key_blocks
assert all(k.value==0 for k in keys)
assert skin.modifiers[0].levels==skin.modifiers[0].render_levels==2
groups=[('Combed undercoat and guard hairs',509091),('Ear velvet.R',18600),('Ear velvet.L',18600)]
count=sum(n for _,n in groups)
coat=np.empty((count,5,4),'<f4')
tint=np.empty((count,4),'<f4')
delta=np.empty((count,5,3),'<f4')
report=[]

def values(attr, name, width):
    a=np.empty((len(attr.data),width),np.float32)
    attr.data.foreach_get(name,a.ravel())
    assert np.isfinite(a).all()
    return a

def sample(relax):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    start=0
    for name,n in groups:
        o=objects[name].evaluated_get(deps)
        assert not o.hide_render and all(m.show_render==m.show_viewport for m in o.modifiers)
        assert np.array_equal(np.asarray(o.matrix_world),np.eye(4))
        d=o.data
        assert len(d.curves)==n and len(d.points)==5*n
        offsets=np.empty(n+1,np.int32)
        d.curve_offset_data.foreach_get('value',offsets)
        assert offsets[0]==0 and np.all(np.diff(offsets)==5)
        a=d.attributes
        p=values(a['position'],'vector',3).reshape(n,5,3)[:,:,[0,2,1]]
        p[:,:,2]*=-1
        r=values(a['radius'],'value',1).reshape(n,5)
        c=values(a['root_tint'],'color',4)
        assert (r>0).all()
        sub=slice(start,start+n)
        if not relax:
            coat[sub,:,:3]=p
            coat[sub,:,3]=r
            tint[sub]=c
            report.append(dict(name=name,first=start,count=n,radius_m=[float(r.min()),float(r.max())]))
        else:
            assert np.array_equal(coat[sub,:,3],r) and np.array_equal(tint[sub],c)
            delta[sub]=p-coat[sub,:,:3]
            error=float(np.abs(coat[sub,:,:3]+delta[sub]-p).max())
            print('Relax endpoint error',name,error,flush=True)
            assert error==0
            report[groups.index((name,n))].update(moved_strands=int(np.any(delta[sub]!=0,axis=(1,2)).sum()),
                moved_points=int(np.any(delta[sub]!=0,axis=2).sum()),
                max_delta_mm=float(np.linalg.norm(delta[sub],axis=2).max())*1000,round_trip_error_m=error)
        start+=n

sample(False)
keys['Relax.L'].value=.85
keys['Relax.R'].value=.75
sample(True)
keys['Relax.L'].value=keys['Relax.R'].value=0
bpy.context.view_layer.update()
print('FULL',report,flush=True)

def store(suffix, arrays):
    path=Path('companion-window40-'+suffix+'.bin')
    with path.open('wb') as file:
        for a in arrays:
            a.tofile(file)
    buf=path.read_bytes()
    offset=0
    for a in arrays:
        assert np.array_equal(np.frombuffer(buf,'<f4',a.size,offset).reshape(a.shape),a)
        offset+=a.nbytes
    assert offset==len(buf)
    return dict(file=path.name,bytes=len(buf),sha256=hashlib.sha256(buf).hexdigest())

static=store('fur',[coat,tint])
motion=store('relax',[delta])
assert static['bytes']==52443936 and motion['bytes']==32777460
output=dict(master_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
            strands=count,points=count*5,points_per_strand=5,groups=report,subdivision=2,
            format='little-endian IEEE 754 float32, no header',axes=['X','Z','-Y'],units='m',
            neutral=dict(**static,point_xyz_radius_byte_offset=0,strand_linear_rgba_byte_offset=coat.nbytes,
                         min_xyz=coat[:,:,:3].min(axis=(0,1)).tolist(),max_xyz=coat[:,:,:3].max(axis=(0,1)).tolist()),
            relax=dict(**motion,left=.85,right=.75,point_xyz_delta_byte_offset=0,
                       unchanged_radius_and_tint=True,exact_float32_round_trip=True))
Path('fur.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')
