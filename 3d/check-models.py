"""Round-trip the web exports in a fresh Blender process and report mesh costs."""

import csv
import math
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parent


def check(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 60
    result = bpy.ops.import_scene.gltf(filepath=str(path))
    if result != {"FINISHED"}:
        raise RuntimeError(f"Could not import {path.name}")
    scene.frame_set(0)
    meshes = [obj for obj in scene.objects if obj.type == "MESH"]
    assert len(meshes) == 3 and len({obj.active_material for obj in meshes}) == 2, path
    rows = []
    for obj in sorted(meshes, key=lambda item: item.name):
        assert obj.data.color_attributes, obj.name
        assert all(0 < axis < 2.05 for axis in obj.dimensions), obj.name
        rows.append([path.stem, "chat" if path.parent.name == "small" else "studio",
                     obj.name, len(obj.data.loop_triangles),
                     *(round(value, 4) for value in obj.dimensions),
                     obj.active_material.name, path.stat().st_size])

    hop = next(obj for obj in scene.objects if obj.get("motion") == "bounce")
    spin = next(obj for obj in scene.objects if obj.get("motion") == "spin")
    eyes = [obj for obj in meshes if obj.get("motion") == "blink"]
    assert len(eyes) == 2, path
    initial = {obj: obj.matrix_local.copy() for obj in [hop, spin, *eyes]}
    turns, lifts, eyelids = [], [], []
    for frame in range(241):
        scene.frame_set(frame)
        turns.append(spin.matrix_local.to_quaternion())
        lifts.append(hop.location.z)
        eyelids.append(max(eye.scale.z for eye in eyes))
    angles = (a.rotation_difference(b).angle for a, b in zip(turns, turns[1:]))
    total = sum(min(angle, math.tau - angle) for angle in angles)
    assert abs(total - math.tau) < 0.06, f"{path.name} did not turn 360 degrees"
    assert max(lifts) > 0.4 and min(eyelids) < 0.2, f"{path.name} lost its hop or blink"
    for obj, start in initial.items():
        assert all((a - b).length < 0.001 for a, b in zip(obj.matrix_local, start)), obj.name
    return rows


if __name__ == "__main__":
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError("Use a fresh background Blender process.")
    paths = sorted((ROOT / "models").glob("*.glb"))
    if not paths:
        raise FileNotFoundError("Run node 3d/build.mjs to generate the models first.")
    rows = []
    for path in paths:
        small = path.parent / "small" / path.name
        full_rows, small_rows = check(path), check(small)
        assert small.stat().st_size < path.stat().st_size
        assert sum(r[3] for r in small_rows) < sum(r[3] for r in full_rows)
        for a, b in zip(full_rows, small_rows):
            assert all(abs(x-y) < .04 for x, y in zip(a[4:7], b[4:7])), (a, b)
        rows.extend(full_rows + small_rows)
    report = ROOT.parent / "preview" / "model-stats.csv"
    report.parent.mkdir(exist_ok=True)
    with report.open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["Avatar", "Size", "Mesh", "Triangles", "Width (m)", "Depth (m)", "Height (m)",
                         "Material", "GLB bytes"])
        writer.writerows(rows)
    print(f"Verified {len(paths)} pairs of models. Wrote {report}")
