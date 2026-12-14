"""Increase copper width where neighbouring copper and coverlay allow it."""

from math import floor

from shapely import STRtree
from shapely.geometry import LineString, Point, box


def expand(routes, fixed, pads):
    objects = []
    for r, n, x, y, w, h, z in pads:
        objects.append(
            (n, 2 if z else 0, box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), 0, 0.25)
        )
    for n, z, x, y, u, v, w in fixed + routes:
        objects.append(
            (
                n,
                z,
                Point(x, y) if z == 2 else LineString([(x, y), (u, v)]),
                w / 2,
                0.101,
            )
        )
    tree = STRtree([o[2] for o in objects])
    sizes = [o[3] for o in objects]
    for i, (n, z, x, y, u, v, w) in enumerate(routes):
        if z == 2:
            continue
        index = len(objects) - len(routes) + i
        line = objects[index][2]
        maxw = {
            "VBUS": 0.5,
            "VBAT": 0.40,
            "GND": 0.35,
            "1V1": 0.32,
            "3V3": 0.32,
        }.get(n, 0.15)
        for j in tree.query(line.buffer(0.87)):
            other, layer, g, _, gap = objects[j]
            if n == other or layer not in (2, z):
                continue
            maxw = min(maxw, 2 * (line.distance(g) - sizes[j] - gap))
        sizes[index] = max(0.1, 0.01 * floor(100 * maxw + 0.0001)) / 2
        routes[i] = (n, z, x, y, u, v, round(2 * sizes[index], 2))
    return routes


def fillets(routes, pads):
    """Return small tapered copper tabs where the trace leaves a wider land."""
    objects = []
    for r, n, x, y, w, h, z in pads:
        objects.append(
            (
                n,
                2 if z else 0,
                box(x - w / 2, y - h / 2, x + w / 2, y + h / 2),
                0.252,
                r,
            )
        )
    for n, z, x, y, u, v, w in routes:
        g = Point(x, y) if z == 2 else LineString([(x, y), (u, v)])
        objects.append((n, z, g.buffer(w / 2), 0.11, "via" if z == 2 else ""))
    tree = STRtree([o[2] for o in objects])
    from shapely.geometry import Polygon

    for n, z, x, y, u, v, w in routes:
        if z == 2 or w > 0.31 or n.startswith(("USB_D", "QSPI", "X")):
            continue
        for a, b, c, d in ((x, y, u, v), (u, v, x, y)):
            pt = Point(a, b)
            length = pt.distance(Point(c, d))
            if length < 0.32:
                continue
            dx = (c - a) / length
            dy = (d - b) / length
            ray = LineString([(a, b), (c, d)])
            for j in tree.query(pt):
                name, layer, g, _, ref = objects[j]
                if name != n or not ref or layer not in (2, z) or not g.covers(pt):
                    continue
                t = ray.intersection(g).length
                if t + 0.18 > length:
                    continue
                head = min(0.18, max(0.105, t * 0.65))
                if head < w * 0.65:
                    continue

                def p(t, r):
                    return (a + dx * t - dy * r, b + dy * t + dx * r)

                verts = [
                    p(t - 0.085, -head),
                    p(t + 0.08, -0.5 * head - w * 0.23),
                    p(min(t + 0.26, length), -w * 0.46),
                    p(min(t + 0.26, length), w * 0.46),
                    p(t + 0.08, 0.5 * head + w * 0.23),
                    p(t - 0.085, head),
                ]
                poly = Polygon(verts)
                if (
                    not poly.is_valid
                    or not g.covers(Point(verts[0]))
                    or not g.covers(Point(verts[-1]))
                ):
                    continue
                if all(
                    net == n or lay not in (2, z) or shape.distance(poly) >= gap
                    for net, lay, shape, gap, _ in (
                        objects[k] for k in tree.query(poly.buffer(0.28))
                    )
                ):
                    yield n, z, verts
                break
