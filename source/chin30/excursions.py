"""Apply the six-pose clearance fit once, before attaching any armature.
Load the unposed model and run this file with excursions.npz beside it.
The script changes only the four free controls of the selected neck hairs.
No save, pose, render, dependency outside Blender, or machine-specific paths.
"""
from pathlib import Path
import bpy
import numpy as np


def apply_excursions():
    skin = bpy.data.objects['Feline skin']
    hair = bpy.data.objects['Combed undercoat and guard hairs']
    data = hair.data
    assert not any(m.type == 'ARMATURE' for m in skin.modifiers)
    assert skin.modifiers['Subdivision | editable cage'].show_viewport

    def read(d, key='position', count=3, prop='vector'):
        a = d.attributes[key].data
        x = np.empty((len(a), count), np.float32)
        a.foreach_get(prop, x.ravel())
        return x

    def evaluated():
        bpy.context.view_layer.update()
        d = hair.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        return read(d).reshape(-1, 5, 3)

    def write(points):
        data.attributes['position'].data.foreach_set('vector', points.ravel())
        data.update_tag()
        hair.update_tag()
        bpy.context.view_layer.update()

    def shape(points):
        v = np.diff(points, axis=1)
        lengths = np.linalg.norm(v, axis=2)
        cos = (v[:, 1:] * v[:, :-1]).sum(2) / (lengths[:, 1:] * lengths[:, :-1])
        return lengths.sum(1), cos.min(1)

    with np.load(Path(__file__).with_name('excursions.npz'), allow_pickle=False) as packet:
        ids, old, new = (packet[k] for k in ('ids', 'orig', 'new'))

    original = read(data).reshape(-1, 5, 3)
    before = evaluated()
    x, y, z = before[:, 0].T * 1000.
    neck = (np.abs(x) > 10) & (y < -70) & (y > -206) & (z > 154)
    assert neck.sum() == 87035
    assert ids.ndim == 1 and len(ids) == 2384 and np.all(np.diff(ids) > 0)
    assert ids[0] >= 0 and ids[-1] < len(original) and np.all(neck[ids])
    assert old.shape == new.shape == (len(ids), 5, 3)
    assert np.array_equal(new[:, 0], old[:, 0])
    assert np.allclose(original[ids], old, rtol=0., atol=2.e-7), 'Wrong neutral source, or correction already applied.'
    colour = read(data, 'root_tint', 4, 'color')
    uv = read(data, 'surface_uv_coordinate', 2)
    updated = original.copy()
    updated[ids, 1:] += new[:, 1:] - old[:, 1:]
    assert np.array_equal(np.flatnonzero(np.any(original != updated, axis=(1,2))), ids)
    assert np.array_equal(updated[:, 0], original[:, 0])
    try:
        write(updated)
        after = evaluated()
        assert np.array_equal(read(data).reshape(updated.shape), updated)
        assert np.array_equal(after[:, 0], before[:, 0])
        assert np.array_equal(read(data, 'root_tint', 4, 'color'), colour)
        assert np.array_equal(read(data, 'surface_uv_coordinate', 2), uv)
        assert np.isfinite(after).all()
        lengths, tangent = shape(after[ids])
        ratio = lengths / shape(before[ids])[0]
        peak = np.linalg.norm(after[ids]-before[ids], axis=2).max(1) * 1000.
        assert tangent.min() > .50 and ratio.min() > .94 and ratio.max() < 1.06
        assert peak.max() < 11.
        print('EXCURSIONS', len(ids), 'curves, length ratio', float(ratio.min()),
              float(ratio.max()), 'minimum cosine', float(tangent.min()),
              'peak displacement p50/p95/max mm', np.percentile(peak,[50,95,100]), flush=True)
    except Exception:
        write(original)
        raise
    return ids


excursion_ids = apply_excursions()
