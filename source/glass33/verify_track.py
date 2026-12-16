from PIL import Image
import numpy as np,json
from pathlib import Path
d=Path(__file__).resolve().parent
centres=[]
for f in ('west','base','east'):
 a=np.asarray(Image.open(d/(f+'-studio.png')))[...,:3].mean(-1)
 pair=[]
 for side in (0,460):
    y,x=np.where(a[110:290,side+135:side+325]>190)
    # Restrict to the pupil so a stray bright brow hair cannot pull the centroid.
    core=np.hypot(x-90,y-90)<55.
    x,y=x[core],y[core]
    assert 30<len(x)<200
    pair.append([round(float(x.mean()+side+135),3),round(float(y.mean()+110),3)])
 centres.append(pair)
t=np.array(centres)
assert (np.diff(t[:,:,0],axis=0)>1).all() and np.ptp(t[:,:,1],axis=0).max()<.6
r=dict(dx_m=[-.18,0,.18],centroids_px=centres,shift_px=(t[2,:,0]-t[0,:,0]).round(3).tolist(),width_px=920,scope='Camera, gaze and corneal geometry fixed. Main light shifted along local x. Mean RGB above 190 on the visible eye surface.')
print(r)
(d/'light-travel.json').write_text(json.dumps(r,indent=2)+'\n')
