from pathlib import Path
import bpy,runpy,os
d=Path(__file__).resolve().parent
os.environ.update({'CROWN':'.48','BEND':'.74'})
for step in ('crown','bend','bib22','neck22'):
    runpy.run_path(str(d/(step+'.py')))
s=bpy.context.scene
s.name='Companion | Plume 22'
s.render.filepath='//portrait-render.png'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-plume22.blend'),compress=True)
