"""Test the frontal aperture on the evaluated skin and the source iris and shell."""
import bpy, numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent
dg=bpy.context.evaluated_depsgraph_get()
def lookup(name):
    o=bpy.data.objects[name].evaluated_get(dg)
    vert=[o.matrix_world@v.co for v in o.data.vertices]
    faces=[list(p.vertices) for p in o.data.polygons]
    tree=BVHTree.FromPolygons(vert,faces)
    if name!='Feline skin':
        overlap=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j])]
        print(name,'self intersections',len(overlap))
        assert not overlap,(name,overlap[:3])
    return tree
def distance(tree,x,z):
    result=tree.ray_cast((x,-.36,z),(0,1,0))
    return result[3] if result[0] is not None else 1
skin7=lookup('Feline skin')
report={}
for sign,side in [(-1,'R'),(1,'L')]:
    pinna=lookup('Pinna.'+side)
    cornea=lookup('Corneal film.'+side);iris=lookup('Eye.'+side)
    tear=lookup('Tear meniscus.'+side)
    pos=sign*.0193;h=.2758
    depth=distance(iris,pos,h)-distance(cornea,pos,h)
    assert .0003<depth<.002
    stat={'iris_depth_mm':round(1000*depth,3)}
    for key,tree in [('dome',cornea),('iris',iris)]:
        arcs=[];holes=[]
        for a in np.linspace(0,2*np.pi,240,endpoint=False):
            rads=np.linspace(0,.0104,105)
            pts=[(pos+r*np.cos(a),h+r*np.sin(a)) for r in rads]
            vis=np.array([distance(tree,x,z)<distance(skin7,x,z) for x,z in pts])
            assert vis[0] and not vis[-1]
            if np.any(np.diff(vis.astype(int))>0):holes.append(round(float(np.degrees(a)),2))
            arcs.append(float(rads[vis].max()*1000))
        stat[key]={'sampled_rays':len(arcs),'multiple_openings_deg':holes,'radius_mm':[round(min(arcs),3),round(max(arcs),3)]}
        print(side,key,stat[key])
        assert not holes
    report[side]=stat
(D/'apertures.json').write_text(json.dumps(report,indent=2)+'\n')
