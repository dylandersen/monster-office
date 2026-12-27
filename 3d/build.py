"""Build Monster Office's Blender library and animated glTF models."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import struct
import sys

import bmesh
import bpy
import numpy as np
import openvdb
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from contours import rings

UNIT = 0.02
BASE = 92
FPS = 60
LOOP_SECONDS = 4
LOOP_END = FPS * LOOP_SECONDS + 1
INK = "#2a243b"
CREAM = "#fff8e8"
materials = {}
SMALL = False


def color_channels(hex_color):
    return [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def linear_color(hex_color):
    return [value / 12.92 if value < 0.04045 else ((value + 0.055) / 1.055) ** 2.4
            for value in color_channels(hex_color)]


def blend_color(base, tint, opacity):
    values = [round(255 * (a * (1 - opacity) + b * opacity))
              for a, b in zip(color_channels(base), color_channels(tint))]
    return "#" + "".join(f"{value:02x}" for value in values)


def material(name, hex_color, roughness=0.64):
    key = (name, hex_color, roughness)
    if key not in materials:
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*linear_color(hex_color), 1)
        shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        shader.inputs["Base Color"].default_value = mat.diffuse_color
        shader.inputs["Roughness"].default_value = roughness
        mat.use_backface_culling = True
        materials[key] = mat
    return materials[key]


def world_point(point, depth=0):
    x, y = point
    return ((x - 50) * UNIT, depth, (BASE - y) * UNIT)


def pairs(ring):
    return zip(ring, ring[1:] + ring[:1])


def inside(point, ring):
    x, y = point
    crossings = 0
    for (ax, ay), (bx, by) in pairs(ring):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            crossings += 1
    return crossings % 2 == 1


def distance(point, ring):
    x, y = point
    nearest = float("inf")
    for (ax, ay), (bx, by) in pairs(ring):
        dx, dy = bx - ax, by - ay
        weight = min(1, max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        nearest = min(nearest, (x - ax - dx * weight) ** 2 + (y - ay - dy * weight) ** 2)
    return math.sqrt(nearest)


def triangulate(ring, spacing):
    points = list(ring)
    left, top = map(min, zip(*ring))
    right, bottom = map(max, zip(*ring))
    for ix in range(math.floor(left / spacing) + 1, math.ceil(right / spacing)):
        for iy in range(math.floor(top / spacing) + 1, math.ceil(bottom / spacing)):
            point = (ix * spacing, iy * spacing)
            if inside(point, ring) and distance(point, ring) > spacing * 0.19:
                points.append(point)

    vertices, _, triangles, _, _, _ = delaunay_2d_cdt(
        [Vector(point) for point in points], [], [list(range(len(ring)))], 1, 0.0001, False,
    )
    return [tuple(point) for point in vertices], triangles


def outline_field(ring, step):
    """Sample signed distance to the silhouette in its original design coordinates."""
    # Sample the curved outline between grid points, including narrow antennae.
    lower = np.floor(np.min(ring, axis=0) / step) * step - 4 * step
    upper = np.max(ring, axis=0) + 4 * step
    x, y = np.ogrid[lower[0]:upper[0]:step, lower[1]:upper[1]:step]
    shape = (len(x), y.size)
    signed = np.full(shape, np.inf)
    interior = np.zeros(shape, dtype=bool)
    for (ax, ay), (bx, by) in pairs(ring):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        signed = np.minimum(signed, (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2)
        if dy:
            interior ^= ((ay > y) != (by > y)) & (x < ax + dx * (y - ay) / dy)
    signed = np.where(interior, np.sqrt(signed), -np.sqrt(signed))
    # Round abrupt joins between authored Béziers over about one design pixel.
    for axis in (0, 1):
        signed = sum(w * np.roll(signed, i, axis) for i, w in
                     zip(range(-2, 3), (1, 4, 6, 4, 1))) / 16
    return signed, lower


def inflation_field(signed, step):
    """Solve for squared depth inside the silhouette and extend it across the rim."""
    interior = signed > 0
    if not np.any(interior):
        raise ValueError("Outline is too narrow for the shell sampling resolution")

    def neighbors(values):
        for axis in (0, 1):
            for shift in (-1, 1):
                yield np.roll(values, shift, axis)

    # Solve -Laplacian(u) = 1 with zero thickness at the outline. On an
    # ellipse u is a paraboloid, so depth = sqrt(u) produces an ellipsoid.
    # Shorten grid edges crossing the outline to hit the actual subpixel rim.
    diagonal = np.full(signed.shape, 4.0)
    for adjacent in neighbors(signed):
        diagonal += np.where(interior & (adjacent < 0), -adjacent / np.maximum(signed, 1e-6), 0)
    field = np.zeros(signed.shape)
    residual = interior.astype(float) * step ** 2
    direction = residual / diagonal
    energy = np.sum(residual * direction)
    for _ in range(2 * sum(signed.shape)):
        product = np.where(interior, diagonal * direction - sum(neighbors(direction)), 0)
        stride = energy / np.sum(direction * product)
        field += stride * direction
        residual -= stride * product
        if np.max(np.abs(residual)) < 1e-5:
            break
        correction = residual / diagonal
        next_energy = np.sum(residual * correction)
        direction = correction + (next_energy / energy) * direction
        energy = next_energy

    # Extend the slope through the rim so the mesher interpolates the actual
    # outline between samples. Both halves meet at a single smooth equator.
    gradient = np.divide(field, signed, out=np.zeros(signed.shape), where=interior)
    count = sum(neighbors(interior.astype(float)))
    exterior_slope = sum(neighbors(gradient)) / np.maximum(count, 1)
    field = np.where(interior, field, signed * np.maximum(exterior_slope, 1))
    return field / field.max()


def pillow_mesh(ring, half_depth, center):
    """Mesh both sides of the inflated outline as one continuous isosurface."""
    step = 0.70
    signed, lower = outline_field(ring, step)
    field = inflation_field(signed, step)
    depth_step = step * UNIT
    layers = math.ceil(half_depth / depth_step) + 2
    depths = np.arange(-layers, layers + 1) * depth_step
    volume = (depths / half_depth) ** 2 - field[:, :, None]
    grid = openvdb.FloatGrid(1.0)
    grid.copyFromArray(np.minimum(volume, 1).astype(np.float32))
    points, quads = grid.convertToQuads()
    vertices = np.column_stack(((lower[0] + points[:, 0] * step - 50) * UNIT,
                                center + (points[:, 2] - layers) * depth_step,
                                (BASE - lower[1] - points[:, 1] * step) * UNIT))
    return vertices.tolist(), quads.tolist()


def new_mesh(name, vertices, faces, mat, collection, parent, origin=None):
    data = bpy.data.meshes.new(name)
    if origin is not None:
        vertices = [tuple(Vector(point) - origin) for point in vertices]
    data.from_pydata(vertices, [], faces)
    data.update()
    for polygon in data.polygons:
        polygon.use_smooth = True
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.parent = parent
    if origin is not None:
        obj.location = origin
    data.materials.append(mat)
    return obj


def empty(name, collection, parent=None):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj.empty_display_size = 0.12
    obj.parent = parent
    return obj


def smooth_clay(obj, weld=False):
    """Polish the shell, then retain extra triangles along high-curvature bends."""
    slots = tuple(obj.data.materials)
    bpy.context.view_layer.objects.active = obj
    bpy.context.view_layer.update()
    if weld:
        obj.data.remesh_voxel_size = 0.014
        bpy.ops.object.voxel_remesh()

    polish = obj.modifiers.new("Polish clay", "SMOOTH")
    polish.factor = 0.72
    polish.iterations = 14
    bpy.ops.object.modifier_apply(modifier=polish.name)

    # Keep the volume polish without shipping the full voxel grid to WebGL.
    # Collapse coplanar and low-curvature faces first, leaving more of the
    # geometry on the bends and at the silhouette.
    obj.data.calc_loop_triangles()
    triangles = len(obj.data.loop_triangles)
    extent = max(obj.dimensions)
    target = max(620, min(5400, round(extent * 2860)))
    if SMALL:
        target = max(160, min(1450, round(extent * 720)))
    if triangles > target:
        reduction = obj.modifiers.new("Lightweight clay shell", "DECIMATE")
        reduction.ratio = target / triangles
        reduction.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=reduction.name)

    if not obj.data.materials:
        for slot in slots:
            obj.data.materials.append(slot)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True


def clay_surface(obj):
    return BVHTree.FromPolygons(
        [vertex.co for vertex in obj.data.vertices],
        [polygon.vertices[:] for polygon in obj.data.polygons],
    )


def clay_part(name, outline, color, thickness, center, collection, parent, surfaces):
    mat = material(name, color)
    for index, ring in enumerate(rings(outline)):
        vertices, faces = pillow_mesh(ring, thickness, center)
        obj = new_mesh(f"{name} {index + 1}" if index else name,
                       vertices, faces, mat, collection, parent)
        smooth_clay(obj)
        surfaces.append((clay_surface(obj), color))


def ripple_body(design, collection, parent, surfaces):
    """Weld Ripple's deeper tail root into the body and paint the color joint."""
    body_color, tail_color = design["colors"][1], design["accent"]
    body_mat = material("Ripple | Clay", body_color)
    body = new_mesh("Ripple | Body and tail",
                    *pillow_mesh(rings(design["body"])[0], 0.24, 0), body_mat, collection, parent)
    tail_outline = design["back"][0][0]
    tail = new_mesh("Ripple | Tail source", *pillow_mesh(rings(tail_outline)[0], 0.125, 0.065),
                    body_mat, collection, parent)
    body_ref, tail_ref = clay_surface(body), clay_surface(tail)
    bpy.context.view_layer.objects.active = body
    weld = body.modifiers.new("Weld the tail root", "BOOLEAN")
    weld.operation = "UNION"
    weld.solver = "EXACT"
    weld.object = tail
    bpy.ops.object.modifier_apply(modifier=weld.name)
    bpy.data.objects.remove(tail, do_unlink=True)
    smooth_clay(body, weld=True)

    paint = body.data.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
    blue, violet = linear_color(body_color), linear_color(tail_color)
    for vertex, color in zip(body.data.vertices, paint.data):
        body_distance = body_ref.find_nearest(vertex.co)[3]
        tail_distance = tail_ref.find_nearest(vertex.co)[3]
        blend = max(0, min(1, (body_distance - tail_distance + 0.024) / 0.048))
        blend = blend * blend * (3 - 2 * blend)
        color.color = (*(blue[i] + (violet[i] - blue[i]) * blend for i in range(3)), 1)
    surfaces.append((clay_surface(body), body_color))


def planet_body(name, color, collection, parent, surfaces):
    sphere = bmesh.new()
    segments = 34 if SMALL else 68
    bmesh.ops.create_uvsphere(sphere, u_segments=segments, v_segments=segments // 2, radius=1)
    sphere.verts.index_update()
    vertices = [(0.02 + 0.71 * v.co.x, 0.65 * v.co.y, 0.75 + 0.73 * v.co.z) for v in sphere.verts]
    faces = [tuple(vertex.index for vertex in face.verts) for face in sphere.faces]
    sphere.free()
    new_mesh(name, vertices, faces, material(name, color), collection, parent)
    surfaces.append((BVHTree.FromPolygons(vertices, faces), color))


def saturn_ring(name, collection, parent, color):
    major = Vector((1, 0, 0.42)).normalized()
    minor = Vector((0, 1, 0.37))
    minor = (minor - major * minor.dot(major)).normalized()
    normal = major.cross(minor)
    vertices, faces = [], []
    count, sides = (48, 8) if SMALL else (98, 16)
    for i in range(count):
        angle = math.tau * i / count
        vector = major * math.cos(angle) + minor * math.sin(angle)
        for j in range(sides):
            section = math.tau * j / sides
            point = vector * (0.84 + 0.102 * math.cos(section))
            point += normal * (0.034 * math.sin(section)) + Vector((0, 0, 0.71))
            vertices.append(tuple(point))
            faces.append((i * sides + j, ((i + 1) % count) * sides + j,
                          ((i + 1) % count) * sides + (j + 1) % sides, i * sides + (j + 1) % sides))
    ring = new_mesh(name, vertices, faces, material(name, color, 0.42), collection, parent)
    pigment = np.tile(linear_color(color), (len(vertices), 1))
    # Concentric pinstripes along the outside of the gold band.
    pigment[::sides] *= [0.94, 0.60, 0.52]
    pigment[2::sides] = linear_color(CREAM)
    paint_vertices(ring, pigment)


def surface_at(point, surfaces, rear=False):
    direction = Vector((0, -1 if rear else 1, 0))
    origin = Vector(world_point(point, 2 if rear else -2))
    nearest = None

    for bvh, color in surfaces:
        hit, normal, _, distance_to_hit = bvh.ray_cast(origin, direction, 4)
        if hit is not None and (nearest is None or distance_to_hit < nearest[0]):
            nearest = (distance_to_hit, hit, color)
    return nearest


def decal(name, outlines, surfaces, collection, parent, color, opacity=1, offset=0.0025,
          rear=False, relief=0):
    vertices, faces, carrier_colors, washes = [], [], [], []
    for ring in outlines:
        if SMALL and len(ring) > 16:
            ring = ring[::2]
        points, triangles = triangulate(ring, 2.35 if SMALL else 1.27)
        indices = {}
        for i, point in enumerate(points):
            sample = surface_at(point, surfaces, rear)
            if sample is None:
                continue
            _, hit, carrier_color = sample
            # Roll the edge of each inlay into a shallow dome on the carrier.
            weight = math.tanh(distance(point, ring) * 0.65) if relief else 0
            height = offset + relief * weight + (0.003 if SMALL else 0)
            hit.y += height if rear else -height
            indices[i] = len(vertices)
            vertices.append(tuple(hit))
            carrier_colors.append(carrier_color)
            washes.append(0.86 + weight * 0.22)
        for triangle in triangles:
            if all(i in indices for i in triangle):
                winding = triangle if rear else reversed(triangle)
                faces.append(tuple(indices[i] for i in winding))

    if not faces:
        return None
    carrier = Counter(carrier_colors).most_common(1)[0][0]
    mat = material(name, blend_color(carrier, color, opacity), 0.59)
    obj = new_mesh(name, vertices, faces, mat, collection, parent)
    if relief and not SMALL:
        paint_vertices(obj, np.clip(np.array(washes)[:, None] * mat.diffuse_color[:3], 0, 1))
    return obj


def ellipse(cx, cy, x_radius, y_radius, exponent=1.0):
    points = []
    for segment in range(48):
        angle = math.tau * segment / 48
        x, y = math.cos(angle), math.sin(angle)
        points.append((cx + x_radius * math.copysign(abs(x) ** exponent, x),
                       cy + y_radius * math.copysign(abs(y) ** exponent, y)))
    return points


def paint_vertices(obj, rgb):
    """Store linear colors on the points. No texture files or UVs are needed."""
    mesh = obj.data
    attr = mesh.color_attributes.get("Pigment")
    if attr is None:
        attr = mesh.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
    rgba = np.ones((len(mesh.vertices), 4), dtype=np.float32)
    rgba[:, :3] = rgb
    attr.data.foreach_set("color", rgba.ravel())
    tree = mesh.materials[0].node_tree
    if not any(node.type == "VERTEX_COLOR" for node in tree.nodes):
        pigment = tree.nodes.new("ShaderNodeVertexColor")
        pigment.layer_name = attr.name
        shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
        pigment.location = (shader.location.x - 260, shader.location.y)
        tree.links.new(pigment.outputs["Color"], shader.inputs["Base Color"])


def coordinates(mesh):
    xyz = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get("co", xyz.ravel())
    return xyz


def polish_palette(form, design):
    """Tint the crowns and undersides, and soften the joints between clay pieces."""
    solids = list(form.children)
    shells = {obj: clay_surface(obj) for obj in solids}
    light, body, dark = map(linear_color, design["colors"])
    for obj in solids:
        mesh = obj.data
        xyz = coordinates(mesh)
        z = xyz[:, 2:3]
        height = (z - z.min()) / max(np.ptp(z), 0.01)
        base = np.array(mesh.materials[0].diffuse_color[:3])
        main = " | Body" in obj.name
        top = light if main else base * 0.72 + np.array([1, 0.87, 0.77]) * 0.28
        shade = dark if main else base * [0.48, 0.38, 0.65]
        if mesh.color_attributes.get("Pigment"):
            # Keep the tail gradient and Orbit's band through the wash.
            rgba = np.empty((len(xyz), 4), dtype=np.float32)
            mesh.color_attributes["Pigment"].data.foreach_get("color", rgba.ravel())
            base = rgba[:, :3]
        rgb = base + (top - base) * (0.44 * height ** 2)
        rgb += (shade - base) * (0.54 * (1 - height) ** 1.65)
        if main:
            fx, fy, gap = design["face"]
            dx = abs(xyz[:, 0:1] / UNIT + 50 - fx) - gap
            dy = BASE - xyz[:, 2:3] / UNIT - fy
            facing = np.clip(-xyz[:, 1:2] * 10, 0, 1)
            cheeks = facing * np.exp(-((dx - 6) / 5.7)**2 - ((dy - 5) / 3.8)**2)
            rgb += (np.array([1, .21, .16]) - rgb) * cheeks * .32
            sockets = facing * np.exp(-(dx / 4.3)**2 - ((dy + 3) / 6.3)**2)
            rgb *= 1 - sockets * [.39, .45, .36]
        if not SMALL:
            # Pigment variation stays anchored to the clay through the turn.
            x, y = xyz[:, :1], xyz[:, 1:2]
            rgb *= 1 + .024 * np.sin(23*x + 11*y) * np.sin(18*z - 8*x) + .012 * np.sin(61*y + 44*z)
        if len(solids) > 1:
            # A short-range contact shadow baked once, including the rear view.
            for other, surface in shells.items():
                if other == obj:
                    continue
                distances = np.array([surface.find_nearest(v.co, 0.14)[3] for v in mesh.vertices],
                                     dtype=float)
                weight = (1 - np.nan_to_num(distances, nan=0.14) / 0.14) ** 2
                rgb *= 1 - weight[:, None] * [0.37, 0.41, 0.27]
        paint_vertices(obj, np.clip(rgb, 0, 1))


def enamel_eye(name, cx, cy, surfaces, collection, parent, profile, side):
    """Round the ink over the actual cheek. The glint blinks with the eye."""
    sample = surface_at((cx, cy), surfaces)
    if sample is None:
        raise ValueError(f"{name} left the body")
    pivot = sample[1].copy()
    pivot.y -= 0.011
    vertices, faces, colors = [], [], []
    rx, ry = profile.get("rx", 3.5), profile.get("ry", 5.4)
    power = profile.get("power", .79)
    tilt = side * profile.get("tilt", 0)
    bow = profile.get("bow", 0)
    tint = linear_color(profile["iris"]) if profile else (.10, .077, .20)

    def lid(u):
        return tilt * u + bow * u * u

    def point(dx, dy, color, extra=0):
        if profile:
            # Undo the eyelid curvature to keep the enamel dome and pin lights
            # on the same surface even when the corners sweep upward.
            u, v = dx / rx, (dy - lid(dx / rx)) / ry
            radius = (abs(u) ** (2 / power) + abs(v) ** (2 / power)) ** power
        else:
            radius = (abs(dx / 3.5) ** 2.53 + abs(dy / 5.4) ** 2.53) ** 0.79
        hit = surface_at((cx + dx, cy + dy), surfaces)[1]
        hit.y -= (0.012 if SMALL else 0.006) + 0.03 * max(0, 1 - radius) + extra
        vertices.append(tuple(hit))
        colors.append(color)

    # Concentric rings concentrate the contour samples on the rounded lip.
    segments = 16 if SMALL else 32
    point(0, 0, [.006, .004, .019])
    for layer, radius in enumerate((.52, .85, 1) if SMALL else (.37, .61, .78, .92, 1)):
        first = len(vertices)
        for j in range(segments):
            a = math.tau * j / segments
            dx, dy = (radius * math.copysign(abs(v) ** power, v) for v in (math.cos(a), math.sin(a)))
            iris = max(0, dy) ** 2 * math.exp(-((radius - .73) / .20)**2)
            point(dx * rx, dy * ry + lid(dx),
                  [0.009 + tint[0] * iris, .006 + tint[1] * iris, .023 + tint[2] * iris])
            idx, nxt = first + j, first + (j + 1) % segments
            faces.append((0, nxt, idx) if not layer else (idx - segments, nxt - segments, nxt, idx))

    # Both pin lights live on the animated enamel, including in external viewers.
    lights = [(-1.15, -2.32, 1.04), (1.39, 1.76, .48)]
    if profile:
        size = min(rx, ry) * .26
        lights = [(-.30 * rx, -.38 * ry + lid(-.30), size), (.32 * rx, .35 * ry + lid(.32), size * .48)]
    for index, (x, y, r) in enumerate(lights):
        rgb = (1, .98, .91) if not index else (.72, .91, 1)
        first = len(vertices)
        count = 8 if SMALL else 16
        point(x, y, rgb, .003)
        for j in range(count):
            a = math.tau * j / count
            if index == 0 and profile.get("star"):
                scale = .37 + .63 * math.cos(2 * a)**4
                point(x + 1.9 * scale * math.cos(a), y + 2 * scale * math.sin(a), rgb, .002)
            else:
                point(x + r * math.cos(a), y + r * math.sin(a), rgb, .002)
            faces.append((first, first + 1 + (j + 1) % count, first + 1 + j))
    eye = new_mesh(name, vertices, faces, material("Enamel ink", INK, 0.31), collection, parent, pivot)
    paint_vertices(eye, colors)
    return eye


def add_face(design, surfaces, collection, parent):
    x, y, gap = design["face"]
    name = design["name"]
    features = design.get("features", {})
    eyes = []
    for side, center in (("L", x - gap), ("R", x + gap)):
        eye = enamel_eye(f"{name} | Eye {side}", center, y - 3.3, surfaces, collection, parent,
                         features.get("eye", {}), -1 if side == "L" else 1)
        eye["motion"] = "blink"
        eye["eyeSide"] = "left" if side == "L" else "right"
        eyes.append(eye)

    if features:
        for layer, color in (("smile", INK), ("tooth", CREAM), ("tongue", "#ff92a1")):
            if layer in features:
                paths = [[(x + u, y + v) for u, v in ring] for ring in rings(features[layer])]
                decal(f"{name} | {layer.title()}", paths, surfaces, collection, parent, color,
                      offset=.007 if layer == "smile" else .012)
        return eyes

    style = design["mouth"]
    if style == "surprise":
        mouth = [ellipse(x, y + 10.8, 1.9, 2.15)]
    elif style in {"tooth", "fang"}:
        mouth = rings(f"M{x - 4.6} {y + 9} Q{x} {y + 10.8} {x + 4.6} {y + 9} "
                      f"Q{x + 3} {y + 15} {x} {y + 14.9} Q{x - 3} {y + 15} {x - 4.6} {y + 9}Z")
    else:
        mouth = rings(f"M{x - 3.8} {y + 9.6} Q{x} {y + 13.5} {x + 3.8} {y + 9.6} "
                      f"Q{x + 5.2} {y + 10.5} {x + 3.8} {y + 11.5} "
                      f"Q{x} {y + 15} {x - 3.8} {y + 11.5} Q{x - 5.1} {y + 10.4} {x - 3.8} {y + 9.6}Z")
    decal(f"{name} | Smile", mouth, surfaces, collection, parent, INK, offset=0.007)
    if style in {"tooth", "fang"}:
        tooth_end = x - (2.4 if style == "fang" else 1.2)
        tooth = rings(f"M{x - 3.1} {y + 9.7} L{x - 0.65} {y + 10.0} "
                      f"L{tooth_end} {y + 12.65} L{x - 2.8} {y + 11.9}Z")
        decal(f"{name} | Tooth", tooth, surfaces, collection, parent, CREAM, offset=0.011)
        tongue = rings(f"M{x-1.9} {y+14} Q{x} {y+12.1} {x+2.1} {y+13.8} Q{x} {y+15.3} {x-1.9} {y+14}Z")
        decal(f"{name} | Tongue", tongue, surfaces, collection, parent, "#ff92a1", offset=0.011)
    return eyes


def key(obj, data_path, time, value, index=-1):
    if index < 0:
        setattr(obj, data_path, value)
    else:
        getattr(obj, data_path)[index] = value
    obj.keyframe_insert(data_path, index=index, frame=1 + time * FPS)


def curves_of(obj):
    action = obj.animation_data.action
    slot = obj.animation_data.action_slot
    for layer in action.layers:
        for strip in layer.strips:
            channelbag = strip.channelbag(slot)
            if channelbag:
                yield from channelbag.fcurves


def animate(name, hop, spin, eyes):
    turn_start, turn_end = 0.4, 3.4
    for time, angle in [(0, 0), (turn_start, 0), (turn_end, 360), (LOOP_SECONDS, 360)]:
        key(spin, "rotation_euler", time, math.radians(angle), 2)
    spin.animation_data.action.name = f"{name} | Full turn"
    for curve in curves_of(spin):
        # Ease into the turn and back to the front with a steady middle.
        first, start, end, last = curve.keyframe_points
        first.interpolation = last.interpolation = "CONSTANT"
        start.interpolation = "BEZIER"
        end.interpolation = "CONSTANT"
        start.handle_right_type = end.handle_left_type = "FREE"
        start.handle_right = (start.co.x + 0.43 * FPS, start.co.y)
        end.handle_left = (end.co.x - 0.43 * FPS, end.co.y)
        curve.update()

    beats = [
        (0, 0, 1, 1), (0.30, 0, 1.04, 0.94), (0.46, 0.04, 0.98, 1.04),
        (0.84, 0.43, 0.97, 1.035), (1.17, 0.19, 0.99, 1.01),
        (1.38, 0, 1.075, 0.90), (1.64, 0, 1, 1), (2, 0, 1, 1),
        (2.29, 0, 1.035, 0.95), (2.46, 0.04, 0.98, 1.03),
        (2.84, 0.37, 0.97, 1.035), (3.17, 0.12, 1, 1.01),
        (3.38, 0, 1.07, 0.91), (3.68, 0, 1, 1), (LOOP_SECONDS, 0, 1, 1),
    ]
    for time, lift, width, height in beats:
        key(hop, "location", time, lift, 2)
        key(hop, "scale", time, (width, width, height))
    for time, travel, tilt in [(0, 0, 0), (0.46, 0, 0), (0.84, 0.10, 0.055), (1.38, 0.04, 0),
                               (2, 0, 0), (2.46, 0, 0), (2.84, -0.10, -0.055), (3.38, -0.04, 0),
                               (LOOP_SECONDS, 0, 0)]:
        key(hop, "location", time, travel, 0)
        key(hop, "rotation_euler", time, tilt, 1)
    hop.animation_data.action.name = f"{name} | Bounce and settle"

    for eye in eyes:
        for time, opening in [(0, 1), (0.17, 1), (0.25, 0.16), (0.38, 1),
                              (3.53, 1), (3.67, 0.16), (3.8, 1), (LOOP_SECONDS, 1)]:
            key(eye, "scale", time, opening, 2)
        eye.animation_data.action.name = f"{eye.name} | Blink"


def build_monster(design, scene):
    name = design["name"]
    collection = bpy.data.collections.new(f"{name} • {design['family']}")
    scene.collection.children.link(collection)
    collection.asset_mark()
    collection.asset_data.description = design["description"]
    collection.asset_data.tags.new(design["family"])

    anchor = empty(f"{name} | Anchor", collection)
    anchor["Character ID"] = design["id"]
    anchor["Habitat"] = design["family"]
    anchor["Description"] = design["description"]
    hop = empty(f"{name} | Hop", collection, anchor)
    spin = empty(f"{name} | Spin", collection, hop)
    hop["motion"] = "bounce"
    spin["motion"] = "spin"
    form = empty(f"{name} | Form", collection, spin)
    light, body, dark = design["colors"]
    palette = {"light": light, "body": body, "dark": dark, "accent": design["accent"], "cream": CREAM}
    surfaces = []

    if design["id"] not in {"orbit", "ripple"}:
        for index, (outline, role) in enumerate(design.get("back", []), 1):
            clay_part(f"{name} | Back part {index}", outline, palette[role], 0.19 if design["id"] == "bloom" else 0.135, 0.05,
                      collection, form, surfaces)
    if design["id"] == "orbit":
        planet_body(f"{name} | Body", body, collection, form, surfaces)
        saturn_ring(f"{name} | Ring", collection, form, design["accent"])
    elif design["id"] == "ripple":
        ripple_body(design, collection, form, surfaces)
    else:
        depth = {"puddle": 0.30, "pebble": 0.37, "truffle": 0.39}
        clay_part(f"{name} | Body", design["body"], body, depth.get(design["id"], 0.42), 0,
                  collection, form, surfaces)
        for index, (outline, role) in enumerate(design.get("front", []), 1):
            thickness, center = {"truffle": (0.42, -0.11), "boba": (0.395, 0)}.get(
                design["id"], (0.11, -0.23))
            clay_part(f"{name} | Front part {index}", outline, palette[role], thickness, center, collection, form, surfaces)

    polish_palette(form, design)
    solid_bottom = min(vertex.co.z for obj in form.children for vertex in obj.data.vertices)
    form.location.z = -solid_bottom
    form["Rest height"] = max(vertex.co.z for obj in form.children for vertex in obj.data.vertices) - solid_bottom
    for index, (outline, color, opacity) in enumerate(design["marks"], 1):
        mark_rings = rings(outline)
        # Layer glints over painted panels without coplanar fragments.
        layer = 0.008 if (design["id"], index) in {("beacon", 2), ("sorbet", 4)} else 0.0035
        relief = 0.011 if design["id"] in {"crumb", "truffle", "boba", "dot"} else 0.0035
        if design["id"] in {"beacon", "sorbet"}:
            relief = 0
        decal(f"{name} | Mark {index}", mark_rings, surfaces, collection, form, palette[color],
              opacity * (0.88 if color == "light" else 1), offset=layer, relief=relief)
        if color in {"accent", "dark", "cream"}:
            decal(f"{name} | Back mark {index}", mark_rings, surfaces, collection, form,
                  palette[color], opacity * 0.82, offset=layer + 0.002, rear=True, relief=relief)

    for index, (outline, color, opacity) in enumerate(design.get("inlays", []), 1):
        contours = rings(outline)
        if SMALL and max(np.ptp(ring, axis=0).max() for ring in contours) < 3:
            continue
        overlay = design["id"] in {"boba", "dot", "truffle"}
        decal(f"{name} | Inlay {index}", contours, surfaces, collection, form,
              palette[color], opacity, offset=0.016 if overlay else 0.008, relief=0.002)

    eyes = add_face(design, surfaces, collection, form)
    animate(name, hop, spin, eyes)
    return collection, anchor


def thin_tracks(model, buffers):
    """Keep 60 Hz source samples at extrema and wherever interpolation needs them."""
    accessors = model["accessors"]
    views = model["bufferViews"]
    used = {}
    for sampler in model["animations"][0]["samplers"]:
        output = sampler["output"]
        if output in used:
            sampler["input"] = used[output]
            continue
        source = accessors[sampler["input"]]
        target = accessors[output]
        times = np.frombuffer(buffers[source["bufferView"]], dtype="<f4")
        values = np.frombuffer(buffers[target["bufferView"]], dtype="<f4").reshape(len(times), -1)
        if len(times) != FPS * LOOP_SECONDS + 1 or sampler.get("interpolation", "LINEAR") != "LINEAR":
            raise ValueError("Expected a uniformly sampled four-second clip")
        # Keep the full spin. The short tilt, bounce and eyelid curves have long holds.
        if values.shape[1] == 4 and np.ptp(values, axis=0).max() > 1:
            continue
        keep = {0, len(times)-1}
        pending = [(0, len(times)-1)]
        while pending:
            a, b = pending.pop()
            if b <= a + 1:
                continue
            interp = np.linspace(values[a], values[b], b-a+1)
            errors = np.max(np.abs(values[a:b+1] - interp), axis=1)
            pivot = int(errors.argmax())
            if errors[pivot] > (0.001 if SMALL else 0.00025):
                keep.add(a+pivot)
                pending.extend([(a, a+pivot), (a+pivot, b)])
        samples = sorted(keep)
        target["count"] = len(samples)
        buffers[target["bufferView"]] = values[samples].tobytes()
        sampler["input"] = used[output] = len(accessors)
        accessors.append(dict(source, count=len(samples), bufferView=len(views)))
        views.append({"buffer": 0})
        buffers.append(times[samples].tobytes())


def compact_attributes(path):
    """Store quantized point data and curves without an external decoder."""
    source = path.read_bytes()
    json_size = struct.unpack_from("<I", source, 12)[0]
    model = json.loads(source[20:20 + json_size])
    binary = memoryview(source)[28 + json_size:]
    views = model["bufferViews"]
    buffers = [binary[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in views]
    thin_tracks(model, buffers)
    for mesh_index, mesh in enumerate(model["meshes"]):
        node = next(n for n in model["nodes"] if n.get("mesh") == mesh_index)
        for primitive in mesh["primitives"]:
            for key in ("COLOR_0", "NORMAL", "POSITION"):
                attr = model["accessors"][primitive["attributes"][key]]
                index = attr["bufferView"]
                # glTF requires four-byte aligned vertex strides, even for VEC3 bytes.
                if (attr["componentType"] != 5126 or attr["type"] != "VEC3"
                        or attr.get("byteOffset", 0) or len(buffers[index]) != attr["count"] * 12):
                    raise ValueError(f"Unexpected Blender buffer layout for {key}")
                values = np.frombuffer(buffers[index], dtype="<f4").reshape(-1, 3)
                if key == "POSITION":
                    # Put the body in a two-metre signed box. Eye vertices are
                    # already relative to the blink pivot and need no translation.
                    if not node.get("extras", {}).get("motion"):
                        assert "translation" not in node
                        node["translation"] = ((values.min(axis=0) + values.max(axis=0)) / 2).tolist()
                        values = values - node["translation"]
                    if np.max(np.abs(values)) > 1:
                        raise ValueError(f"{path.stem} exceeds the quantization box")
                    packed = np.zeros((len(values), 4), dtype="<i2")
                    packed[:, :3] = np.rint(values * 32767)
                    buffers[index] = packed.tobytes()
                    attr.update(componentType=5122, normalized=True, min=packed[:, :3].min(axis=0).tolist(),
                                max=packed[:, :3].max(axis=0).tolist())
                    views[index]["byteStride"] = 8
                    continue
                normal = key == "NORMAL"
                packed = np.zeros((len(values), 4), dtype=np.int8 if normal else np.uint8)
                packed[:, :3] = np.rint(np.clip(values, -1 if normal else 0, 1) * (127 if normal else 255))
                buffers[index] = packed.tobytes()
                attr.update(componentType=5120 if normal else 5121, normalized=True)
                views[index]["byteStride"] = 4
    for key in ("extensionsUsed", "extensionsRequired"):
        model.setdefault(key, []).append("KHR_mesh_quantization")
    payload = bytearray()
    for view, data in zip(views, buffers):
        view.update(byteOffset=len(payload), byteLength=len(data))
        payload.extend(data)
        payload.extend(bytes(-len(payload) % 4))
    model["buffers"][0]["byteLength"] = len(payload)
    header = json.dumps(model, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    path.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 28 + len(header) + len(payload),
                                 len(header), b"JSON") + header
                     + struct.pack("<I4s", len(payload), b"BIN\0") + payload)


def export_monster(scene, collection, destination):
    """Batch fixed parts for the web, keeping separate editable pieces in Blender."""
    scene.frame_set(1)
    fixed = [obj for obj in collection.objects if obj.type == "MESH" and not obj.get("motion")]
    vertices, faces, colors = [], [], []
    for obj in fixed:
        mesh = obj.data
        offset = len(vertices)
        # Only the eyes have an offset origin. All static parts share Form space.
        assert obj.parent == fixed[0].parent and obj.location.length == 0
        faces.extend(tuple(i + offset for i in poly.vertices) for poly in mesh.polygons)
        vertices.extend(coordinates(mesh).tolist())
        pigment = mesh.color_attributes.get("Pigment")
        rgba = np.empty((len(mesh.vertices), 4), dtype=np.float32)
        if pigment:
            pigment.data.foreach_get("color", rgba.ravel())
        else:
            rgba[:] = mesh.materials[0].diffuse_color
        colors.append(rgba[:, :3])
    batch = new_mesh(f"{destination.stem} | Painted clay", vertices, faces,
                     material("Painted clay", "#ffffff", 0.57), collection, fixed[0].parent)
    paint_vertices(batch, np.concatenate(colors))
    for obj in fixed:
        collection.objects.unlink(obj)
    try:
        result = bpy.ops.export_scene.gltf(
            filepath=str(destination), export_format="GLB", collection=collection.name,
            export_animations=True, export_animation_mode="SCENE", export_frame_range=True,
            export_anim_scene_split_object=False, export_anim_slide_to_zero=True,
            export_frame_step=1, export_force_sampling=True, export_optimize_animation_size=True,
            export_extras=True, export_materials="EXPORT", export_texcoords=False,
            export_copyright="Monster Office contributors · MIT",
        )
        if result != {"FINISHED"}:
            raise RuntimeError(f"Export failed for {destination}")
        compact_attributes(destination)
    finally:
        for obj in fixed:
            collection.objects.link(obj)
        data = batch.data
        bpy.data.objects.remove(batch, do_unlink=True)
        bpy.data.meshes.remove(data)


def point_at(obj, location):
    obj.rotation_euler = (Vector(location) - obj.location).to_track_quat("-Z", "Y").to_euler()


def studio_camera(scene, name, position, target, scale):
    data = bpy.data.cameras.new(name)
    data.type = "ORTHO"
    data.ortho_scale = scale
    camera = bpy.data.objects.new(name, data)
    scene.collection.objects.link(camera)
    camera.location = position
    point_at(camera, target)
    scene.camera = camera
    return camera


def area_light(scene, name, position, target, energy, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = position
    point_at(obj, target)


def scene_settings(scene, width, height):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 28
    scene.cycles.use_denoising = True
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = LOOP_END
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new(f"{scene.name} | Ambient")
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.88, 0.93, 1.0, 1)
    sky.inputs["Strength"].default_value = 0.37


def platform(scene, name, center, radius, thickness, color):
    points, faces = [], []
    steps = 64
    for i in range(steps):
        angle = i * math.tau / steps
        dx, dy = radius * math.cos(angle), radius * math.sin(angle)
        points.extend([(center[0] + dx, center[1] + dy, center[2]),
                       (center[0] + dx, center[1] + dy, center[2] - thickness)])
        faces.append((2 * i + 1, (2 * i + 2) % (2 * steps) + 1,
                      (2 * i + 2) % (2 * steps), 2 * i))
    faces += [tuple(range(0, steps * 2, 2)), tuple(reversed(range(1, steps * 2, 2)))]
    stand = new_mesh(name, points, faces, material(name, color, 0.74), scene.collection, None)
    for polygon in stand.data.polygons:
        polygon.use_smooth = len(polygon.vertices) == 4
    bevel = stand.modifiers.new("Soft edge", "BEVEL")
    bevel.width = 0.035
    bevel.segments = 3


def set_viewport(scene, camera):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            space = area.spaces.active
            space.region_3d.view_perspective = "CAMERA"
            space.region_3d.view_camera_zoom = -1
            space.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
            space.shading.color_type = "MATERIAL"
            space.shading.light = "STUDIO"
            space.shading.show_cavity = True
            space.overlay.show_overlays = False


def build_solo(collection, anchor):
    scene = bpy.data.scenes.new("Moss • Turntable")
    scene_settings(scene, 700, 700)
    reference = empty("Moss | Collection instance", scene.collection)
    reference.instance_type = "COLLECTION"
    reference.instance_collection = collection
    collection.instance_offset = anchor.location.copy()

    platform(scene, "Turntable | Mint clay", (0, 0, -0.006), 1.28, 0.126, "#d1e3cd")
    new_mesh("Turntable | Backdrop",
             [(-100, -100, -0.133), (100, -100, -0.133), (100, 100, -0.133), (-100, 100, -0.133)],
             [(0, 1, 2, 3)], material("Turntable | Studio floor", "#e5f0e1", 0.8), scene.collection, None)
    camera = studio_camera(scene, "Turntable camera", (2.0, -9, 3.4), (0, 0, 0.99), 3.2)
    area_light(scene, "Large softbox", (-3, -4, 5), (0, 0, 0.7), 270, 4, (1, 0.95, 0.88))
    area_light(scene, "Fill", (4, -2, 3), (0, 0, 1), 125, 3, (0.88, 0.95, 1))
    area_light(scene, "Rim", (1, 3, 4), (0, 0, 1), 275, 3, (1, 0.97, 0.9))
    scene.render.filepath = "//renders/moss-turntable"
    scene.frame_set(1)
    return scene, camera


def main():
    global SMALL
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError("Build in a fresh background Blender process.")
    parser = argparse.ArgumentParser()
    parser.add_argument("--designs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--only")
    parser.add_argument("--small", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    output = args.output.resolve()
    SMALL = args.small
    models = output / "models" / ("small" if SMALL else "")
    models.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Spin & bounce"
    designs = json.loads(args.designs.read_text())
    if args.only:
        designs = [design for design in designs if design["id"] == args.only]
        if not designs:
            raise ValueError(f"Unknown monster ID: {args.only}")

    rows = math.ceil(len(designs) / 6)
    scene_settings(scene, 1540, max(970, 40 + 232 * rows))
    characters = []
    for design in designs:
        collection, anchor = build_monster(design, scene)
        export_monster(scene, collection, models / f"{design['id']}.glb")
        characters.append((design, collection, anchor))

    if SMALL:
        return
    scene.name = "Monster Office • Roster"
    for index, (design, _, anchor) in enumerate(characters):
        column_count = min(len(characters), 6)
        anchor.location = ((index % 6 - (column_count - 1) / 2) * 2.27, 0, (rows - 1 - index // 6) * 2.37)
        platform(scene, f"{design['name']} | Display stand", anchor.location, 1.0, 0.095, design["tile"])

    center = (0, 0, (rows - 1) * 2.37 / 2 + 0.96)
    scale = max(15.7, 2.37 * rows + 0.8) if len(characters) > 1 else 3.4
    camera = studio_camera(scene, "Roster camera", (0, -24, center[2] + 2), center, scale)
    area_light(scene, "Roster | Key", (-6, -14, center[2] + 4), center, 1850, 13, (1, 0.94, 0.88))
    area_light(scene, "Roster | Fill", (7, -8, center[2]), center, 615, 10, (0.86, 0.94, 1))
    area_light(scene, "Roster | Rim", (0, 8, center[2] + 3), center, 1470, 12, (1, 0.98, 0.92))
    scene.render.film_transparent = True
    scene.render.filepath = "//renders/roster"
    studio_monster = next((item for item in characters if item[0]["id"] == "moss"), None)
    if studio_monster:
        _, collection, anchor = studio_monster
        build_solo(collection, anchor)
    scene.frame_set(1)
    set_viewport(scene, camera)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "monster-office.blend"), compress=True)


if __name__ == "__main__":
    main()
