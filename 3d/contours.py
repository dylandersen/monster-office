"""Sample the quadratic, cubic and elliptical curves in the avatar artwork."""

import math
import re

TOKEN = re.compile(r"[A-Za-z]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
ARGUMENTS = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "C": 6, "A": 7, "Z": 0}


def curve_points(points, length):
    """Sample one Bézier using De Casteljau interpolation."""
    count = max(2, math.ceil(length / 0.85))
    for step in range(1, count + 1):
        t = step / count
        level = points
        while len(level) > 1:
            level = [
                ((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1])
                for a, b in zip(level, level[1:])
            ]
        yield level[0]


def arc_points(start, end, rx, ry, rotation, large, sweep):
    """Convert SVG endpoint arcs to a center and sample along the ellipse."""
    rx, ry = abs(rx), abs(ry)
    if not rx or not ry or start == end:
        yield end
        return

    angle = math.radians(rotation)
    c, s = math.cos(angle), math.sin(angle)
    dx, dy = (start[0] - end[0]) / 2, (start[1] - end[1]) / 2
    xp, yp = c * dx + s * dy, -s * dx + c * dy
    stretch = max(1, math.hypot(xp / rx, yp / ry))
    rx, ry = rx * stretch, ry * stretch
    denominator = (rx * yp) ** 2 + (ry * xp) ** 2
    sign = -1 if large == sweep else 1
    factor = sign * math.sqrt(max(0, ((rx * ry) ** 2 - denominator) / denominator))
    cxp, cyp = factor * rx * yp / ry, -factor * ry * xp / rx
    cx = c * cxp - s * cyp + (start[0] + end[0]) / 2
    cy = s * cxp + c * cyp + (start[1] + end[1]) / 2
    first = math.atan2((yp - cyp) / ry, (xp - cxp) / rx)
    last = math.atan2((-yp - cyp) / ry, (-xp - cxp) / rx)
    arc = (last - first) % math.tau
    if not sweep:
        arc -= math.tau

    steps = max(4, math.ceil(abs(arc) * max(rx, ry) / 0.85))
    for step in range(1, steps):
        t = first + arc * step / steps
        x, y = rx * math.cos(t), ry * math.sin(t)
        yield cx + c * x - s * y, cy + s * x + c * y
    yield end


def rings(outline):
    """Return counterclockwise polygon rings in SVG coordinates."""
    tokens = TOKEN.findall(outline)
    command = None
    current = (0, 0)
    start = current
    points = []
    result = []
    index = 0

    def add_ring():
        ring = []
        for point in points:
            if not ring or math.dist(point, ring[-1]) > 0.02:
                ring.append(point)
        if len(ring) > 2 and math.dist(ring[0], ring[-1]) < 0.02:
            ring.pop()
        if len(ring) < 3:
            return
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
        if abs(area) > 0.001:
            result.append(ring if area > 0 else list(reversed(ring)))

    while index < len(tokens):
        if tokens[index].isalpha():
            command = tokens[index]
            index += 1
        kind = command.upper()
        relative = command.islower()
        count = ARGUMENTS[kind]
        values = list(map(float, tokens[index:index + count]))
        index += count

        def pair(offset):
            x, y = values[offset:offset + 2]
            return (x + current[0], y + current[1]) if relative else (x, y)

        if kind == "M":
            add_ring()
            current = start = pair(0)
            points = [current]
            command = "l" if relative else "L"
        elif kind == "Z":
            add_ring()
            current = start
            points = []
            command = None
        elif kind in {"L", "H", "V"}:
            if kind == "L":
                end = pair(0)
            elif kind == "H":
                end = (values[0] + (current[0] if relative else 0), current[1])
            else:
                end = (current[0], values[0] + (current[1] if relative else 0))
            points.extend(curve_points([current, end], math.dist(current, end)))
            current = end
        elif kind == "A":
            end = pair(5)
            points.extend(arc_points(current, end, *values[:5]))
            current = end
        else:
            control = [current, pair(0), pair(2)]
            if kind == "C":
                control.append(pair(4))
            length = sum(math.dist(a, b) for a, b in zip(control, control[1:]))
            points.extend(curve_points(control, length))
            current = control[-1]
    add_ring()
    return result
