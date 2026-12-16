import bpy
from pathlib import Path
s=bpy.context.scene
s.render.filepath=str(Path(__file__).with_name('ceiling.png'))
bpy.ops.render.render(write_still=True)
