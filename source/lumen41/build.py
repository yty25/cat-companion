"""Blender 4.5 LTS. Open the released Window 40 master, then run once for each mode."""
import os,hashlib,runpy,bpy,shutil,tempfile
from pathlib import Path
d=Path(__file__).resolve().parent
source=Path(bpy.data.filepath)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='eb272515fbb7e1809e8c8af6772c029a12c5a38a076d337e3262963ac3783dac'
dest=Path(os.environ.get('DEST',str(d))).resolve()
dest.mkdir(parents=True,exist_ok=True)
mode=os.getenv('POSE','lumen')
assert mode in ['lumen','ceiling']
assert not os.getenv('SAVE')
s=bpy.context.scene
raised=mode=='ceiling'
if raised:
    previous=Path(os.getenv('WINDOW_SOURCE',str(d.parent/'window40')))
    with tempfile.TemporaryDirectory() as tmp:
        for file in ['check_deformation.py','room.py','high.py','ceiling_reflection.py']:
            shutil.copyfile(previous/file,Path(tmp)/file)
        runpy.run_path(str(Path(tmp)/'room.py'))
    s.cycles.samples=58
    s.render.resolution_x=1694;s.render.resolution_y=1540
    runpy.run_path(str(d/'overhead.py'))
aim=runpy.run_path(str(d/'focus.py'))['install']
target=aim((.061,-.660,-.047),True) if raised else aim((0.,-.91,.021),False)
s.name='Companion | Lumen 41'+(' • Ceiling' if raised else '')
s.render.filepath='//'+mode+'41.png'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='DESELECT')
target.select_set(True)
bpy.context.view_layer.objects.active=target
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest/('companion-'+mode+'41.blend')),compress=True)
