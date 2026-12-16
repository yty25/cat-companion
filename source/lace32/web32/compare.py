# Appended by build.py to the Web 30 glTF auditor after it has parsed, validated
# and matched the ordering of the two files. Both accessors include sparse deltas.
assert args.chin and g['nodes'][32]['name']=='Web coat'
for i in range(32):
    parts=g['meshes'][i]['primitives']
    previous=old['meshes'][i]['primitives']
    assert len(parts)==len(previous)
    for p,q in zip(parts,previous):
        assert np.array_equal(read(p['indices']),oldread(q['indices']))
        assert np.array_equal(read(p['attributes']['POSITION']),oldread(q['attributes']['POSITION']))
        assert len(p.get('targets',[]))==len(q.get('targets',[]))
        for a,b in zip(p.get('targets',[]),q.get('targets',[])):
            assert np.array_equal(read(a['POSITION']),oldread(b['POSITION']))

def cards(doc,reader,field):
    part=first(doc,32)
    order=reader(part['indices']).reshape(-1,12)
    vertices=reader(part['targets'][0]['POSITION']) if field=='Relax' else f(doc,reader,32,field)
    return vertices[order]

coat_p=cards(g,read,'POSITION')
coat_q=cards(old,oldread,'POSITION')
assert coat_p.shape==coat_q.shape==(36600,12,3)
shifted=np.max(np.linalg.norm(coat_p-coat_q,axis=-1),axis=1)>1.e-6
tinted=np.any(cards(g,read,'COLOR_0')!=cards(old,oldread,'COLOR_0'),axis=(1,2))
with np.load(D/'stable.npz',allow_pickle=False) as masks:
    stable=masks['same']
    unchanged_tint=masks['same_color']
    ears=masks['ears']
    assert ears.any() and np.all(stable[ears] & unchanged_tint[ears])
    assert np.array_equal(coat_p[stable],coat_q[stable])
    assert np.array_equal(cards(g,read,'Relax')[stable],cards(old,oldread,'Relax')[stable])
    assert not tinted[unchanged_tint].any()
    assert 0<shifted.sum()<len(stable)//5 and tinted.any()
    result.update(unchanged_other_mesh_positions=True,unchanged_skin_and_whisker_morphs=True,
                  same_strand_indices=len(stable),matched_ear_cards=int(ears.sum()),
                  unchanged_curve_geometry=int(stable.sum()),cards_changed_over_1um=int(shifted.sum()),
                  cards_changed_tint=int(tinted.sum()),unchanged_cards=int((stable & ~tinted).sum()))
    dump('compatibility.json',result)
    print('Matching cards, moved, recoloured, ears',len(stable),shifted.sum(),tinted.sum(),ears.sum())
