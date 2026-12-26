"""Find connected groups in hand routing for the grid router."""

from pathlib import Path

from fixed import fixed
from shapely import STRtree
from shapely.geometry import LineString, Point, box

geo = []


def item(n, z, g, points, grounded=False):
    geo.append((n, z, g, points, grounded))


for row in Path("build/pads").read_text().splitlines():
    ref, n, *coords = row.split()
    x, y, w, h, b = map(float, coords)
    if n != "-":
        item(n, 0, box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), [(x, y, 0)], b)
for n, z, x, y, u, v, w in fixed:
    if z == 2:
        item(n, z, Point(x, y).buffer(w / 2), [(x, y, 0), (x, y, 1)], True)
    else:
        pts = []
        line = LineString([(x, y), (u, v)])
        for i in range(1 + round(line.length * 10)):
            p = line.interpolate(i / 10)
            if p.x <= 17.16 or p.x >= 27.34:
                pts.append((p.x, p.y, z))
        item(n, z, line.buffer(w / 2), pts)
tree = STRtree([i[2] for i in geo])
seen = set()
with open("build/groups", "w") as f:
    for j, (name, *_) in enumerate(geo):
        if j in seen:
            continue
        group: set[tuple[int, int, int]] = set()
        stack = [j]
        grounded = False
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            n, z, g, points, through = geo[i]
            grounded |= bool(through)
            group.update(
                (round(x * 20), round(y * 20), layer) for x, y, layer in points
            )
            for m in tree.query(g, predicate="intersects"):
                if geo[m][0] == name and (z == geo[m][1] or 2 in (z, geo[m][1])):
                    stack.append(m)
        for radio in [False, True]:
            pts = sorted((x, y, z) for x, y, z in group if (x > 440) == radio)
            if pts:
                print(
                    name,
                    int(radio),
                    int(grounded),
                    len(pts),
                    *(f"{x} {y} {z}" for x, y, z in pts),
                    file=f,
                )
