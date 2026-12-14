"""Generate the twelve logger land patterns. Dimensions in mm, see docs/footprints.md."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESIGN = json.loads((ROOT / "design.json").read_text())
OUT = ROOT / "VF.pretty"
OUT.mkdir(exist_ok=True)
SMD = '"F.Cu" "F.Mask" "F.Paste"'
METAL = '"F.Cu" "F.Mask"'


def rect(x, y, w, h, layer="F.Fab"):
    width = 0.05 if layer == "F.CrtYd" else 0.1
    return (
        f"(fp_rect (start {x - w / 2:g} {y - h / 2:g}) (end {x + w / 2:g} {y + h / 2:g}) "
        f'(stroke (width {width}) (type solid)) (fill none) (layer "{layer}"))'
    )


def pad(n, x, y, w, h, shape="rect", layers=SMD, extra=""):
    return (
        f'(pad "{n}" smd {shape} (at {x:g} {y:g}) (size {w:g} {h:g}) '
        f"(layers {layers}){extra})"
    )


def polygon(n, x, y, points, layers=SMD):
    coords = " ".join(f"(xy {a:g} {b:g})" for a, b in points)
    return pad(
        n,
        x,
        y,
        0.1,
        0.1,
        "custom",
        layers,
        " (options (clearance outline) (anchor rect))"
        f" (primitives (gr_poly (pts {coords}) (width 0) (fill yes)))",
    )


def write(ref, body, court, mark, items, model="", angle=0):
    if ref == "J1":
        # Gang the contact rows and bridge the two locator-to-anchor slivers.
        mark = (-4.25, -1.8)
        for sign in [-1, 1]:
            for side in [-1, 1]:
                items.append(
                    f'(fp_rect (start {side * 1.45} {sign * 0.42}) (end {side * 2.55} {sign * 1.31}) (stroke (width 0) (type solid)) (fill solid) (layer "F.Mask"))'
                )
            items.append(
                f'(fp_rect (start {sign * 2.6} -1.2) (end {sign * 3.9} 1.2) (stroke (width 0) (type solid)) (fill solid) (layer "F.Mask"))'
            )
    mpn = DESIGN[ref]["mpn"]
    x, y = mark
    lines = [
        f'(footprint "{ref}" (version 20241229) (generator "logger_footprints")',
        '(layer "F.Cu")',
        f'(descr "{mpn}")',
        "(attr smd allow_soldermask_bridges)" if ref == "U6" else "(attr smd)",
        rect(*body),
        rect(*court, "F.CrtYd"),
        f"(fp_circle (center {x:g} {y:g}) (end {x + 0.12:g} {y:g}) "
        '(stroke (width 0.04) (type solid)) (fill solid) (layer "F.SilkS"))',
    ]
    for name, value in [("Reference", "REF**"), ("Value", DESIGN[ref]["value"])]:
        lines.append(
            f'(property "{name}" "{value}" (at 0 0) (layer "F.Fab") '
            "(hide yes) (effects (font (size 0.6 0.6) (thickness 0.1))))"
        )
    lines.extend(items)
    if model:
        lib, part = model.split("/")
        lines.append(
            f'(model "${{KICAD9_3DMODEL_DIR}}/{lib}.3dshapes/{part}.step" '
            f"(offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 {angle})))"
        )
    (OUT / f"{ref}.kicad_mod").write_text("\n  ".join(lines) + "\n)\n")


def connectors():
    items = []
    pins = [1, 4, 5, 6, 7, 8, 9, 12]
    for row, sign in [("A", -1), ("B", 1)]:
        for n, x in zip(pins, [-2.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 2.75]):
            items.append(pad(f"{row}{n}", -sign * x, sign * 0.865, 0.30, 0.87))
    for n, (x, y) in enumerate(
        [(-2.4, -2.15), (2.4, -2.15), (2.4, 2.15), (-2.4, 2.15)], 1
    ):
        items.append(
            f'(pad "SH{n}" thru_hole oval (at {x} {y}) (size 1.35 1.1) '
            '(drill oval 0.85 0.6) (layers "*.Cu" "*.Mask"))'
        )
    items += [
        '(pad "" np_thru_hole circle (at -3.75 0) (size 0.52 0.52) (drill 0.52) (layers "*.Cu" "*.Mask"))',
        '(pad "" np_thru_hole oval (at 3.75 0) (size 0.72 0.52) (drill oval 0.72 0.52) (layers "*.Cu" "*.Mask"))',
    ]
    write("J1", (0, 0, 8.94, 3.16), (0, 0, 11, 6.4), (-3.5, -1.2), items)
    write(
        "J2",
        (0, -1.75, 7.95, 5),
        (0, -0.5, 9.4, 8.5),
        (-1.95, 2.65),
        [pad(1, -1, 0.5, 1, 5.5), pad(2, 1, 0.5, 1, 5.5)]
        + [pad("", x, -1.75, 1.6, 3) for x in (-3.4, 3.4)],
    )
    write(
        "J3",
        (0, 0, 6.35, 3.43),
        (0, 0, 7.4, 7.9),
        (-3.35, 2.9),
        [
            pad(2 * i + n, (i - 2) * 1.27, y, 0.74, 2.79)
            for i in range(5)
            for n, y in [(1, 2.035), (2, -2.035)]
        ],
        "Connector_PinHeader_1.27mm/PinHeader_2x05_P1.27mm_Vertical_SMD",
        90,
    )


def module():
    items = [rect(0, -5.6, 13.2, 5.4)]
    for i in range(11):
        items += [
            pad(1 + i, -5.9, -1.3 + i * 0.8, 0.8, 0.4),
            pad(25 + i, 5.9, 6.7 - i * 0.8, 0.8, 0.4),
        ]
    for i in range(13):
        items += [
            pad(12 + i, -4.8 + i * 0.8, 7.6, 0.4, 0.8),
            pad(36 + i, 4.8 - i * 0.8, -2.2, 0.4, 0.8),
        ]
    for x in (-1.975, 0, 1.975):
        for y in (0.725, 2.7, 4.675):
            if x < 0 and y < 1:
                items.append(
                    polygon(
                        49,
                        x,
                        y,
                        [
                            (-0.725, -0.125),
                            (-0.125, -0.725),
                            (0.725, -0.725),
                            (0.725, 0.725),
                            (-0.725, 0.725),
                        ],
                    )
                )
            else:
                items.append(pad(49, x, y, 1.45, 1.45))
    for n, x, y in [
        (50, 5.95, -2.25),
        (51, 5.95, 7.65),
        (52, -5.95, 7.65),
        (53, -5.95, -2.25),
    ]:
        items.append(pad(n, x, y, 0.7, 0.7))
    items.append("""(zone (net 0) (net_name "") (layers "*.Cu") (name "Antenna") (hatch edge 0.5)
    (connect_pads (clearance 0)) (min_thickness 0.1)
    (keepout (tracks not_allowed) (vias not_allowed) (pads not_allowed)
             (copperpour not_allowed) (footprints not_allowed))
    (polygon (pts (xy -6.6 -8.3) (xy 6.6 -8.3) (xy 6.6 -2.9) (xy -6.6 -2.9))))""")
    write("U4", (0, 0, 13.2, 16.6), (0, 0, 14.2, 17.6), (-6.75, -1.3), items)


def sensors():
    items = []
    for i in range(4):
        items += [
            pad(i + 1, -1.1625, -0.75 + i * 0.5, 0.575, 0.35),
            pad(i + 8, 1.1625, 0.75 - i * 0.5, 0.575, 0.35),
        ]
    for i in range(3):
        items += [
            pad(i + 5, -0.5 + i * 0.5, 0.9125, 0.35, 0.575),
            pad(i + 12, 0.5 - i * 0.5, -0.9125, 0.35, 0.575),
        ]
    # Let the project merge adjacent 0.10 mm coverlay expansions.
    write(
        "U5",
        (0, 0, 3, 2.5),
        (0, 0, 3.6, 3.1),
        (-1.35, -1.38),
        items,
        "Package_LGA/LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y",
    )
    items = []
    for i in range(2):
        items += [
            pad(1 + i, 0.25 - i * 0.5, -0.7625, 0.30, 0.325),
            pad(6 + i, -0.25 + i * 0.5, 0.7625, 0.30, 0.325),
        ]
    for i in range(3):
        items += [
            pad(3 + i, -0.7625, -0.5 + i * 0.5, 0.325, 0.30),
            pad(8 + i, 0.7625, 0.5 - i * 0.5, 0.325, 0.30),
        ]
    # Bosch fig. 32 specifies a common 2.2 mm opening under the package.
    items.extend(
        [
            "(fp_rect (start -1.1 -1.1) (end 1.1 1.1) (stroke (width 0) "
            '(type solid)) (fill solid) (layer "F.Mask"))'
        ]
    )
    write("U6", (0, 0, 2, 2), (0, 0, 3.2, 3.2), (0.92, -1.45), items)


def controls():
    # E-Switch P010337. Mirror the outer 0.2 mm ears on each side.
    outline = [
        (-0.35, -0.35),
        (0.15, -0.35),
        (0.15, -0.55),
        (0.35, -0.55),
        (0.35, 0.55),
        (0.15, 0.55),
        (0.15, 0.35),
        (-0.35, 0.35),
    ]
    for ref in ("SW1", "SW2"):
        items = [
            polygon(n, side * 2.225, y, [(side * x, v) for x, v in outline])
            for n, side, y in [
                (1, -1, -1.75),
                (2, 1, -1.75),
                (3, -1, 1.75),
                (4, 1, 1.75),
            ]
        ]
        write(ref, (0, 0, 4.5, 4.5), (0, 0, 5.8, 5.3), (-2.1, -2.5), items)
    write(
        "SW3",
        (0, 0, 2.4, 6.2),
        (0, 0, 3, 9.5),
        (-0.92, 3.8),
        [pad(1, 0, 3.81, 0.76, 1.27), pad(2, 0, -3.81, 0.76, 1.27)],
    )
    write(
        "BZ1",
        (0, 0, 12, 12),
        (0, 0, 13.1, 12.7),
        (-5.6, -2.55),
        [pad(1, -5.6, 0, 1.2, 4), pad(2, 5.6, 0, 1.2, 4)],
    )


def power():
    items = []
    for i in range(7):
        items += [
            pad(i + 1, -1.4, -1.5 + i * 0.5, 0.6, 0.24, "oval"),
            pad(i + 8, 1.4, 1.5 - i * 0.5, 0.6, 0.24, "oval"),
        ]
    # PGND fingers are integral with the EP. Rotate the TI artwork to pin 1 upper left.
    edge = [
        (-0.79, -2.2),
        (-0.59, -2.2),
        (-0.59, -1.425),
        (-0.33, -1.425),
        (-0.33, -2.2),
        (-0.13, -2.2),
        (-0.13, -1.425),
        (0.13, -1.425),
        (0.13, -2.2),
        (0.33, -2.2),
        (0.33, -1.425),
        (0.59, -1.425),
        (0.59, -2.2),
        (0.79, -2.2),
    ]
    items.append(polygon(15, 0, 0, edge + [(-x, -y) for x, y in edge], METAL))
    for sign in (-1, 1):
        for x in (-0.69, -0.23, 0.23, 0.69):
            items.append(pad("", x, sign * 1.775, 0.2, 0.85, layers='"F.Paste"'))
        for x in (-0.46, 0.46):
            items.append(pad("", x, sign * 0.725, 0.66, 1.25, layers='"F.Paste"'))
    write(
        "U2",
        (0, 0, 3, 4),
        (0, 0, 4, 5),
        (-1.55, -2.1),
        items,
        "Package_DFN_QFN/DFN-14-1EP_3x4mm_P0.5mm_EP1.7x3.3mm",
    )
    items = [
        pad(17, 0, 0, 1.68, 1.68, layers=METAL),
        pad("", 0, 0, 1.55, 1.55, layers='"F.Paste"'),
    ]
    for i in range(4):
        t = -0.75 + i * 0.5
        for n, x, y, w, h in [
            (1, -1.4, t, 0.6, 0.24),
            (5, t, 1.4, 0.24, 0.6),
            (9, 1.4, -t, 0.6, 0.24),
            (13, -t, -1.4, 0.24, 0.6),
        ]:
            items.append(
                pad(
                    n + i, x, y, w, h, "roundrect", extra=" (roundrect_rratio 0.208333)"
                )
            )
    write(
        "U7",
        (0, 0, 3, 3),
        (0, 0, 4, 4),
        (-1.5, -1.5),
        items,
        "Package_DFN_QFN/QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm",
    )


if __name__ == "__main__":
    connectors()
    module()
    sensors()
    controls()
    power()
