"""Blender 5.3: blender -b --factory-startup --python-exit-code 1 -P office/build-hands.py
Pass -- --blend /path/to/hands.blend for an editable library of the neutral sculpts.
"""
import argparse
from base64 import b64encode
import json
from pathlib import Path
import struct
import sys

import bmesh
import bpy
import numpy as np
import openvdb


# Longitudinal coordinate s starts just inside the cheek, wrist crease at .54.
# x runs outwards, h up. Sculpt the right side and mirror at runtime.
STEP = .0075
LOW = np.array([-.24, -.18, -.18])
x, s, h = [a.astype('f') for a in np.ogrid[-.24:.24:STEP, -.18:1:STEP, -.18:.18:STEP]]
STYLES = ('paw', 'mitt', 'sprout', 'fin', 'web', 'claw', 'curl')
BUDGET = (650, 492, 590, 472, 620, 610, 580)


def sculpt(style):
    # Taper from a rounded shoulder through a softly flared elbow and narrow wrist.
    along = np.clip(s, 0, .54)
    radius = .119 - along * .09 + .008 * np.exp(-((along - .31) / .09)**2)
    field = np.sqrt((x * .97)**2 + (s - along)**2 + (h * 1.07)**2) - radius

    def pad(cx, cs, ch, rx, rs, rh, tilt=0, bend=0, blend=.034):
        nonlocal field
        w, u, v = x - cx, s - cs, h - ch
        # Sheared ellipsoid. A soft minimum binds all lobes into one surface.
        other = (np.sqrt(((w - tilt * u) / rx)**2 + (u / rs)**2 +
                         ((v - bend * u) / rh)**2) - 1) * min(rx, rs, rh)
        f = np.maximum(0, blend - np.abs(field - other))
        field = np.minimum(field, other) - f * f / (4 * blend)

    if style == 'paw':
        pad(0, .638, .002, .123, .119, .084)
        pad(-.107, .672, -.018, .054, .081, .052, -.39)
        for i in (-1, 0, 1):
            pad(.011 + .084*i, .747 - .019*i*i, -.016, .049, .082, .055, .17*i, -.16, .019)
    elif style == 'mitt':
        pad(.014, .675, .002, .119, .156, .086, .075, -.05)
        pad(-.092, .687, -.008, .064, .091, .061, -.37, -.08)
    elif style == 'sprout':
        pad(0, .623, .003, .108, .105, .071)
        pad(.002, .719, .003, .061, .142, .06, -.07, -.12)
        for i in (-1, 1):
            pad(.081*i, .686, -.016, .061, .112, .05, .54*i, -.12)
    elif style == 'fin':
        pad(.038, .675, .001, .138, .178, .065, .274, -.085)
        pad(-.05, .698, -.014, .062, .101, .046, -.4, -.08)
    elif style == 'web':
        pad(0, .648, 0, .104, .119, .073)
        pad(.002, .703, -.014, .144, .083, .032)
        for i in (-1, 0, 1):
            pad(.095*i, .736 - i*i*.021, -.013, .041, .114, .043, .35*i, -.16, .02)
            pad(.125*i, .822 - i*i*.03, -.038, .045, .043, .034)
    elif style == 'claw':
        pad(.01, .628, .005, .138, .106, .084)
        pad(.084, .716, -.005, .079, .126, .07, .052, -.082)
        pad(.079, .801, -.014, .05, .057, .047, -.76)
        pad(-.104, .709, -.017, .055, .107, .048, -.086, -.116)
        pad(-.083, .784, -.021, .035, .044, .041, .72)
    elif style == 'curl':
        pad(.018, .619, -.002, .086, .129, .07, .35)
        pad(.057, .723, -.021, .061, .092, .054, .055)
        pad(.02, .793, -.029, .08, .045, .043, -.27)
        pad(-.067, .777, -.014, .035, .059, .031, .39, -.38, .018)

    # Convert a dense implicit sculpt to a manifold, budgeted mesh in Blender.
    grid = openvdb.FloatGrid(1.)
    grid.copyFromArray(field.astype('f'))
    pts, quads = grid.convertToQuads()
    coords = (pts * STEP + LOW) * [1, -1, 1]
    # Temporarily flex the elbow to keep enough loops where it will bend.
    # A straight tube reduces to long triangles spanning the entire forearm.
    def flex(length):
        u = np.clip(length / .54, 0, 1)
        return .062 * np.sin(np.pi * u)**2
    coords[:, 0] += flex(-coords[:, 1])
    mesh = bpy.data.meshes.new(style)
    mesh.from_pydata(coords.tolist(), [], quads.tolist())
    mesh.update()
    obj = bpy.data.objects.new(style.title(), mesh)
    bpy.context.scene.collection.objects.link(obj)
    polish = obj.modifiers.new('Soft clay', 'SMOOTH')
    polish.iterations = 5
    polish.factor = .66
    mesh.calc_loop_triangles()
    reduction = obj.modifiers.new('Keyboard scale', 'DECIMATE')
    reduction.ratio = BUDGET[STYLES.index(style)] / len(mesh.loop_triangles)
    reduction.use_collapse_triangulate = True
    depsgraph = bpy.context.evaluated_depsgraph_get()
    reduced = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph))
    obj.modifiers.clear()
    obj.data = reduced
    bpy.data.meshes.remove(mesh)
    bm = bmesh.new()
    bm.from_mesh(reduced)
    for vert in bm.verts:
        vert.co.x -= flex(-vert.co.y)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) > 0
    bm.to_mesh(reduced)
    bm.free()
    for p in reduced.polygons:
        p.use_smooth = True
    reduced.update()
    return obj


def encode(mesh):
    # Little endian, Y-up, 0.1 mm positions, signed normalized byte normals.
    out = bytearray()
    for vert in mesh.vertices:
        x, y, z = vert.co
        a, b, c = vert.normal
        out.extend(struct.pack('<hhhbbb', round(x*10000), round(z*10000), round(-y*10000),
                               round(a*127), round(c*127), round(-b*127)))
    mesh.calc_loop_triangles()
    for tri in mesh.loop_triangles:
        out.extend(struct.pack('<HHH', *tri.vertices))
    return [len(mesh.vertices), b64encode(out).decode('ascii')]


def main():
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Use a fresh background Blender process')
    parser = argparse.ArgumentParser()
    parser.add_argument('--blend')
    options = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    clay = bpy.data.materials.new('Clay')
    clay.diffuse_color = (.30, .56, .44, 1)
    library = {}
    for i, name in enumerate(STYLES):
        obj = sculpt(name)
        obj.data.materials.append(clay)
        obj.location = ((i-3)*.46, 0, -min(v.co.z for v in obj.data.vertices))
        library[name] = encode(obj.data)
        print(name, 'tris', len(obj.data.loop_triangles),
              'dimensions', tuple(round(v, 3) for v in obj.dimensions))
    path = Path(__file__).with_name('hands-data.js')
    path.write_text('// Generated by office/build-hands.py\nexport const sculpts = ' +
                    json.dumps(library, indent=2) + ';\n', encoding='utf8')
    print(path, path.stat().st_size, 'bytes')
    if options.blend:
        bpy.ops.wm.save_as_mainfile(filepath=options.blend)


if __name__ == '__main__':
    main()
