"""Small original VRML envelopes for packages absent from the KiCad 9 library.
Coordinates use mm, front view, +y up. These are assembly illustrations only.
"""

from pathlib import Path
from shapely.geometry import box
from shapely.ops import triangulate

root = Path("models")
root.mkdir(exist_ok=True)
black = "232529"
dark = "101319"
grey = "44484a"
tin = "b9bec2"
plastic = "f1ede2"
gold = "d59b37"
red = "b22920"
shapes = []


def mesh(geom, z, h, col):
    # Extrude perimeter and triangulate holes for the connector and case rims.
    points = []
    faces = []
    for t in triangulate(geom):
        if not geom.covers(t.representative_point()):
            continue
        i = len(points)
        points.extend((x, y, z + h) for x, y in list(t.exterior.coords)[:3])
        faces.extend([(i, i + 1, i + 2), (i + 3, i + 5, i + 4)])
        points.extend((x, y, z) for x, y in list(t.exterior.coords)[:3])
    for ring in [geom.exterior, *geom.interiors]:
        for a, c in zip(ring.coords, list(ring.coords)[1:]):
            i = len(points)
            points.extend([(*a, z), (*c, z), (*c, z + h), (*a, z + h)])
            faces.append((i, i + 1, i + 2, i + 3))
    coords = ", ".join(" ".join(f"{v / 2.54:.5f}" for v in q) for q in points)
    idx = ", ".join(" ".join(map(str, f)) + " -1" for f in faces)
    rgb = " ".join("%.3f" % (v / 255) for v in bytes.fromhex(col))
    shapes.append(f"""Shape {{ appearance Appearance {{ material Material {{ diffuseColor {rgb} specularColor .21 .21 .21 shininess .35 }} }}
 geometry IndexedFaceSet {{ solid FALSE coord Coordinate {{ point [ {coords} ] }} coordIndex [ {idx} ] }} }}""")


def rect(x, y, w, d, r=0):
    r = min(r, w * 0.499, d * 0.499)
    return (
        box(x - w / 2 + r, y - d / 2 + r, x + w / 2 - r, y + d / 2 - r).buffer(
            r, quad_segs=5
        )
        if r
        else box(x - w / 2, y - d / 2, x + w / 2, y + d / 2)
    )


def block(x, y, z, w, d, h, c, r=0):
    mesh(rect(x, y, w, d, r), z, h, c)


def save(name):
    (root / (name + ".wrl")).write_text(
        "#VRML V2.0 utf8\n# VF mechanical envelope, approximate\n"
        + "\n".join(shapes)
        + "\n"
    )
    shapes.clear()


block(0, 0, 0.04, 7, 7, 0.84, black, 0.1)
block(-2.65, 2.65, 0.88, 0.52, 0.52, 0.01, "88888b", 0.26)
for i in range(-7, 8):
    for s in [-1, 1]:
        block(i * 0.4, 3.39 * s, 0, 0.18, 0.26, 0.18, tin)
        block(3.39 * s, i * 0.4, 0, 0.26, 0.18, 0.18, tin)
save("U1")
block(0, 0, 0, 13.2, 16.6, 0.68, "19362c", 0.22)
block(0, -2.7, 0.68, 12.25, 10.5, 1.5, "b1b8bd", 0.35)
block(0, -2.7, 2.18, 12, 10.25, 0.035, "c2c8cd", 0.35)
for i in range(6):
    block(-5 + i * 1.97, 5.4, 0.68, 0.42, 3.55, 0.028, "a99c53")
    if i != 5:
        block(
            -4.015 + i * 1.97, 7 if i % 2 == 0 else 3.85, 0.68, 2, 0.42, 0.03, "a99c53"
        )
for i in range(12):
    for s in [-1, 1]:
        block(6.4 * s, 1.3 - 0.8 * i, 0, 0.42, 0.38, 0.15, gold)
block(-4.9, 1.3, 2.215, 0.62, 0.62, 0.01, grey, 0.31)
save("U4")
block(0, 0, 0, 2, 2, 0.2, black)
block(0, 0, 0.2, 1.96, 1.96, 0.55, tin, 0.13)
block(0.38, 0.18, 0.75, 0.38, 0.38, 0.015, dark, 0.19)
save("U6")
block(0, 0, 0.1, 4, 4, 1.9, grey, 0.35)
for s in [-1, 1]:
    block(1.4 * s, 0, 0, 0.82, 3.4, 0.22, tin)
save("L2")
block(0, 0, 0, 4.5, 4.5, 0.47, black, 0.27)
block(0, 0, 0.47, 4.3, 4.3, 0.09, tin, 0.28)
block(0, 0, 0.56, 2.25, 2.25, 0.23, "353538", 1.125)
for s in [-1, 1]:
    for t in [-1, 1]:
        block(s * 2, t * 1.75, 0, 0.66, 0.6, 0.21, tin)
save("SW")
block(0, 0, 0, 2.4, 6.2, 1.3, red, 0.12)
block(0, 0, 1.30, 1.65, 3.3, 0.01, dark)
block(0, 0.73, 1.31, 1.43, 1.55, 0.43, plastic)
for t in [-1, 1]:
    block(0, t * 3.35, 0, 0.58, 1.3, 0.14, tin)
save("SW3")
block(0, 0, 0, 12, 12, 2.86, black, 0.58)
block(0, 0, 2.86, 11.68, 11.68, 0.14, "34353a", 0.6)
block(0, 0, 3, 3.65, 3.65, 0.015, dark, 1.825)
for t in [-1, 1]:
    block(t * 5.75, 0, 0, 0.65, 3, 0.3, tin)
save("BZ1")
block(0, 0, 0, 8.9, 3.15, 1.4, dark, 1.54)
mesh(rect(0, 0, 8.94, 3.16, 1.55) - rect(0, 0, 8.44, 2.66, 1.31), 1.25, 5.15, tin)
block(0, 0, 1.4, 6.7, 0.7, 3.84, grey, 0.2)
for s in [-1, 1]:
    for t in [-1, 1]:
        block(s * 2.4, t * 1.75, -0.6, 0.65, 0.9, 1.55, tin)
    for j in [-2.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 2.75]:
        block(j, s * 0.36, 2.55, 0.22, 0.05, 2.39, gold)
save("J1")
block(0, 1.75, 0, 7.95, 5, 1.2, plastic, 0.17)
mesh(rect(0, 1.75, 7.95, 5, 0.22) - rect(0, 1.75, 5, 4, 0.18), 1.2, 5.4, plastic)
for s in [-1, 1]:
    block(s, 1.75, 1.2, 0.5, 0.5, 4.1, tin)
    block(s, -0.95, 0, 0.54, 3.85, 0.18, tin)
    block(3.8 * s, 1.75, 0.1, 0.5, 2.4, 1.8, tin)
save("J2")
