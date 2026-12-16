"""Check the saved ear asset, not the temporary sculpt. Exercise independent rotations."""
from pathlib import Path
import json,hashlib
here=Path(__file__).resolve().parent
r={}
exec((here/'verify_ears.py').read_text().split('before={s:')[0],r)
bpy=r['bpy'];np=r['np']
T={}
src=Path(bpy.data.filepath)
sha=hashlib.sha256(src.read_bytes()).hexdigest()
cases=[('saved',{})]
if src.stem=='companion-silvertip39':
    exec((here/'check_deformation.py').read_text().split('def hair_roots():')[0],T)
    T['sub'].show_viewport=True
    for a in [-18.,0.,18.]:
        for b in [-18.,0.,18.]:
            cases.append((f'{a:.0f},{b:.0f}',{'Ear.R':((.58,1,.07),a),'Ear.L':((-.49,1,-.025),b),'Head':((1,0,0),-26.)}))
    cases.append(('restore',{}))
base={}
report=[]
for key,pose in cases:
    if T:T['set_pose'](pose)
    bpy.context.view_layer.update()
    for side in 'LR':
        item=r['checkpoint'](side,key)
        if not side in base:base[side]=item
        assert item['inter']==[0,0] and item['check']==base[side]['check']
        ratio=item['lengths']/base[side]['lengths']
        if key=='restore':assert np.max(abs(item['root']-base[side]['root']))<.001
        report.append(dict(pose=key,side=side,intersections=item['inter'],min_ratio=float(ratio.min()),max_ratio=float(ratio.max()),max_travel_mm=float(np.linalg.norm(item['root']-base[side]['root'],axis=1).max())))
assert sha==hashlib.sha256(src.read_bytes()).hexdigest()
(here/(src.stem+'-ears.json')).write_text(json.dumps(dict(sha256=sha,curves=37200,root_offset_mm=.058,tolerance_mm=.0006,results=report),indent=2)+'\n')
print('EAR PASS',src.stem,len(cases))
