"""Build a GLB and compare against Glass 33. Require the published neutral .blends."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MASTER = 'c1fe663b3049c942db08ea724a7e7b5340183e499070a7f543dfa99fba805c1f'
GLASS = '050122927706794c68abef3813111953948984789df078c65ad6747665b8d3b7'
REF = '882702a683692dfeb008f04b47204cbe133358c7ade1ef4d0fd0ce18cbf13feb'
CHIN = 'ae980cff352818a2cf0c27943a835704a0173ec1a224fb3ae84ddc46ed939adb'

def sha(x):
    return hashlib.sha256(x).hexdigest()

def verified(f, digest):
    text='\n'.join(s.rstrip() for s in f.read_text().splitlines()).strip()+'\n'
    if sha(text.encode()) != digest:
        raise ValueError('Wrong exporter version: '+f.name)
    return text

def replace(s, x, y):
    if s.count(x)!=1: raise ValueError('Unexpected export stage '+x[:30])
    return s.replace(x,y)

def stage(d,base):
    # Reuse the precise card ids, RNG state, UV layout and packing rules of 33.
    g=base/'glass33/web33'
    for name,digest in [('build.py','4e9c3e9058c2dfd58d74829885aa189f9a8b7e43ba64099fc0e7e623591cdf91'),
                        ('verify33.py','a85159fd0b200f6f94035e96ad6cc374b27c0f61ceeed3b4640a59a126617c9a'),
                        ('compare.py','bed5850fc62d4ee45cf64360eb842593534144a7f5256735133f8fbaf1844256')]:
        (d/name).write_text(verified(g/name,digest))
    glass=runpy.run_path(str(d/'build.py'))
    glass['stage'](d,base/'chin30/web30')
    def update(key,s):
        compile(s,key,'exec')
        (d/key).write_text(s)
    update('fingerprints.py',verified(ROOT.parent/'fingerprints.py','d3d82f5fd3fd18f45b053bd5a8de97c968a09176f4c4dbf016241e9b02d4e7f2'))
    update('check_master.py',(ROOT/'verify38.py').read_text())
    neutral=(d/'neutral.py').read_text().replace('lace32','glass33').replace('Lace 32','Glass 33').replace(glass['LACE_MASTER'],GLASS)
    update('neutral.py',neutral)
    def new(name):
        return (d/name).read_text().replace('glass33','helix38').replace('Glass 33','Helix 38').replace(GLASS,MASTER)
    web=replace(new('web_coat.py'),'assert np.array_equal(pos[idx,0],packet[\'points\'][:,0])',"""skin_slots=idx<body_count
    assert np.array_equal(pos[idx[skin_slots],0],packet['points'][skin_slots,0])
    assert np.any(~same[~skin_slots]) and np.any(~same[skin_slots])""")
    update('tissue.py',(ROOT/'tissue.py').read_text())
    web=replace(web,'eye_materials=[',"runpy.run_path(str(D/'tissue.py'))\neye_materials=[")
    update('web_coat.py',web)
    for name in ['edge_sampling.py','seal.py']:
        update(name,new(name))
    morph=new('morph_web.py')
    # Save the actual evaluated reservoirs before the source lid keys are removed.
    morph=replace(morph,'hair_soft=snapshot()',"""hair_soft=snapshot()
tears={s:bpy.data.objects['Tear meniscus.'+s] for s in 'LR'}
def eval_tear(o):
    return read(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices,'co',3)
soft_tears={s:eval_tear(o) for s,o in tears.items()}""")
    morph=replace(morph,'flat=freeze(skin)',"""flat=freeze(skin)
for s,tear in tears.items():
    flat_tear=freeze(tear)
    assert flat_tear.shape_keys is None
    tear.modifiers.clear()
    tear.data=flat_tear
    assert np.max(np.linalg.norm(soft_tears[s]-eval_tear(tear),axis=1))>1e-6""")
    morph=replace(morph,'key10(ob,v+shift)',"""key10(ob,v+shift)
for s,tear in tears.items():
    key10(tear,soft_tears[s])
    key=tear.data.shape_keys.key_blocks['Relax']
    key.value=1.
    bpy.context.view_layer.update()
    assert np.max(abs(eval_tear(tear)-soft_tears[s]))<1e-7
    key.value=0.
    bpy.context.view_layer.update()""")
    update('morph_web.py',morph)
    # Retain the texture allow-list, sparse accessor, image and scene audits.
    audit=new('audit.py').split('if args.lace:')[0].replace(glass['LACE'],REF)
    audit=audit.replace('Lace 32','Glass 33').replace('--lace','--glass').replace('revision=33','revision=38')
    audit=replace(audit,"origin['clarity_values_verified']==44","origin['iris_nodes_verified']==383")
    audit=replace(audit,"'Mystacial and brow whiskers','Web coat'","'Mystacial and brow whiskers','Web coat','Tear meniscus.L','Tear meniscus.R'")
    audit=replace(audit,'(-.15,.32,.85,1.)','(-.175,0.,.11,.15,.32,.85,1.)')
    audit=replace(audit,'Recombed brow and chest hair with 18 sampled brow guards. Iris filaments and reflections use Blender shaders.', 'Reshaped ears, new brow and cheek pigmentation, updated nose and eyelid-linked tears.')
    audit=replace(audit,"controls=['Relax.L'", "web_morph='Relax',web_range=[-.175,1],controls=['Relax.L'")
    audit=replace(audit,"'Real-time hair cards", """'Single shared Relax morph interpolates the neutral and paired 0.85 / 0.75 lid and tear poses.',
                 'Native iris and cornea shaders are not included in the GLB.',
                 'Real-time hair cards""")
    audit+='\n'+(ROOT/'compare.py').read_text()
    update('audit.py',audit)

def main():
    if not __debug__: raise SystemExit('Enable Python assertions.')
    parser=argparse.ArgumentParser()
    parser.add_argument('master',type=Path,nargs='?',default=ROOT.parent/'companion-helix38.blend')
    parser.add_argument('--source',type=Path,default=ROOT.parents[1])
    parser.add_argument('--chin',type=Path,default=Path('companion-chin30.blend'))
    parser.add_argument('--glass',type=Path,default=Path('companion-glass33.blend'))
    parser.add_argument('--reference',type=Path,default=ROOT.parents[2]/'public/models/companion-glass33.glb')
    a=parser.parse_args()
    files=[(a.master,MASTER),(a.chin,CHIN),(a.glass,GLASS),(a.reference,REF)]
    for path,digest in files: assert sha(path.read_bytes())==digest,path.name
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        d=Path(tmp)
        stage(d,a.source.resolve())
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',
                 PYTHONDONTWRITEBYTECODE='1',TMPDIR=tmp,REPORT='structure.json')
        env.pop('PYTHONOPTIMIZE',None)
        for path,script in [(a.chin,'pick.py'),(a.glass,'neutral.py'),(a.master,'web_coat.py')]:
            subprocess.run([env.get('BLENDER','blender'),'-b','--factory-startup','--disable-autoexec','-t','2',
                            str(path.resolve()),'--python-exit-code','1','-P',script],cwd=d,check=True,env=env)
        subprocess.run([sys.executable,'audit.py','--glass',str(a.reference.resolve())],cwd=d,check=True,env=env)
        for path,digest in files: assert sha(path.read_bytes())==digest,path.name
        for name in ('companion-helix38.glb','companion-helix38.json','audit.json','compatibility.json','origin.json'):
            (d/name).replace(ROOT/name)
if __name__=='__main__':
    main()
