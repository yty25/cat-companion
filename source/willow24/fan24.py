"""Recomb the existing muzzle and brow mesh once on the neutral Veil 23 master."""
import bpy
import numpy as np
from mathutils import Vector


def _fan24():
    obj = bpy.data.objects["Mystacial and brow whiskers"]
    mesh = obj.data
    assert len(mesh.vertices) == 52*22*5 and mesh.users == 1

    def read():
        a = np.empty((52,22,5,3),np.float32)
        mesh.vertices.foreach_get('co', a.ravel())
        return a

    def signature():
        return (tuple(tuple(f.vertices) for f in mesh.polygons),
                tuple(tuple(e.vertices) for e in mesh.edges),
                tuple(g.name for g in obj.vertex_groups),
                tuple(tuple((g.group,g.weight) for g in v.groups) for v in mesh.vertices))

    keys = mesh.shape_keys.key_blocks
    assert list(keys.keys()) == ['Basis','Brow.L','Brow.R']

    def key_state(block):
        a = np.empty((52,22,5,3),np.float32)
        block.data.foreach_get('co',a.ravel())
        return a

    key_data = [key_state(b) for b in keys]
    previous = signature()
    src = read()
    points = src.copy()
    center = src.astype(np.float64).mean(axis=2)
    path = center.copy()
    t = np.linspace(0.,1.,22)
    for j in range(52):
        idx = j%26
        brow = idx>=19
        sign = -1 if j<26 else 1
        old = center[j]
        assert old[0,0]*sign>0. and (old[0,2]>.27)==brow
        # Rotate tangents rather than displacing control points. Preserve each
        # segment length. Long guards bend gradually in the outer third.
        weight=float(__import__('os').getenv('BOW','1.0'))
        if idx in (5,8,16):weight*=.35
        rng=np.random.default_rng(41260+j*101)
        du=np.diff(old,axis=0)
        radii=np.linalg.norm(du,axis=1)
        u=(t[:-1]+t[1:])*.5
        pitch=np.arcsin(du[:,2]/radii)
        yaw=np.arctan2(du[:,1],sign*du[:,0])
        if brow:
            tilt=(.21,.19,.08,.15,.07,.31,.09)[idx-19]
            sweep=(.05,-.05,.075,-.08,-.01,.03,.07)[idx-19]
            tilt+=rng.uniform(-.057,.058)
            fall=rng.uniform(-.22,.07)
            fullness=rng.uniform(1.25,1.69)
        else:
            tilt=[.10,.08,-.095,.048,.19,-.07,-.145,.145,.12,.08,-.07,.12,.245,-.055,.047,-.12,.137,.18,.026][idx]
            tilt+=rng.uniform(-.036,.047)
            sweep=rng.uniform(-.122,.052)
            fall=-(.34 if idx in [0,1,4,5,8,9,12,16,17] else .119)+rng.uniform(-.10,.077)
            fullness=rng.uniform(.97,1.22)
        ease=(1.-np.exp(-u*10))
        pitch+=weight*ease*(tilt+fall*u**2)
        yaw+=weight*ease*(sweep + rng.uniform(-.166,.021)*u**2)
        delta=radii[:,None]*np.stack((sign*np.cos(yaw)*np.cos(pitch),np.sin(yaw)*np.cos(pitch),np.sin(pitch)),1)
        path[j,1:]=old[0]+np.cumsum(delta,axis=0)
        taper=1.+weight*(fullness-1.)*(1.-(1.-t)**4)
        for k in range(1,22):
            n = min(21,k+1)
            rotate = Vector(old[n]-old[k-1]).rotation_difference(Vector(path[j,n]-path[j,k-1]))
            local = src[j,k]-old[k]
            points[j,k] = path[j,k]+(local@np.asarray(rotate.to_matrix()).T)*taper[k]

    assert np.isfinite(points).all()
    assert np.max(np.abs(np.linalg.norm(np.diff(center,axis=1),axis=-1)-np.linalg.norm(np.diff(path,axis=1),axis=-1)))<1.e-7
    assert np.array_equal(key_data[0],src)
    # Preserve both expression deltas, including all animated follicle locations.
    for key,data in zip(keys,key_data):
        updated = points+(data-src)
        updated[:,0] = data[:,0]
        key.data.foreach_set('co',updated.ravel())
    mesh.vertices.foreach_set('co',points.ravel())
    mesh.update()
    bpy.context.view_layer.update()
    assert np.array_equal(read()[:,0],src[:,0])
    for key,data in zip(keys,key_data):
        actual = key_state(key)
        assert np.array_equal(actual[:,0],data[:,0])
        assert np.max(abs((actual-points)-(data-src))) < 6.e-8
    assert previous==signature() and all(poly.area>0. for poly in mesh.polygons)
    print("FAN24: 52 shafts, 260 fixed root vertices, topology and weights unchanged",flush=True)


_fan24()
