# Appended by build.py to the Web 30 glTF auditor after it has parsed, validated
# and matched the ordering of the two files. Both accessors include sparse deltas.
assert args.lace and g['nodes'][32]['name']=='Web coat'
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
with np.load(D/'selection.npz',allow_pickle=False) as selection:
    pairs=selection['pairs']
    slots,short,guards=pairs.T
    replaced=np.zeros(len(shifted),bool)
    replaced[slots]=True
    assert replaced.sum()==17 and shifted[slots].all()
    assert np.array_equal(selection['ids'][slots],guards)
with np.load(D/'stable.npz',allow_pickle=False) as masks:
    stable=masks['same']
    unchanged_tint=masks['same_color']
    ears=masks['ears']
    assert ears.any() and np.all(stable[ears] & unchanged_tint[ears])
    assert np.array_equal(coat_p[stable],coat_q[stable])
    assert np.array_equal(cards(g,read,'Relax')[stable],cards(old,oldread,'Relax')[stable])
    assert not tinted[unchanged_tint & ~replaced].any()
    assert 0<shifted.sum()<len(stable)//5 and tinted.any()
    result.update(unchanged_other_mesh_positions=True,unchanged_skin_and_whisker_morphs=True,
                  same_strand_indices=int((~replaced).sum()),matched_ear_cards=int(ears.sum()),
                  unchanged_curve_geometry=int(stable.sum()),cards_changed_over_1um=int(shifted.sum()),
                  cards_changed_tint=int(tinted.sum()),unchanged_cards=int((stable & ~tinted).sum()))
    dump('compatibility.json',result)
    print('Matching cards, moved, recoloured, ears',int((~replaced).sum()),shifted.sum(),tinted.sum(),ears.sum())
with np.load(D/'regions.npz',allow_pickle=False) as regions:
    brows,chest,color=(regions[k] for k in ('brows','chest','color'))
    assert np.array_equal(brows|chest,~stable) and np.array_equal(color,~unchanged_tint)
    assert np.array_equal(shifted,brows|chest) and (brows & shifted).any() and (chest & shifted).any()
    assert np.all(brows[slots]) and brows.sum()==18
    assert (color & tinted).any() and not (tinted & ~color & ~replaced).any()
    # A ribbon has two vertices at the middle, identified by their UVs.
    u=cards(g,read,'TEXCOORD_0')[slots]
    q=coat_p[slots]
    def at(x):
        mask=(u[:,:,0]==x)&(u[:,:,1]==.5)
        assert mask.any(axis=1).all()
        return q[np.arange(len(q)),np.argmax(mask,axis=1)]
    widths=np.linalg.norm(at(1.)-at(0.),axis=1)*1000
    assert widths.min()>.469 and widths.max()<.771
    result.update(replaced_short_cards=int(replaced.sum()),replaced_brow_slots=pairs.tolist(),
                  replacement_tint_changes=int(tinted[slots].sum()),
                  encoded_changes_same_strand=int((tinted & ~replaced).sum()),
                  replacement_mid_width_mm=[round(float(k),3) for k in (widths.min(),widths.max())])
    assert g['materials']==old['materials'] and g['nodes']==old['nodes']
    result.update(changed_brow_cards=int((brows & shifted).sum()),changed_chest_cards=int((chest & shifted).sum()),
                  sampled_recolored_brow_cards=int(color.sum()),changed_brow_colors_encoded=int(tinted.sum()),
                  matching_materials_and_nodes=True)
    dump('compatibility.json',result)
    print('Brow, chest, encoded tints',result['changed_brow_cards'],result['changed_chest_cards'],result['changed_brow_colors_encoded'])
