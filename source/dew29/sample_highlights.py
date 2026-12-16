import json
from pathlib import Path
from PIL import Image
import numpy as np
p=Path(__file__).resolve().parent
stats={}
for name in ['west','north','east']:
    raw=np.asarray(Image.open(p/(name+'.png')).convert('RGB'))
    assert raw.shape==(310,700,3)
    row=[]
    for cx in (185,515):
        zz,xx=np.indices(raw.shape[:2])
        lum=raw.min(axis=2)
        col=(abs(xx-cx)<42)&(abs(zz-140)<19)&(lum>170)
        assert 5<col.sum()<240
        wt=(lum[col]*1.-169.)**2
        row.append(round(float(np.sum(xx[col]*wt)/np.sum(wt)),2))
    stats[name]=row
print(stats)
assert (np.diff(np.array(list(stats.values())),axis=0)>3.).all()
(p/'glints.json').write_text(json.dumps({'camera_px':[700,310],'highlight_centroids_x_px':stats},indent=2)+'\n')
