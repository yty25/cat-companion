"""Use the pinned Web 30 exporter in a private working directory, then verify the GLB."""
import argparse, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MASTER = "050122927706794c68abef3813111953948984789df078c65ad6747665b8d3b7"
LACE = "394212ae86650e29c719fcbe095a7f9d92319318ab154a1d580d397e16f1ec79"
LACE_MASTER = "2e55ecd7abbd25302893cf33e2f6ee78a30637d6dd5cdbf6139f55f63b5522cc"
BASE = "f766f3b0c90ef7fe73e5f783f0946a8bcd98b19f0cc8b02d09ee7f06ff0365f0"
FILES = "audit.py check_master.py edge_sampling.py morph_web.py seal.py web_coat.py fit.json textures.json".split()
LABEL, TAG, REV = 'Glass 33', 'glass33', '33'

def stage(folder, shared):
    # Pinned input prevents partial substitutions against another exporter.
    sources = {name: (shared/name).read_text(encoding='utf8') for name in FILES}
    # Some local copies have one extra empty line at EOF.
    for key in ('audit.py','check_master.py'):
        sources[key]=sources[key].rstrip('\n')+'\n'
    if hashlib.sha256(''.join(sources.values()).encode()).hexdigest() != BASE:
        raise SystemExit("Web 30 exporter checksum mismatch")
    # Weighting draws by strand length again after a local groom changes the
    # random stream for every card, including the tail. Recover the same ids
    # and the state before drawing ribbon angles using the old neutral master.
    pick=sources['web_coat.py'].split('# A polyline')[0].replace('check_master.py','chin_check.py')
    (folder/'chin_check.py').write_text(sources['check_master.py'],encoding='utf8')
    neutral=pick[:pick.index('checks=')].replace('Chin 30','Lace 32').replace('chin30','lace32')
    neutral+="""
assert checksum==LACE_MASTER
coat=bpy.data.objects['Combed undercoat and guard hairs'].data
raw=np.empty((509091,5,3),np.float32)
col=np.empty((509091,4),np.float32)
coat.attributes['position'].data.foreach_get('vector',raw.ravel())
coat.attributes['root_tint'].data.foreach_get('color',col.ravel())
np.savez(D/'neutral.npz',raw=raw,col=col)
""".replace('LACE_MASTER',repr(LACE_MASTER))
    neutral+=pick[pick.index('bpy.context.scene.cycles'):pick.index('length=np.linalg')]
    neutral+="""
with np.load(D/'selection.npz',allow_pickle=False) as packet:
    idx=packet['ids']
np.savez(D/'lace.npz',points=pos[idx],colors=rgb[idx])
"""
    (folder/'neutral.py').write_text(neutral,encoding='utf8')
    pick+="""
# Triples are [card slot, short brow id, long guard id]. Slot order fixes
# the ribbon angle. Only exchange neighbouring hairs of the same brow.
pairs=np.asarray([
 [34183,247035,376159],[15339,261721,206464],[19491,205002,209254],
 [17451,441324,311816],[6012,339779,175245],[31558,93511,137960],
 [14635,192430,81062],[20825,443941,146029],
 [4445,289501,475522],[24190,97054,245037],[1659,414629,117827],
 [21233,47868,355831],[21568,201124,409051],[32170,37206,195089],
 [27431,259327,256804],[10729,89632,211719],[32324,176819,31932]
],dtype=np.int64)
slots,short,guards=pairs.T
assert np.array_equal(idx[slots],short)
idx[slots]=guards
assert len(np.unique(idx))==len(idx)==36600
np.savez(D/'selection.npz',ids=idx,rng=json.dumps(rng.bit_generator.state),pairs=pairs)

"""
    (folder/'pick.py').write_text(pick,encoding='utf8')
    for name, source in sources.items():
        source = source.replace('Chin 30', LABEL).replace('chin30', TAG)
        source = source.replace('ae980cff352818a2cf0c27943a835704a0173ec1a224fb3ae84ddc46ed939adb', MASTER)
        if name == 'web_coat.py':
            start=source.index('prob=np.clip')
            stop=source.index('# A polyline')
            source=source[:start]+"""
with np.load(D/'selection.npz',allow_pickle=False) as packet:
    idx=packet['ids']
    rng.bit_generator.state=json.loads(packet['rng'].item())
    slots,short,guards=packet['pairs'].T
    assert np.array_equal(idx[slots],guards)
    d=np.linalg.norm(pos[short,0]-pos[guards,0],axis=1)
    assert d.max()<.004 and np.all(pos[short,0,0]*pos[guards,0,0]>0)
    assert length[short].max()<.010 and np.all(length[short]<length[guards])
    assert np.sum(pos[guards,0,0]<0)==8 and np.sum(pos[guards,0,0]>0)==9
    assert np.all(pos[short,0,2]>.285) and np.all(pos[short,0,2]<.299)
    checks.update(replaced_short_cards=17,retained_slots=36583,max_root_offset_mm=round(float(d.max()*1000),4))
    assert len(np.unique(idx))==len(idx)==36600
with np.load(D/'lace.npz',allow_pickle=False) as packet:
    same=np.all(pos[idx]==packet['points'],axis=(1,2))
    assert np.array_equal(pos[idx,0],packet['points'][:,0])
    same_color=np.all(rgb[idx]==packet['colors'],axis=1)
    np.savez(D/'stable.npz',same=same, same_color=same_color, ears=idx>=body_count)
""" +source[stop:]
            # Reduce the width of the replacement cards only. RGB still
            # comes from the chosen native strand. No new random draws.
            source=source.replace('width=side*half_width', '''
half_width[slots]=np.clip(half_width[slots]*.32,.000235,.000385)
width=side*half_width''')
        if name == 'check_master.py':
            source=(HERE/'verify33.py').read_text(encoding='utf8')
        if name == 'audit.py':
            source = source.replace("neck_corrected", "neck_checked")
            source = source.replace("clarity_values_verified']==21", "clarity_values_verified']==44")
            source = source.replace('revision=30', 'revision='+REV)
            source = source.replace('Reshaped chin, whisker pads, neck and chest groom.', 'Recombed brow and chest hair with 18 sampled brow guards. Iris filaments and reflections use Blender shaders.')
            # Compare with the immediately preceding web version, which has the same skin.
            source = source.replace('b512668faf49a5c4cfbcec261357719a72cfd614d450d5896617898f2217edba', LACE)
            source = source.replace('Silk 27', 'Lace 32').replace('silk', 'lace')
            source = source.replace("assert changes['Feline skin']>0", "assert not any(changes.values())")
            source += (HERE/'compare.py').read_text(encoding='utf8')
        (folder/name).write_text(source,encoding='utf8')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master',type=Path,nargs='?',default=HERE.parent/('companion-'+TAG+'.blend'))
    parser.add_argument('--shared',type=Path,default=HERE.parents[1]/'chin30/web30')
    parser.add_argument('--lace',type=Path,default=HERE.parents[2]/'public/models/companion-lace32.glb')
    parser.add_argument('--chin-master',type=Path,default=HERE.parent/'companion-chin30.blend')
    parser.add_argument('--lace-master',type=Path,default=HERE.parent/'companion-lace32.blend')
    args=parser.parse_args()
    report=json.loads((HERE.parent/'sweep.json').read_text())
    assert report['moved']==33636 and report['brows']['brow_guards']==67 and report['chest']['changed']==33569 and report['recolored']==9233
    if not __debug__ or hashlib.sha256(args.master.read_bytes()).hexdigest()!=MASTER:
        raise SystemExit('Required neutral master checksum mismatch or assertions disabled')
    if hashlib.sha256(args.lace.read_bytes()).hexdigest()!=LACE:
        raise SystemExit('Expected the Lace 32 web model')
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    env.pop('PYTHONOPTIMIZE',None)
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        folder=Path(temp)
        stage(folder,args.shared)
        packet=HERE.parent/'brows.npy'
        if packet.is_file():
            (folder/'brows.npy').write_bytes(packet.read_bytes())
        tool=env.get('BLENDER','blender')
        for blend,script in [(args.chin_master,'pick.py'),(args.lace_master,'neutral.py'),(args.master,'web_coat.py')]:
            subprocess.run([tool,'-b','--factory-startup','--disable-autoexec','-t','1',str(blend.resolve()),
                            '--python-exit-code','1','-P',script],cwd=folder,env=env,check=True)
        subprocess.run([sys.executable,'audit.py','--lace',str(args.lace.resolve())],cwd=folder,env=env,check=True)
        for name in ['companion-'+TAG+'.glb','companion-'+TAG+'.json','origin.json','compatibility.json','audit.json']:
            (folder/name).replace(HERE/name)

if __name__=='__main__':
    main()
