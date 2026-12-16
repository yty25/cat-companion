from pathlib import Path
import bpy,os,runpy
d=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).name=='companion-plume22.blend'
os.environ.update({'MIST':'.855','CUSHION':'1.05','RATIO':'1.445'})
for name in ['relax','fibre23','cushion','daylight','train23']:
    runpy.run_path(str(d/(name+'.py')))
s=bpy.context.scene;s.name='Companion | Veil 23'
s.render.filepath='//portrait-render.png'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-veil23.blend'),compress=True)
