# Appended to the exporter postflight. Compare decoded attributes including sparse morphs.
assert args.helix
old,oldread,oldview,old_digest=inspect(args.helix)
assert old_digest==reference_sha
for key in ('nodes','materials','textures','images','samplers','meshes','extensionsUsed'):
    assert g[key]==old[key],key
assert all(view(a['bufferView'])==oldview(b['bufferView']) for a,b in zip(g['images'],old['images']))
assert g['nodes'][32]['name']=='Web coat'

tissue=np.load(D/'tissue.npz',allow_pickle=False)
pigment={}
reservoir={}
for i,mesh in enumerate(g['meshes'][:32]):
    for p in mesh['primitives']:
        channels=[p['indices'],*p['attributes'].values()]
        for target in p.get('targets',[]):
            channels.extend(target.values())
        for key in channels:
            assert np.array_equal(read(key),oldread(key)),(i,key)
        u=read(p['attributes']['POSITION'])
        if i in (25,28,30,31):
            src=tissue['p'+str(i)]
            # Map exported vertices back to their original id without assuming that
            # the glTF exporter preserves the order of vertices.
            def order(pos):
                return np.lexsort(pos.T)
            ids=order(src);out=order(u)
            assert np.array_equal(src[ids],u[out]),i
            if i in (25,28):
                c=read(p['attributes']['COLOR_0'])[out,:3]
                target=tissue['c'+str(i)][ids]
                if np.issubdtype(c.dtype,np.integer):c=c.astype(float)/np.iinfo(c.dtype).max
                err=float(np.max(abs(c-target)))
                print('Vertex pigment',i,err,flush=True)
                assert err<.00002
                pigment[g['nodes'][i]['name']]=dict(vertices=len(c),max_linear_error=err)
            else:
                offset=read(p['targets'][0]['POSITION'])[out]
                err=float(np.max(abs(offset-tissue['d'+str(i)][ids]))*1000.)
                assert err<.00001
                reservoir[g['nodes'][i]['name']]=dict(vertices=len(u),max_delta_error_mm=err)

with np.load(D/'selection.npz',allow_pickle=False) as selection:
    ids=selection['ids']
    slots,short,guards=selection['pairs'].T
    assert np.array_equal(ids[slots],guards) and len(slots)==17
    id_sha=sha(ids.astype('<i8').tobytes())
    assert id_sha=='e4d8854ca1b309a6dfee4f3e2da54725d43208e28f638e94c35fc22722cef558'
    assert len(np.unique(ids))==36600
ruff=json.loads((D/'ruff.json').read_text())
changed=np.isin(ids,ruff)
assert changed.any() and len(ruff)==origin['moved_body_strands']
with np.load(D/'stable.npz',allow_pickle=False) as test:
    ears=test['ears']
    assert test['same_color'].all()
    assert np.array_equal(changed,~test['same'])
    assert ears.sum()==3521 and not changed[ears].any()

# Each card occupies four triangles in the original draw order.
part,=g['meshes'][32]['primitives']
# Exporters may reorder duplicated ribbon vertices. Compare the actual triangle stream.
jx=oldread(part['indices']).reshape(-1,12)
ix=read(part['indices']).reshape(-1,12)
for key in [part['attributes']['TEXCOORD_0'],part['attributes']['COLOR_0'],part['targets'][0]['POSITION']]:
    assert np.array_equal(read(key)[ix],oldread(key)[jx]),key
# Reoriented quads regenerate split normals. On stationary cards, Blender's
# sparse normal morph contains small residuals even at zero positional delta.
motion=part['targets'][0]
assert not np.any(read(motion['POSITION'])[ix[changed]])
normal=motion['NORMAL']
assert np.array_equal(read(normal)[ix[~changed]],oldread(normal)[jx[~changed]])
error=max(float(np.linalg.norm(a[indices[changed]],axis=2).max())
          for a,indices in [(read(normal),ix),(oldread(normal),jx)])
assert error < 1.e-4
pk=part['attributes']['POSITION']
nk=part['attributes']['NORMAL']
P=read(pk)[ix]
Q=oldread(pk)[jx]
assert P.shape==Q.shape==(36600,12,3)
assert np.array_equal(read(nk)[ix[~changed]],oldread(nk)[jx[~changed]])
shift=np.max(np.linalg.norm(P-Q,axis=2),axis=1)*1000.
assert np.array_equal(shift>0,changed)
def summary(mask):
    return dict(total=int(mask.sum()),moved=int((mask&changed).sum()),
                moved_over_1um=int((mask&(shift>.001)).sum()),max_mm=round(float(shift[mask].max()),6))
result=dict(sha256=digest,reference_sha256=old_digest,identical_nodes=True,
            identical_materials=True,identical_packed_images=13,identical_non_coat_meshes=32,
            identical_relax_position_channels=len(targets),retained_brow_substitutions=len(slots),
            peak_relax_normal_residual_on_recombed_cards=error,
            identical_hair_draw_uvs=True,identical_hair_tints=True,hair_ids_sha256=id_sha,
            changed_only_on_listed_strands=True,vertex_pigment=pigment,tear_morphs=reservoir,
            body_cards=summary(~ears),ear_cards=summary(ears),
            bytes_vs_helix38=meta['bytes']-args.helix.stat().st_size)
dump('compatibility.json',result)
print('PASS Silvertip 39', result['body_cards'], flush=True)
