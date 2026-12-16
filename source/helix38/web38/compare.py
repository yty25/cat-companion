# Additional checks for the 38 GLB. This runs after the common audit.
assert args.glass
old,oldread,oldview,old_digest=inspect(args.glass)
assert old_digest==reference_sha
for key in ('nodes','materials','images'):
    assert [o['name'] for o in old[key]]==[o['name'] for o in g[key]],key
assert old['textures']==g['textures']
assert all(view(a['bufferView'])==oldview(b['bufferView']) for a,b in zip(g['images'],old['images']))

assert g['nodes']==old['nodes']
assert g['nodes'][32]['name']=='Web coat'
altered={2,4,25,30,31}
tissue=np.load(D/'tissue.npz',allow_pickle=False)
stats={}
pigment={}
reservoir={}
for i,(a,b) in enumerate(zip(g['meshes'],old['meshes'])):
    if i==32: continue
    if i not in (30,31):assert a.get('extras')==b.get('extras')
    pa=a['primitives'];pb=b['primitives']
    assert len(pa)==len(pb)
    shift=[]
    for p,q in zip(pa,pb):
        assert p['material']==q['material']
        assert np.array_equal(read(p['indices']),oldread(q['indices']))
        u=read(p['attributes']['POSITION']);v=oldread(q['attributes']['POSITION'])
        assert u.shape==v.shape
        shift.extend(np.linalg.norm(u-v,axis=1)*1000.)
        if i not in altered:assert np.array_equal(u,v)
        if i not in (30,31):
            assert len(p.get('targets',[]))==len(q.get('targets',[]))
            for k,m in zip(p.get('targets',[]),q.get('targets',[])):
                assert np.array_equal(read(k['POSITION']),oldread(m['POSITION']))
        if i in (1,3):
            assert np.array_equal(read(p['attributes']['TEXCOORD_0']),oldread(q['attributes']['TEXCOORD_0']))
            assert g['materials'][p['material']]==old['materials'][p['material']]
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
    arr=np.array(shift)
    if i in altered:
        stats[g['nodes'][i]['name']]=dict(count_over_1um=int((arr>.001).sum()),peak_mm=round(float(arr.max()),6))
        assert arr.max()>0
print('Altered geometry',stats,flush=True)

def cards(doc,reader,key):
    part=doc['meshes'][32]['primitives'][0]
    ix=reader(part['indices']).reshape(-1,12)
    return reader(part['targets'][0]['POSITION'] if key=='Relax' else part['attributes'][key])[ix]
def new(key):return cards(g,read,key)
def previous(key):return cards(old,oldread,key)
assert np.array_equal(new('TEXCOORD_0'),previous('TEXCOORD_0'))
P=new('POSITION');Q=previous('POSITION')
assert P.shape==Q.shape==(36600,12,3)
shift=np.max(np.linalg.norm(P-Q,axis=2),axis=1)*1000.
tint=np.any(new('COLOR_0')!=previous('COLOR_0'),axis=(1,2))
with np.load(D/'selection.npz',allow_pickle=False) as selection:
    slots,short,guards=selection['pairs'].T
    assert np.array_equal(selection['ids'][slots],guards) and len(slots)==17
    id_sha=sha(selection['ids'].astype('<i8').tobytes())
    assert len(np.unique(selection['ids']))==36600
with np.load(D/'stable.npz',allow_pickle=False) as test:
    stable=test['same']
    unchanged=test['same_color']
    ears=test['ears']
    assert ears.sum()==3521
    assert np.array_equal(P[stable],Q[stable])
    assert not tint[unchanged].any()
    assert not tint[ears].any() and not np.any(new('Relax')[ears])
    assert ((shift>.001)&ears).any() and ((shift>.001)&~ears).any()
    assert tint.any()
    print('cards',int(stable.sum()),int((shift>.001).sum()),int(tint.sum()),flush=True)
    def summary(mask):
        return dict(total=int(mask.sum()),tinted=int((mask&tint).sum()),
                    moved_over_1um=int((mask&(shift>.001)).sum()),max_mm=round(float(shift[mask].max()),6))
    result=dict(sha256=digest,reference_sha256=old_digest,identical_nodes=True,
                identical_eye_uv_and_centres=True,identical_packed_images=13,
                identical_skin_and_whisker_morphs=True,retained_brow_substitutions=len(slots),
                identical_hair_draw_uvs=True,hair_ids_sha256=id_sha,
                changed_meshes=stats,vertex_pigment=pigment,tear_morphs=reservoir,
                cards=summary(~ears),ear_cards=summary(ears),
                bytes_vs_glass33=meta['bytes']-args.glass.stat().st_size)
    dump('compatibility.json',result)
print('PASS Helix 38',flush=True)
