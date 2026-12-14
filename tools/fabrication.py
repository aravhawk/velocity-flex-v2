"""CPL, rear stiffener artwork and dimensioned assembly drawings, in mm."""

import csv
from pathlib import Path
from collections import defaultdict
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from shapely.geometry import box, Point, LineString
from placement import positions

fab = Path("fab")
with open("build/pos.csv") as src, (fab / "CPL.csv").open("w", newline="") as dst:
    writer = csv.writer(dst)
    writer.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for row in csv.DictReader(src):
        ref = row["Ref"]
        assert row["Side"] == "top" and ref != "RT1"
        x, y = float(row["PosX"]), float(row["PosY"])
        if ref == "J2":
            assert float(row["Rot"]) == 0
            y += 1.75  # pickup centre of housing
        writer.writerow(
            [ref, f"{x:.4f}", f"{y:.4f}", "Top", int(float(row["Rot"])) % 360]
        )


def rounded(x, y, u, v, r):
    return box(x + r, y + r, u - r, v - r).buffer(r)


# Top view, origin at upper left. Convert once to lower left for the plot.
plates = [rounded(0.5, 0.5, 42.5, 49, 1.5), rounded(0.5, 59, 42.5, 73.35, 0.8)]
reliefs = []
pads = defaultdict(list)
for line in open("build/pads"):
    key, net, *dims = line.split()
    ref, pin = key.split(".")
    x, y, w, h, bottom = map(float, dims)
    pads[ref].append((pin, x, y, w, h))
    if ref == "J1" and bottom:
        if pin == "_":
            reliefs.append(
                Point(x, y).buffer(0.46)
                if w == h
                else LineString([(x - 0.1, y), (x + 0.1, y)]).buffer(0.46)
            )
        else:
            reliefs.append(rounded(x - 0.875, y - 0.75, x + 0.875, y + 0.75, 0.20))
assert len(reliefs) == 6 and all(plates[0].contains(p) for p in reliefs)
with (fab / "velocity-flex-v2-B_FR4_0.60.gbr").open("w") as out:
    print(
        "G04 BACK FR4 STIFFENERS 0.60mm TOP VIEW - DARK IS MATERIAL*\n%FSLAX46Y46*%\n%MOMM*%\nG01*",
        file=out,
    )
    for polarity, polygons in [("D", plates), ("C", reliefs)]:
        print(f"%LP{polarity}*%", file=out)
        for p in polygons:
            print("G36*", file=out)
            for i, (x, y) in enumerate(p.exterior.coords):
                print(
                    f"X{round(x * 1e6)}Y{round((80 - y) * 1e6)}D0{1 if i else 2}*",
                    file=out,
                )
            print("G37*", file=out)
    print("M02*", file=out)

# Vector drawings. Use the same polygons for the drawing and the CAM file.
c = Canvas(str(fab / "assembly.pdf"), pagesize=(680, 880), invariant=1)
c.setTitle("Velocity Flex 2350 / Mechanical and assembly drawings")
ink, blue, red, amber = "#102e43", "#007970", "#b13921", "#fff0c8"


def text(x, y, s, sz=10, color=ink, bold=False, center=False):
    c.setFillColor(HexColor(color))
    c.setFont("Helvetica-Bold" if bold else "Helvetica", sz)
    (c.drawCentredString if center else c.drawString)(x, y, s)


def px(x):
    return 45 + x * 8.5


def py(y):
    return 759 - y * 8.5


def polygon(p, color, stroke=ink):
    q = c.beginPath()
    for i, (x, y) in enumerate(p.exterior.coords):
        (q.lineTo if i else q.moveTo)(px(x), py(y))
    q.close()
    c.setLineWidth(0.6)
    c.setStrokeColor(HexColor(stroke))
    c.setFillColor(HexColor(color))
    c.drawPath(q, fill=1, stroke=1)


def item(top, title, *lines):
    text(435, top, title, 11, blue, True)
    for i, s in enumerate(lines):
        text(435, top - 16 - 13 * i, s, 9)


for page in (1, 2):
    text(
        45, 836, "JRLS.SPACE    /    VELOCITY FLEX 2350    /    REV 02", 10, blue, True
    )
    text(
        45,
        800,
        "Reinforcement and bend limits" if page == 1 else "Top assembly and polarity",
        23,
        ink,
        True,
    )
    text(
        45,
        779,
        "Top view   /   All dimensions in mm   /   Diagram origin at upper left   /   Do not scale",
        10,
    )
    text(
        45,
        39,
        "PROTOTYPE     /     Supplier review and electrical verification required",
        10,
        red,
        True,
    )
    text(611, 39, f"0{page} / 02", 10)
    polygon(rounded(0, 0, 43, 80, 2), amber)
    polygon(box(0.1, 49, 42.9, 59), "#fff9e7", "#ddb36b")
    polygon(rounded(0.1, 73.4, 42.9, 79.9, 0.6), "#ffdfd5", "#df8665")
    c.setDash(5, 4)
    c.line(px(0), py(54), px(43), py(54))
    c.setDash()
    text(px(21.5), py(53), "STATIC BEND    /    R 5 MIN", 10, ink, True, True)
    if page == 1:
        text(
            px(21.5),
            py(78),
            "ANTENNA    /    NO HOST COPPER OR STIFFENER",
            9,
            red,
            True,
            True,
        )
    if page == 1:
        for p in plates:
            polygon(p, "#cce8e2", blue)
        for p in reliefs:
            polygon(p, "#ffffff", red)
        for y, s in [(23, "ST1     42.00 x 48.50"), (66, "ST2     42.00 x 14.35")]:
            text(px(21.5), py(y), s, 15, blue, True, True)
            text(px(21.5), py(y + 2.4), "REAR FR4    /    0.60", 10, blue, True, True)
        item(
            745,
            "01    Outline",
            "43.00 x 80.00 with R2 corners.",
            "X increases right and Y down here.",
            "CAM uses lower left, Y upward.",
            "View all layers through the top.",
        )
        item(
            655,
            "02    Rear FR4",
            "ST1 spans X 0.50 to 42.50,",
            "Y 0.50 to 49.00, R1.50.",
            "ST2 spans X 0.50 to 42.50,",
            "Y 59.00 to 73.35, R0.80.",
            "Use the separate B_FR4 Gerber.",
            "Dark fill denotes material.",
        )
        item(
            535,
            "03    J1 reliefs in ST1",
            "Four 1.75 x 1.50 openings, R0.20.",
            "Centres at X 14.05 and 18.85,",
            "Y 2.10 and 6.40. At Y 4.25,",
            "use a 0.92 round at X 12.70 and",
            "1.12 x 0.92 obround at X 20.20.",
            "Verify stake access after bonding.",
        )
        item(
            415,
            "04    Construction",
            "Yellow PI / white top legend / ENIG.",
            "18 um Cu on each side of 50 um PI.",
            "Coverlay 25 um PI + 25 um adhesive",
            "on both sides. Nominal flex 0.19.",
            "Allow for bond thickness at J1.",
        )
        item(
            305,
            "05    Form once and secure",
            "Axis at Y 54. Bend only at Y 50 to 58.",
            "No lands or holes from Y 48 to 60.",
            "Keep both islands flat and supported.",
            "Avoid creasing the antenna tail.",
        )
        item(
            206,
            "06    Assembly review",
            "Confirm grouped coverlay, tented vias,",
            "USB slot plating, reinforcement and",
            "fixture. Check the ST2 edge beside",
            "the last module lands. No metal or",
            "shield film at the antenna.",
        )
    else:
        for ref, lands in pads.items():
            x, y, *angle = positions[ref]
            if ref == "J2":
                y -= 1.75
            left = min(a - w / 2 for _, a, b, w, h in lands)
            right = max(a + w / 2 for _, a, b, w, h in lands)
            top = min(b - h / 2 for _, a, b, w, h in lands)
            low = max(b + h / 2 for _, a, b, w, h in lands)
            if ref == "U4":
                low = 78.8
                text(px(7), py(77), "RF CLEAR", 9, red, True, True)
            if ref == "BZ1":
                top, low = 34.5, 46.5
            polygon(
                box(left - 0.06, top - 0.06, right + 0.06, low + 0.06),
                "#ffffff",
                "#70a9a4",
            )
            for pin, a, b, w, h in lands:
                polygon(
                    box(a - w / 2, b - h / 2, a + w / 2, b + h / 2),
                    "#c8dfdf",
                    "#a3c2c3",
                )
            font = 6 if ref.startswith(("R", "C", "LED")) else 8
            text(px(x), py(y) - font * 0.32, ref, font, ink, True, True)
            if not ref.startswith(("R", "C")) or ref == "RT1":
                for pin, a, b, w, h in lands:
                    if pin in ("1", "A1"):
                        c.setFillColor(HexColor(red))
                        c.circle(px(a), py(b), 1.65, fill=1, stroke=0)
        item(
            744,
            "01    Read the marks",
            "Red dot marks pad 1 or A1.",
            "Pad boxes are schematic envelopes.",
            "Use paste and copper artwork for fab.",
            "Match each library rotation before SMT.",
        )
        item(
            646,
            "02    USB and battery",
            "J1 A1 upper left. Ground all shell tabs.",
            "J2 pin 1 positive, pin 2 ground.",
            "Check polarity with a meter.",
            "No reverse-polarity protection.",
            "RT1 is wired by hand to the pack.",
            "Left pad TS, right pad ground.",
        )
        item(
            525,
            "03    Winding and LEDs",
            "L1 dot faces left, toward 1V1.",
            "L1 right pad connects to VREG_LX.",
            "LED cathodes on right beside bars.",
            "BOOT and RUN close to ground.",
        )
        item(
            425,
            "04    J3 custom debug",
            "1 VTREF sense     2 SWDIO",
            "3 GND                    4 SWCLK",
            "5 GND                    6 DBG_TX",
            "7 DBG_RX              8 GPIO25",
            "9 GND                  10 RUN",
            "Use a dedicated 3.3 V probe cable.",
        )
        item(
            305,
            "05    Assembly care",
            "Leave BMP581 port and piezo clear.",
            "Check U1 lot for A4 silicon.",
            "Inspect hidden pads by X-ray.",
            "Verify SW3 direction against markings.",
        )
        item(
            201,
            "06    Radio",
            "Antenna toward the bottom edge.",
            "Keep the aperture clear of metal,",
            "battery and harness. Verify installed",
            "range before use.",
        )
    c.showPage()
c.save()
