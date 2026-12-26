"""CPL, rear stiffener artwork and dimensioned assembly drawings, in mm."""

import csv
from collections import defaultdict
from math import cos, radians, sin
from pathlib import Path

from fit import Board, section
from placement import positions
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas
from shapely.geometry import box

if not __debug__:
    raise SystemExit("Run with Python assertions enabled (remove -O or PYTHONOPTIMIZE)")

fab = Path("fab")
with open("fab/BOM.csv") as src:
    lookup = {
        r: (row["LCSC Part #"], row["Manufacturer Part Number"])
        for row in csv.DictReader(src)
        for r in row["Designator"].split(",")
    }
with open("build/pos.csv") as src, (fab / "CPL.csv").open("w", newline="") as dst:
    writer = csv.writer(dst, lineterminator="\n")
    writer.writerow(
        [
            "Designator",
            "Mid X",
            "Mid Y",
            "Layer",
            "Rotation",
            "LCSC Part #",
            "Manufacturer Part Number",
        ]
    )
    for row in csv.DictReader(src):
        ref = row["Ref"]
        assert row["Side"] == "top"
        x, y = float(row["PosX"]), float(row["PosY"])
        writer.writerow(
            [
                ref,
                f"{x:.4f}",
                f"{y:.4f}",
                "Top",
                int(float(row["Rot"])) % 360,
                *lookup[ref],
            ]
        )


def rounded(x, y, u, v, r):
    return box(x + r, y + r, u - r, v - r).buffer(r)


# Top view, origin at upper left. Convert once to lower left for the plot.
plates = [rounded(0.30, 0.30, 18, 40.7, 1.2), rounded(26.5, 0.30, 42.7, 34.35, 0.85)]
pads = defaultdict(list)
for line in open("build/pads"):
    key, net, *dims = line.split()
    ref, pin = key.split(".")
    x, y, w, h, bottom = map(float, dims)
    pads[ref].append((pin, x, y, w, h))
with (fab / "velocity-flex-v2-B_FR4_0.40.gbr").open("w") as out:
    print(
        "G04 REV 4 BACK FR4 STIFFENERS 0.40mm TOP VIEW - DARK IS MATERIAL*\n%FSLAX46Y46*%\n%MOMM*%\n%ADD10C,0.050000*%\nD10*\nG01*",
        file=out,
    )
    for polarity, polygons in [("D", plates)]:
        print(f"%LP{polarity}*%", file=out)
        for p in polygons:
            print("G36*", file=out)
            for i, (x, y) in enumerate(p.exterior.coords):
                print(
                    f"X{round(x * 1e6)}Y{round((41 - y) * 1e6)}D0{1 if i else 2}*",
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
    return 60.5 + x * 13


def py(y):
    return 772 - y * 13


def polygon(p, color, stroke=ink):
    q = c.beginPath()
    for i, (x, y) in enumerate(p.exterior.coords):
        (q.lineTo if i else q.moveTo)(px(x), py(y))
    q.close()
    c.setLineWidth(0.6)
    c.setStrokeColor(HexColor(stroke))
    c.setFillColor(HexColor(color))
    c.drawPath(q, fill=1, stroke=1)


def item(x, top, title, *lines):
    text(x, top, title, 11, blue, True)
    for i, line in enumerate(lines):
        text(x, top - 16 - i * 13, line, 9.5)


for page, title in enumerate(("Reinforcement and forming", "Component placement"), 1):
    text(
        42, 838, "JRLS.SPACE    /    VELOCITY FLEX 2350    /    REV 04", 10, blue, True
    )
    text(636, 838, f"{page}   /   3", 10, blue, True, True)
    text(42, 800, title, 21, ink, True)
    text(420, 801, "43 x 41 mm    /    TOP VIEW    /    SCALE 4.59 : 1", 9, ink, True)
    polygon(rounded(0, 0, 43, 41, 1.5), amber)
    polygon(box(18, 0, 26.5, 41), "#fae5a3", "#b39341")
    polygon(
        box(26.5, 34.45, 43, 41).intersection(rounded(0, 0, 43, 41, 1.5)),
        "#f9d5c9",
        "#e1aa93",
    )
    for plate in plates:
        polygon(plate, "#e4f3ef", blue)
    c.setDash(3, 3)
    c.setStrokeColor(HexColor("#ac8538"))
    c.line(px(22.25), py(0), px(22.25), py(41))
    c.setDash()
    c.saveState()
    c.translate(px(21.3), py(20.5))
    c.rotate(90)
    text(0, 0, "8.50 mm    /    FORM ONCE    /    INSIDE R 3 MIN", 10, ink, True, True)
    c.restoreState()
    if page == 1:
        for x, y, lab, dim in [
            (9.15, 19, "ST1", "17.70 x 40.40    R1.20"),
            (34.6, 16, "ST2", "16.20 x 34.05    R0.85"),
        ]:
            text(px(x), py(y), lab, 19, blue, True, True)
            text(px(x), py(y) - 22, dim, 11, ink, True, True)
            text(px(x), py(y) - 39, "FR4   /   0.40 mm rear", 10, ink, False, True)
        text(
            px(34.55), py(37.65), "ANTENNA    /    NO HOST COPPER", 10, red, True, True
        )
        item(
            42,
            207,
            "Stiffeners from top left, X right and Y down",
            "ST1   X 0.30 to 18.00      Y 0.30 to 40.70",
            "ST2   X 26.50 to 42.70    Y 0.30 to 34.35",
            "Apply dark regions to back without mirroring artwork.",
            "No stiffener under antenna. Outline corners R1.50.",
        )
        item(
            350,
            207,
            "Layer build",
            "Two layers of 18 um Cu on a 25 um PI core.",
            "Both faces use 12.5 um yellow PI and 15 um adhesive.",
            "Nominal 0.12 mm flex. ENIG 1U, white top legend.",
            "Review grouped openings and fully covered vias.",
        )
        item(
            42,
            112,
            "Forming limits",
            "X 18.00 to 26.50 is the unsupported strip.",
            "Keep the parts facing inward and both islands flat.",
            "Qualify the R3 bend and edge transitions on a coupon.",
            "Keep the antenna tail flat and free from metal.",
        )
        item(
            350,
            112,
            "Fabrication checks",
            "Confirm the 0.20 mm drill and 0.45 mm via land.",
            "Check ST2 registration against the last radio lands.",
            "Provide electrical test. No slots or component holes.",
            "See docs/fit.md before forming. Do not scale prints.",
        )
    else:
        for ref, lands in pads.items():
            x, y, *angle = positions[ref]
            left = min(a - w / 2 for _, a, b, w, h in lands)
            right = max(a + w / 2 for _, a, b, w, h in lands)
            top = min(b - h / 2 for _, a, b, w, h in lands)
            low = max(b + h / 2 for _, a, b, w, h in lands)
            if ref == "U4":
                text(px(34.1), py(37.4), "ANTENNA", 10, red, True, True)
                low = 34.15
                y = 29.5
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
            font = 6.1 if ref.startswith(("R", "C", "LED", "D")) else 8
            text(px(x), py(y) - font * 0.32, ref, font, ink, True, True)
            if not ref.startswith(("R", "C")):
                for pin, a, b, w, h in lands:
                    if pin in ("1", "A1"):
                        c.setFillColor(HexColor(red))
                        c.circle(px(a), py(b), 1.65, fill=1, stroke=0)
        item(
            42,
            207,
            "J1 and J2    /    Left to right",
            "J1   GND, USB D+, USB D-, VBUS sense only.",
            "J2   Protected 1S positive, ground. Check polarity.",
            "Q1 guards against reversal. Switch and charge off-board.",
            "L1 dot on the left at 1V1. LED cathodes face down.",
        )
        item(
            350,
            207,
            "J3    /    Custom service pads, 1.60 mm pitch",
            "1   VTREF sense        2   UART TX      3   UART RX",
            "4   SWCLK                 5   SWDIO          6   BOOT",
            "7   GND                      8   RUN               9   GPIO25",
            "UART direction is from the processor.",
        )
        item(
            42,
            112,
            "Assembly",
            "Red dots mark pin 1. D1/D3 bands left, D2 right.",
            "0.10 mm top stencil, flat carrier, single reflow.",
            "Check underside joints by X-ray. Keep U6 port clear.",
            "J1, J2 and J3 are integral pads without paste.",
        )
        item(
            350,
            112,
            "Coordinates",
            "CPL origin is the lower left. X right, Y up, units mm.",
            "Positive rotation is CCW from the library footprint.",
            "Use the copper plots for exact pad shapes.",
            "Install and secure the harness separately.",
        )
    c.showPage()

# Use the same section and circle centres as the independent fit report.
text(42, 838, "JRLS.SPACE    /    VELOCITY FLEX 2350    /    REV 04", 10, blue, True)
text(636, 838, "3   /   3", 10, blue, True, True)
text(42, 800, "Two static installation options", 21, ink, True)
text(
    42,
    775,
    "Looking along the 41 mm axis. Parts face inward. Each drawing uses its own scale.",
    11,
)
board = Board()
for tube, bore, inner, lead, y in (
    ("BT-50", 24.8, 3, 0.5, 595),
    ("BT-60", 41.6, 8, 1, 270),
):
    turn, centre, radius, gap, _ = section(board, inner, lead)
    half = radians(turn) / 2
    c.setStrokeColor(HexColor(ink))
    c.setLineWidth(1.1)
    c.circle(188, y, 141, stroke=1, fill=0)

    def path(points, fill):
        g = c.beginPath()
        for j, p in enumerate(points):
            d = (p - centre) * 282 / bore
            (g.moveTo if j == 0 else g.lineTo)(188 + d.real, y + d.imag)
        g.close()
        c.setFillColor(HexColor(fill))
        c.drawPath(g, stroke=0, fill=1)

    angles = [(j / 64 - 1) * half for j in range(129)]
    path(
        [
            complex(sin(a), cos(a)) * r
            for r, seq in [(inner, angles), (inner + board.flex, angles[::-1])]
            for a in seq
        ],
        "#c47d07",
    )
    for side, width in [(-1, board.processor), (1, board.radio)]:
        n = complex(side * sin(half), cos(half))
        t = complex(side * cos(half), -sin(half))
        for start, r, h, color in [
            (0, inner, board.flex, "#c47d07"),
            (lead, inner + board.flex, board.backing, ink),
            (lead, inner - board.parts, board.parts, "#78c5b6"),
        ]:
            path(
                [
                    n * offset + t * s
                    for s, offset in [
                        (start, r),
                        (lead + width, r),
                        (lead + width, r + h),
                        (start, r + h),
                    ]
                ],
                color,
            )
    text(365, y + 89, f"{tube}    /    {bore:.1f} mm bore", 15, ink, True)
    item(
        365,
        y + 56,
        "Bend geometry",
        f"Inside radius {inner:.2f} mm, turn {turn:.2f} degrees.",
        f"Leave {lead:.2f} mm flat at each end of the strip.",
    )
    item(
        365,
        y - 12,
        "Nominal clearance",
        f"Radial margin {bore / 2 - radius:.3f} mm at best centring.",
        f"Opposing component gap {gap:.3f} mm.",
        "Check actual bore, wiring, adhesive and height.",
        "Keep the antenna and the supported flats straight.",
    )
for xx, lab, color in [
    (42, "Parts envelope, 2.80 mm", "#78c5b6"),
    (250, "Flex, 0.12 mm", "#c47d07"),
    (412, "Rear FR4, 0.40 mm", ink),
]:
    c.setFillColor(HexColor(color))
    c.rect(xx, 91, 14, 9, fill=1, stroke=0)
    text(xx + 22, 92, lab, 10, ink, True)
text(
    42,
    60,
    "Allow for springback. Validate the bend and both transitions with the fabricator before forming.",
    10,
    red,
    True,
)
text(
    42,
    41,
    "These are geometric estimates for an unobstructed bore. Battery, retention hardware and leads are outside the model.",
    10,
)
c.showPage()
c.save()
