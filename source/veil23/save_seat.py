"""Down-gaze material study. The reflector is a physical card in the room."""
from pathlib import Path
import os,bpy,json,runpy
d=Path(__file__).resolve().parent
exec((d/'nook23.py').read_text().split('    bpy.ops.render.render(')[0])
w=(d/'window.py').read_text()
exec(w[w.index('def fill('):w.index("fill('Upper half")])
from mathutils import Vector
eye=Vector((.044,-.238,.25))
def bounce(name,c,w,h,gain,colour):
    fill(name,c,w,h,gain)
    pane=bpy.data.objects[name]
    pane.rotation_euler=(eye-Vector(c)).to_track_quat('Y','Z').to_euler()
    nt=pane.data.materials[0].node_tree
    emission=next(n for n in nt.nodes if n.type=='EMISSION')
    emission.inputs[0].default_value=(*colour,1.)
    pane.data.materials[0].cycles.emission_sampling='NONE'
tint=(.79,.909,1.)
bounce('Side window',(.282,-.404,.1734),.048,.033,12,tint)
bounce('Side window, mullion',(.263,-.403,.149),.033,.013,14.,(.7,.84,1.))
bounce('Light wall',(.361,-.640,.08),.63,.57,1.6,(.788,.877,1.))
bounce('Shade',(-.13,-.54,.044),.39,.27,1.58,(.782,.863,1.))
bounce('Transom',(.291,-.37,.121),.027,.018,75,(1.,.961,.889))
bounce('Lower light',(.216,-.446,.068),.19,.225,0.9,(.697,.82,1.))
s.render.filepath='//seat.png'
s.name='Companion | Window seat'
rig.name=rig.data.name='Pose study | Close portrait'
rig.show_in_front=False;rig.hide_render=True
for ob in objects:
    for mod in ob.modifiers:
        if mod.type=='ARMATURE':mod.name='Downward glance'
for screen in bpy.data.screens:
 for area in screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=0
        sp.overlay.show_overlays=False
bpy.context.view_layer.update()
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-seat23.blend'),compress=True)
