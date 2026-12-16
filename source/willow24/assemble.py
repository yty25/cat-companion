"""Apply to the neutral Veil 23 master only. Leave it unchanged on disk."""
from pathlib import Path
import bpy,os,runpy
d=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).name=='companion-veil23.blend'
os.environ.update({'BOW':'1.0','BLOOM':'1.10'})
for name in ['fan24','bloom','shoulder24','tip24']:
    runpy.run_path(str(d/(name+'.py')))
s=bpy.context.scene;s.name='Companion | Willow 24'
s.render.filepath='//willow-portrait.png';s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-willow24.blend'),compress=True)
