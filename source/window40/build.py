"""Window 40. Rebuild from Silvertip 39, without any external assets."""
from pathlib import Path
import hashlib,runpy,bpy
d=Path(__file__).resolve().parent
source=Path(bpy.data.filepath)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='bbbfa86de20863a1673c3ffdd378c962fe13579e0771f772cac8afb202a0d85f'
for module in ('window.py','transmission.py'):
    runpy.run_path(str(d/module))
s=bpy.context.scene
s.name='Companion | Window 40'
s.render.filepath='//window40.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-window40.blend'),compress=True)
import json,numpy as np
for key,file in [('brows','fringe'),('ruff','ruff')]:
    np.save(d/(key+'.npy'),np.array(json.loads((d/(file+'.json')).read_text()),dtype=int))
