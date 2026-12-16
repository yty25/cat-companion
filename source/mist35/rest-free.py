from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy,numpy as np,json,hashlib
here=Path(__file__).resolve().parent
master=Path(bpy.data.filepath)
assert master.name=='companion-rest35.blend'
skin=bpy.data.objects['Feline skin']
coat=bpy.data.objects['Combed undercoat and guard hairs']
assert skin.modifiers['Subdivision | editable cage'].show_viewport
ids=np.load(here/'brows.npy')
helpers=(here/'verify_angles.py').read_text()
exec(helpers[helpers.index('def strands():'):helpers.index('# Membership')])
exec(helpers[helpers.index('def distances(points):'):helpers.index('    return d\n',helpers.index('def distances(points):'))+13])
pose=lambda name:None
poses=['relaxed']
s=(here/'through.py').read_text()
exec(s[s.index('def hit('):s.index('set_pose({})')])
a=distances(strands()[ids])
report.update(min_mm=float(a.min()),n=int(a.size),below=int((a<0).sum()))
(here/'rest-free.json').write_text(json.dumps(report,indent=2)+'\n')
print('V35 relaxed:',report['n'], report['min_mm'],report['below'])
