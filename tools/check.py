"""Audit generated KiCad, CAM and purchasing data before creating the ZIP."""

import csv
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal
from math import hypot
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import pcbnew as k
from shapely import LineString, Point, Polygon, STRtree, union_all, box

assert __debug__, "Run with assertions enabled"
name = "velocity-flex-v2"
fab = Path("fab")
plots = Path("build/plots")
report = []


def read_csv(part):
    with (fab / part).open() as stream:
        return list(csv.DictReader(stream))


parts = json.loads(Path("design.json").read_text())
pins = {r + "." + p: n for r, part in parts.items() for p, n in part["pins"].items()}
nets = Counter(pins.values())
assert len(parts) == 105 and len(pins) == 415 and nets.pop(None) == 35
assert len(nets) == 73 and min(nets.values()) >= 2
assert Counter(parts["U4"]["pins"].values())["GND"] == 22
assert parts["L1"]["pins"] == {"1": "1V1", "2": "VREG_LX"}
assert parts["J2"]["pins"] == {"1": "VBAT", "2": "GND"}
assert parts["U2"]["pins"]["3"] == "BB_FB" and nets["BB_FB"] == 3
report.append(
    "105 components | 415 logical terminals | 73 named nets | 35 separate NCs"
)
board = k.LoadBoard(str(Path(name + ".kicad_pcb").resolve()))
boundary = box(2, 2, 41, 78).buffer(2)
edge = 43
actual = {}
for part in board.GetFootprints():
    ref = part.GetReference()
    for pad in part.Pads():
        if not pad.GetNumber():
            continue
        key = ref + "." + pad.GetNumber()
        net = pad.GetNetname()
        assert net == pins[key] or (
            pins[key] is None and net.startswith("unconnected-")
        ), key
        actual[key] = pins[key]
    courtyard = part.GetCourtyard(k.F_CrtYd)
    assert courtyard.OutlineCount() == 1, ref
    rect = courtyard.BBox()
    bounds = box(
        rect.GetLeft() / 1e6 - 100,
        rect.GetTop() / 1e6 - 50,
        rect.GetRight() / 1e6 - 100,
        rect.GetBottom() / 1e6 - 50,
    )
    assert boundary.contains(bounds) and not bounds.intersects(box(0, 48, 43, 60)), ref
    edge = min(edge, boundary.exterior.distance(bounds))
assert actual == pins and edge >= 0.50
report.append(
    f"All numbered PCB pads match design.json | minimum courtyard box to outline = {edge:.3f} mm"
)
bom = read_csv("BOM.csv")
cpl = read_csv("CPL.csv")
priced = read_csv("priced.csv")
wanted = set(parts) - {"RT1"}
placements = Counter(row["Designator"] for row in cpl)
assert placements == Counter({r: 1 for r in wanted})
assert placements == Counter(r for row in bom for r in row["Designator"].split(","))
assert all(
    row["Layer"] == "Top"
    and 0 < float(row["Mid X"]) < 43
    and 0 < float(row["Mid Y"]) < 80
    for row in cpl
)
assert Counter(r for row in priced for r in row["Designator"].split(",")) == Counter(
    list(parts)
)
assert all(int(row["JLC stock"]) >= 5 * int(row["Qty"]) for row in priced)
assert {row["LCSC Part #"] for row in bom} == {
    row["JLCPCB Part #"] for row in priced if row["Designator"] != "RT1"
}
report.append(
    f"{len(bom)} assembly lines | {len(cpl)} top placements + RT1 manual | snapshot stock covers 5 before attrition"
)
for col in ("Line USD 1 board", "Line USD 5 boards"):
    report.append(
        f"{col} total including RT1 = {sum(Decimal(r[col]) for r in priced):.4f}"
    )


def regions(path):
    text = path.read_text()
    assert "%FSLAX46Y46*%" in text and "%MOMM*%" in text and "D03*" not in text
    return [
        Polygon(
            [
                (int(x) * 1e-6, 80 - int(y) * 1e-6)
                for x, y in re.findall(r"X(\d+)Y(\d+)", c.split("G37")[0])
            ]
        ).buffer(0)
        for c in text.split("G36*")[1:]
    ]


pads = []
physical = {}
for line in open("build/pads"):
    r, n, x, y, w, h, back = line.split()
    x, y, w, h = map(float, (x, y, w, h))
    if not r.endswith("._"):
        assert n == (pins[r] or "-"), r
        physical[r] = pins[r]
    assert y + h / 2 <= 48 or y - h / 2 >= 60
    assert y + h / 2 <= 73.4
    pads.append((r, n, Point(x, y), int(back)))
assert physical == pins
assert sum(r == "U4.49" for r, *_ in pads) == 9

length = defaultdict(float)
vias = Counter()
bend = Counter()
copper = []
for line in [*open("build/finished"), *open("build/fixed")]:
    net, z, *dims = line.split()
    x, y, u, v, w = map(float, dims)
    assert net in nets and w >= 0.1 and max(y, v) + w / 2 <= 73.4
    if z == "2":
        assert w in (0.45, 0.60)
        assert y + w / 2 <= 48 or y - w / 2 >= 60
        vias[w] += 1
        g = Point(x, y)
    else:
        g = LineString([(x, y), (u, v)])
        if min(y, v) < 60 and max(y, v) > 48:
            assert x == u and min(y, v) <= 48 and max(y, v) >= 60
            bend[net] += 1
    length[net] += 0.068 if z == "2" else g.length
    copper.append((net, z, g, w / 2))
assert bend == Counter(
    {"3V3": 1, "GND": 4, "WIFI_CTL": 1, "WIFI_BOOT_N": 1, "WIFI_RX": 1, "WIFI_TX": 1}
)
report.append(
    "Bend crossings = 1 supply, 4 returns and 4 signals plus rear hatch. No pads or vias in transition strips."
)
report.append(
    f"Vias = {vias[0.45]} x 0.20/0.45 and {vias[0.6]} x 0.30/0.60 mm drill/land"
)
for side, extension in enumerate(["gts", "gbs"]):
    masks = regions(next(plots.glob("*." + extension)))
    web = min(a.distance(b) for i, a in enumerate(masks) for b in masks[:i])
    assert web >= 0.49999, web
    openings = union_all(masks)
    assert all(openings.contains(p) for r, n, p, back in pads if not side or back)
    intents = [
        {n for r, n, p, back in pads if (not side or back) and a.contains(p)}
        for a in masks
    ]
    tree = STRtree(masks)
    for net, z, g, radius in copper:
        if z == "2":
            assert openings.distance(g) >= radius - 0.00001, (net, g)
        if z == str(1 - side):
            continue
        for j in tree.query(g.buffer(radius + 0.16)):
            if net not in intents[j]:
                assert g.distance(masks[j]) - radius >= 0.1499, (
                    side,
                    net,
                    g,
                    g.distance(masks[j]) - radius,
                )
    report.append(
        f"{extension} | {len(masks)} windows | {web:.4f} mm minimum web | all pad centres open, no via rings exposed"
    )
report.append(
    "Track/via separation to windows containing no land of the same net >= 0.15 mm. Shared windows require DFM."
)
stiff = regions(fab / (name + "-B_FR4_0.60.gbr"))
assert len(stiff) == 8 and max(stiff[1].bounds[3], stiff[0].bounds[3]) < 73.4
assert all(any(cut.contains(p) for cut in stiff[2:]) for r, n, p, back in pads if back)
drill = (plots / (name + "-PTH.drl")).read_text()
npth = (plots / (name + "-NPTH.drl")).read_text()
assert drill.count("M15") == 4 and npth.count("M15") == 1
assert len(re.findall(r"^X", drill, re.M)) == sum(vias.values())
report.append(
    "4 plated slots + 2 non-plated locators | 2 rear stiffeners with 6 clearances"
)
# Route lengths measured at track endpoints, excluding resistor bodies.
# Subtract the opposite arm of the D- tee and the A6 to B6 portion of D+.
dp = length["USB_D+"] + length["USB_DP_MCU"]
dm = length["USB_D-"] + length["USB_DM_MCU"]
a = 0.45 + hypot(0.4, 0.4) + 0.068 + 2.25
b = 1.05 + 0.068 + 0.55 + hypot(0.35, 0.35)
for row, p, m in [("A", dp, dm - b), ("B", dp - 0.6 - hypot(0.5, 0.5) - 0.615, dm - a)]:
    assert abs(p - m) < 0.50
    report.append(
        f"USB row {row} | DP {p:.3f} mm | DM {m:.3f} mm | absolute difference {abs(p - m):.3f} mm"
    )
for net in sorted(n for n in length if n.startswith("QSPI")):
    assert length[net] < 15
    report.append(
        f"{net} total routed copper including branches = {length[net]:.3f} mm"
    )
spec = json.loads((plots / (name + "-job.gbrjob")).read_text())
assert (
    spec["GeneralSpecs"]["LayerNumber"] == 2
    and spec["GeneralSpecs"]["BoardThickness"] == 0.186
)
files = [plots / entry["Path"] for entry in spec["FilesAttributes"]] + [
    plots / (name + "-" + kind + ".drl") for kind in ("PTH", "NPTH")
]
assert len(set(files)) == 9 and all(
    p.read_text().strip().endswith("M30" if p.suffix == ".drl" else "M02*")
    for p in files
)
archive = fab / (name + "-gerbers.zip")
with ZipFile(archive, "w", ZIP_DEFLATED) as out:
    for p in files:
        out.write(p, p.name)
with ZipFile(archive) as src:
    assert src.testzip() is None
report.append(
    "Gerber and drill archive passed ZIP integrity check. Apply separate stiffener artwork."
)
result = "\n".join(report) + "\n"
Path("reports/export.txt").write_text(result)
print(result, end="")
