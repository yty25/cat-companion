from pathlib import Path
import bpy, runpy, hashlib, numpy as np
d=Path(__file__).resolve().parent
p=Path(bpy.data.filepath)
assert hashlib.sha256(p.read_bytes()).hexdigest()=='0185d924fff4a031d9239fe18d9ed4a8ef742e134b755f66c74d20add096ec19'
skin=bpy.data.objects['Feline skin']
def raw():
    return str([([tuple(v.co) for v in skin.data.vertices]),[tuple((g.group,g.weight) for g in v.groups) for v in skin.data.vertices],[(k.name,k.value) for k in skin.data.shape_keys.key_blocks]])
baseline=raw()
for f in ['dew.py','wisp.py']:runpy.run_path(str(d/f))
assert baseline==raw()
scene=bpy.context.scene;scene.name='Companion | Dew 29'
scene.render.filepath='//dew29.png'
scene.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-dew29.blend'),compress=True)
