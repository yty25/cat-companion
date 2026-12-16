from pathlib import Path
d=Path(__file__).resolve().parent
exec((d/'nook23.py').read_text().split('    bpy.ops.render.render(')[0])
rig.name=rig.data.name='Pose study | Close portrait'
rig.show_in_front=False;rig.hide_render=True
for ob in objects:
    for mod in ob.modifiers:
        if mod.type=='ARMATURE':mod.name='Downward glance'
s.render.filepath='//nook-replay.png'
s.name='Companion | Downward glance'
s.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
for screen in bpy.data.screens:
 for area in screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=0
        sp.overlay.show_overlays=False
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(d/'companion-nook23.blend'),compress=True)
