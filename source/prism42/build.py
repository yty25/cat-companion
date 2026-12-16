"""Open either of the released Lumen 41 files, then run with Blender 4.5.17."""
from pathlib import Path
import bpy,hashlib,runpy,os
d=Path(__file__).resolve().parent
source=Path(bpy.data.filepath)
inputs={'656aca5333461361e0e929e3826cee7ff08705d6c92c3abe39bd7ed6378a46e3':'prism',
        'f6138531327c35a8ec04fbf44b8ffae21a950d3c1bdda26eec9447f2a6b293a6':'ceiling'}
mode=inputs[hashlib.sha256(source.read_bytes()).hexdigest()]
dest=Path(os.getenv('DEST',str(d))).resolve()
dest.mkdir(parents=True,exist_ok=True)
for script in ('prism.py','blaze.py'):runpy.run_path(str(d/script))
s=bpy.context.scene
s.name='Companion | Prism 42'+(' • Ceiling' if mode=='ceiling' else '')
s.render.filepath='//'+mode+'42.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest/('companion-'+mode+'42.blend')),compress=True)
