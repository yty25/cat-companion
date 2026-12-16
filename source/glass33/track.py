"""Shift only the key light, leaving the two irises and camera unchanged."""
from pathlib import Path
import os,bpy
script=(Path(__file__).resolve().parent/'study.py').read_text()
lamp=bpy.data.objects['Area']
base=lamp.location.copy()
os.environ.update(LIGHTS='studio',SAMPLES='36')
for label,dx in [('west',-.18),('base',0.),('east',.18)]:
 lamp.location.x=base.x+dx
 bpy.context.view_layer.update()
 os.environ['TAG']=label
 exec(compile(script,'study.py','exec'))
lamp.location=base
bpy.context.view_layer.update()
