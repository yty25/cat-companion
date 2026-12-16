"""Rebuild the Silvertip 39 WebGL model and audit changes against Helix 38."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import numpy as np

ROOT = Path(__file__).resolve().parent
MASTER = 'bbbfa86de20863a1673c3ffdd378c962fe13579e0771f772cac8afb202a0d85f'
HELIX = 'c1fe663b3049c942db08ea724a7e7b5340183e499070a7f543dfa99fba805c1f'
REF = 'e1dbfc7e6d3a464c6301ac930ac14ec5734030837ab00aa882106d1d9769a175'
CHIN = 'ae980cff352818a2cf0c27943a835704a0173ec1a224fb3ae84ddc46ed939adb'
EXPORTER = {
    'build.py': '07064333e414ec79fd4b502a87f41da8c49e94620c8c8b6b6ee86814d33b2a89',
    'verify38.py': '3b1aad21892a281aa48ff876b61ff9d3b700eafc498e55298e38bdcd25877061',
    'tissue.py': '4c12082b73a756a229a2a726f700286a24c9fb18ebdcb33b2553abc6b66e1e7d',
    'compare.py': '3995a50a52ff35be4c3ce79b930c60a1b40aa66cb86f9bbedc55bb4a0fdb88a0',
}

def check(path, expected):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, path.name

def stage(d, base, ids):
    # Preserve the 38 selection, RNG, ribbon frames, tear shapes and packing.
    previous = base/'helix38/web38'
    for name, digest in EXPORTER.items():
        check(previous/name, digest)
    helix = runpy.run_path(str(previous/'build.py'))
    helix['stage'](d, base)
    replace = helix['replace']
    def write(key, text):
        compile(text, key, 'exec')
        (d/key).write_text(text)
    def new(key):
        text = (d/key).read_text()
        return text.replace('helix38', 'silvertip39').replace('Helix 38', 'Silvertip 39').replace(HELIX, MASTER)
    values = np.load(ids, allow_pickle=False) if ids.suffix == '.npy' else np.asarray(json.loads(ids.read_text()))
    assert values.ndim == 1 and values.dtype.kind in 'iu' and len(values) == 50748
    assert values.min() >= 0 and values.max() < 509091 and len(values) == len(np.unique(values))
    (d/'ruff.json').write_text(json.dumps(sorted(values.tolist())))

    neutral = (d/'neutral.py').read_text().replace('glass33','helix38').replace('Glass 33','Helix 38')
    neutral = replace(neutral, helix['GLASS'], HELIX)
    write('neutral.py', neutral + """
runpy.run_path(str(D/'fingerprints.py'))
(D/'structure.json').rename(D/'baseline.json')
""")
    verify = new('check_master.py')
    verify = replace(verify, '    assert signature==', """    baseline=json.loads((here/'baseline.json').read_text())
    assert baseline.keys()==result.keys()
    assert {k for k in baseline if baseline[k]!=result[k]}=={'coat'}
    assert digest(json.dumps(baseline,sort_keys=True,separators=(',',':')).encode())==""")
    verify = replace(verify, '    assert len(ids)==2384', """    assert len(ids)==2384
    assert np.array_equal(np.flatnonzero(moved),json.loads((here/'ruff.json').read_text()))
    assert not recolored.any()""")
    verify = replace(verify, "raw[:,0],old['raw'][:,0]", "raw[:,:2],old['raw'][:,:2]")
    verify = replace(verify, 'reference_version=33', 'reference_version=38,stable_first_segments=True')
    write('check_master.py', verify)
    coat = replace(new('web_coat.py'), 'np.any(~same[~skin_slots])', 'np.all(same[~skin_slots])')
    write('web_coat.py', coat)
    for key in ('seal.py','edge_sampling.py'):
        write(key, new(key))

    audit = new('audit.py').split('# Additional checks')[0]
    audit = replace(audit, helix['REF'], REF)
    audit = audit.replace('--glass','--helix').replace('Glass 33','Helix 38')
    audit = replace(audit, 'revision=38', 'revision=39')
    audit = replace(audit, 'Reshaped ears, new brow and cheek pigmentation, updated nose and eyelid-linked tears.',
                    'Recombed ruff with preserved first segments, pigmentation and eyelid-linked tears.')
    write('audit.py', audit + '\n' + (ROOT/'compare.py').read_text())

def main():
    if not __debug__: raise SystemExit('Enable Python assertions.')
    parser=argparse.ArgumentParser()
    parser.add_argument('master',type=Path,nargs='?',default=ROOT.parent/'companion-silvertip39.blend')
    parser.add_argument('--source',type=Path,default=ROOT.parents[1])
    parser.add_argument('--chin',type=Path,default=Path('companion-chin30.blend'))
    parser.add_argument('--helix',type=Path,default=Path('companion-helix38.blend'))
    parser.add_argument('--reference',type=Path,default=ROOT.parents[2]/'public/models/companion-helix38.glb')
    parser.add_argument('--ids',type=Path,default=ROOT.parent/'ruff.json')
    a=parser.parse_args()
    files=[(a.master,MASTER),(a.chin,CHIN),(a.helix,HELIX),(a.reference,REF)]
    for path,digest in files: check(path,digest)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        d=Path(tmp)
        stage(d,a.source.resolve(),a.ids)
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',
                 PYTHONDONTWRITEBYTECODE='1',TMPDIR=tmp,REPORT='structure.json')
        env.pop('PYTHONOPTIMIZE',None)
        for path,script in [(a.chin,'pick.py'),(a.helix,'neutral.py'),(a.master,'web_coat.py')]:
            subprocess.run([env.get('BLENDER','blender'),'-b','--factory-startup','--disable-autoexec','-t','2',
                            str(path.resolve()),'--python-exit-code','1','-P',script],cwd=d,check=True,env=env)
        subprocess.run([sys.executable,'audit.py','--helix',str(a.reference.resolve())],cwd=d,check=True,env=env)
        for path,digest in files: check(path,digest)
        for name in ('companion-silvertip39.glb','companion-silvertip39.json','audit.json','compatibility.json','origin.json'):
            (d/name).replace(ROOT/name)
if __name__=='__main__':
    main()
