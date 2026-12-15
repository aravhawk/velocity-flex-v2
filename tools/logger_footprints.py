"""Generate the compact logger land patterns. Dimensions in mm, see docs/footprints.md."""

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
    # Reduce the nine module EP apertures to limit float. The custom chamfer
    # gets the same inset as its neighbours.
    if n == 49:
        extra += " (solder_paste_margin -0.125)"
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
    if ref == "U5":
        # ST TN0018 §3.3 calls for 70–90% area on signal lands.
        lines.append("(solder_paste_margin_ratio -0.05)")
    lines.extend(items)
    if model:
        lib, part = model.split("/")
        lines.append(
            f'(model "${{KICAD9_3DMODEL_DIR}}/{lib}.3dshapes/{part}.step" '
            f"(offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 {angle})))"
        )
    (OUT / f"{ref}.kicad_mod").write_text("\n  ".join(lines) + "\n)\n")


def connectors():
    # Integral solder/pogo fingers. No paste, purchased parts or locating holes.
    for ref, count, pitch, width, height in [
        ("J1", 4, 1.8, 1.0, 1.7),
        ("J2", 2, 3.0, 2, 2.6),
        ("J3", 9, 1.6, 0.85, 1.30),
    ]:
        items = [
            pad(i + 1, (i - (count - 1) / 2) * pitch, 0, width, height, layers=METAL)
            for i in range(count)
        ]
        w = (count - 1) * pitch + width + 0.4
        data = [
            f'(footprint "{ref}" (version 20241229) (generator "logger_footprints")',
            '(layer "F.Cu") (attr smd exclude_from_pos_files exclude_from_bom)',
            rect(0, 0, w, height + 0.4, "F.CrtYd"),
            *items,
            ")",
        ]
        (OUT / (ref + ".kicad_mod")).write_text(chr(10).join(data) + chr(10))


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


if __name__ == "__main__":
    connectors()
    module()
    sensors()
    power()
