"""Use the pinned Web 30 exporter in a private working directory, then verify the GLB."""
import argparse, hashlib, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MASTER = "2e55ecd7abbd25302893cf33e2f6ee78a30637d6dd5cdbf6139f55f63b5522cc"
CHIN = "569ee8aaa3f4d7dbe7bfdf2781466336499d7ece249e7dfbe48f60693ad7acea"
BASE = "f766f3b0c90ef7fe73e5f783f0946a8bcd98b19f0cc8b02d09ee7f06ff0365f0"
FILES = "audit.py check_master.py edge_sampling.py morph_web.py seal.py web_coat.py fit.json textures.json".split()
LABEL, TAG, REV = 'Lace 32', 'lace32', '32'

def stage(folder, shared):
    # Pinned input prevents partial substitutions against another exporter.
    sources = {name: (shared/name).read_text(encoding='utf8') for name in FILES}
    if hashlib.sha256(''.join(sources.values()).encode()).hexdigest() != BASE:
        raise SystemExit("Web 30 exporter checksum mismatch")
    # Weighting draws by strand length again after a local groom changes the
    # random stream for every card, including the tail. Recover the same ids
    # and the state before drawing ribbon angles using the old neutral master.
    neck=sources['check_master.py'].replace("    print('Chin 30 master:",
         "    np.save(folder/'neck.npy',raw[ids])\n    print('Chin 30 master:")
    (folder/'chin_check.py').write_text(neck,encoding='utf8')
    pick=sources['web_coat.py'].split('# A polyline')[0].replace('check_master.py','chin_check.py')
    pick+="""
np.savez(D/'selection.npz', ids=idx, rng=json.dumps(rng.bit_generator.state), points=pos[idx], colors=rgb[idx])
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
    assert len(np.unique(idx))==len(idx)==36600
    same=np.all(pos[idx]==packet['points'],axis=(1,2))
    assert np.array_equal(pos[idx,0],packet['points'][:,0])
    same_color=np.all(rgb[idx]==packet['colors'],axis=1)
    np.savez(D/'stable.npz',same=same, same_color=same_color, ears=idx>=body_count)
""" +source[stop:]
        if name == 'check_master.py':
            source = source.replace("falloff',4,.307", "falloff',4,.63352 if suffix=='L' else .72898")
            source = source.replace("falloff',2,.663)", """falloff',2,.71)
        light = .86 * (1.03 if suffix == 'L' else 1.12)
        check(n, 'Skylight | Iris bounce', 0, np.array([.041,.061,.084])*light)
        assert n['Skylight | Transmission'].outputs[0].is_linked""")
            source = source.replace('21 iris', '23 iris').replace('clarity_values_verified=21', 'clarity_values_verified=23')
            # Two previous neck study guides lie on the outer brow fringe.
            # Preserve their roots and compare every other neck point exactly.
            # The optional brow packet shares a filename with the old neck
            # correction so only the old master reads the old companion packet.
            start=source.index('    assert digest==')
            source=source[:start]+"""
    former=np.load(folder/'neck.npy',allow_pickle=False)
    assert sha(former.astype('<f4').tobytes())==proof['corrected_f32_sha256']
    assert np.array_equal(former[:,0],raw[ids,0])
    moved=ids[np.any(raw[ids]!=former,axis=(1,2))].tolist()
    assert moved==[149546,450818],moved
    return dict(neck_checked=len(ids),neck_f32_sha256=digest,neck_new_groom=moved,clarity_values_verified=23)
"""
        if name == 'audit.py':
            source = source.replace("neck_corrected", "neck_checked")
            source = source.replace("clarity_values_verified']==21", "clarity_values_verified']==23")
            source = source.replace('revision=30', 'revision='+REV)
            source = source.replace('Reshaped chin, whisker pads, neck and chest groom.', 'Recombed cheek fans and revised face pigment.')
            # Compare with the immediately preceding web version, which has the same skin.
            source = source.replace('b512668faf49a5c4cfbcec261357719a72cfd614d450d5896617898f2217edba', CHIN)
            source = source.replace('Silk 27', 'Chin 30').replace('silk', 'chin')
            source = source.replace("assert changes['Feline skin']>0", "assert not any(changes.values())")
            source += (HERE/'compare.py').read_text(encoding='utf8')
        (folder/name).write_text(source,encoding='utf8')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master',type=Path,nargs='?',default=HERE.parent/('companion-'+TAG+'.blend'))
    parser.add_argument('--shared',type=Path,default=HERE.parents[1]/'chin30/web30')
    parser.add_argument('--chin',type=Path,default=HERE.parents[2]/'public/models/companion-chin30.glb')
    parser.add_argument('--chin-master',type=Path,default=HERE.parent/'companion-chin30.blend')
    args=parser.parse_args()
    if not __debug__ or hashlib.sha256(args.master.read_bytes()).hexdigest()!=MASTER:
        raise SystemExit('Required neutral master checksum mismatch or assertions disabled')
    if hashlib.sha256(args.chin.read_bytes()).hexdigest()!=CHIN:
        raise SystemExit('Expected the Chin 30 web model')
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    env.pop('PYTHONOPTIMIZE',None)
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        folder=Path(temp)
        stage(folder,args.shared)
        tool=env.get('BLENDER','blender')
        for blend,script in [(args.chin_master,'pick.py'),(args.master,'web_coat.py')]:
            subprocess.run([tool,'-b','--factory-startup','--disable-autoexec','-t','1',str(blend.resolve()),
                            '--python-exit-code','1','-P',script],cwd=folder,env=env,check=True)
        subprocess.run([sys.executable,'audit.py','--chin',str(args.chin.resolve())],cwd=folder,env=env,check=True)
        for name in ['companion-'+TAG+'.glb','companion-'+TAG+'.json','origin.json','compatibility.json','audit.json']:
            (folder/name).replace(HERE/name)

if __name__=='__main__':
    main()
