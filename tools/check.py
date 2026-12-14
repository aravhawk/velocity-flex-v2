"""Audit generated KiCad, CAM and purchasing data before creating the ZIP."""

import csv
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew as k
from shapely import LineString, Point, Polygon, STRtree, box, union_all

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
assert len(parts) == 80 and len(pins) == 328 and nets.pop(None) == 36
assert len(nets) == 57 and min(nets.values()) >= 2
assert Counter(parts["U4"]["pins"].values())["GND"] == 22
assert parts["L1"]["pins"] == {"1": "1V1", "2": "VREG_LX"}
assert parts["J2"]["pins"] == {"1": "VBAT", "2": "GND"}
assert parts["U2"]["pins"]["3"] == "3V3" and parts["U2"]["mpn"] == "TPS63021DSJT"
report.append("80 footprints | 328 logical terminals | 57 named nets | 36 separate NCs")
board = k.LoadBoard(str(Path(name + ".kicad_pcb").resolve()))
boundary = box(1.5, 1.5, 41.5, 39.5).buffer(1.5)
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
    assert boundary.contains(bounds) and not bounds.intersects(box(18, 0, 26.5, 41)), (
        ref
    )
    edge = min(edge, boundary.exterior.distance(bounds))
assert actual == pins and edge >= 0.50, edge
report.append(
    f"All numbered PCB pads match design.json | minimum courtyard box to outline = {edge:.3f} mm"
)
bom = read_csv("BOM.csv")
cpl = read_csv("CPL.csv")
priced = read_csv("priced.csv")
wanted = set(parts) - {"J1", "J2", "J3"}
for row in cpl:
    fp = board.FindFootprintByReference(row["Designator"])
    pos = fp.GetPosition()
    assert abs(pos.x / 1e6 - 100 - float(row["Mid X"])) < 0.0001
    assert abs(91 - pos.y / 1e6 - float(row["Mid Y"])) < 0.0001
    assert fp.GetOrientationDegrees() % 360 == float(row["Rotation"])
placements = Counter(row["Designator"] for row in cpl)
assert placements == Counter({r: 1 for r in wanted})
assert placements == Counter(r for row in bom for r in row["Designator"].split(","))
assert all(
    row["Layer"] == "Top"
    and 0 < float(row["Mid X"]) < 43
    and 0 < float(row["Mid Y"]) < 41
    for row in cpl
)
assert Counter(r for row in priced for r in row["Designator"].split(",")) == Counter(
    list(wanted)
)
assert all(int(row["Stock snapshot"]) >= 5 * int(row["Qty"]) for row in priced)
for group in priced:
    refs = group["Designator"].split(",")
    assert len(refs) == int(group["Qty"]) == int(group["Qty 5 boards"]) // 5
    for ref in refs:
        placement = next(r for r in cpl if r["Designator"] == ref)
        assert (
            parts[ref]["mpn"]
            == group["Manufacturer Part Number"]
            == placement["Manufacturer Part Number"]
        )
        assert placement["DigiKey Part Number"] == group["DigiKey Part Number"]
    assert any(all(group[k] == v for k, v in row.items()) for row in bom)
report.append(
    f"{len(bom)} DigiKey lines | {len(cpl)} top placements | indexed stock covers 5 before attrition, live stock unverified"
)
for col in ("Line USD 1 board", "Line USD 5 boards"):
    report.append(f"{col} total = {sum(Decimal(r[col]) for r in priced):.4f}")


def regions(path):
    text = path.read_text()
    assert "%FSLAX46Y46*%" in text and "%MOMM*%" in text and "D03*" not in text
    return [
        Polygon(
            [
                (int(x) * 1e-6, 41 - int(y) * 1e-6)
                for x, y in re.findall(r"X(\d+)Y(\d+)", c.split("G37")[0])
            ]
        ).buffer(0)
        for c in text.split("G36*")[1:]
    ]


pads = []
lands = []
physical = {}
for line in open("build/pads"):
    r, n, x, y, w, h, back = line.split()
    x, y, w, h = map(float, (x, y, w, h))
    if not r.endswith("._"):
        assert n == (pins[r] or "-"), r
        physical[r] = pins[r]
    assert x + w / 2 <= 18 or x - w / 2 >= 26.5
    assert x < 18 or y + h / 2 <= 34.45
    pads.append((r, n, Point(x, y), int(back)))
    lands.append(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
assert physical == pins
assert sum(r == "U4.49" for r, *_ in pads) == 9

length = defaultdict(float)
vias = Counter()
bend = Counter()
copper = []
for line in [*open("build/finished"), *open("build/fixed")]:
    net, z, *dims = line.split()
    x, y, u, v, w = map(float, dims)
    assert net in nets and w >= 0.1
    assert max(x, u) < 26.5 or max(y, v) + w / 2 <= 34.45
    if z == "2":
        assert w in (0.45, 0.60)
        assert x + w / 2 <= 18 or x - w / 2 >= 26.5
        vias[w] += 1
        g = Point(x, y)
    else:
        g = LineString([(x, y), (u, v)])
        if max(x, u) + w / 2 > 18 and min(x, u) - w / 2 < 26.5:
            assert z == "0"
            if x == 19 and u == 25.5:
                assert abs(v - y - 0.4) < 1e-6
                bend[net] += 1
            else:
                assert y == v and (u == 19 or x == 25.5)
    length[net] += 0.068 if z == "2" else g.length
    copper.append((net, z, g, w / 2))
assert bend == Counter(
    {
        "3V3": 1,
        "GND": 6,
        "SENSE_EN": 1,
        "VBAT_SENSE": 1,
        "WIFI_CTL": 1,
        "WIFI_BOOT_N": 1,
        "WIFI_RX": 1,
        "WIFI_TX": 1,
    }
)
arcs = [t for t in board.GetTracks() if t.GetClass() == "PCB_ARC"]
assert len(arcs) == 26 and all(t.GetLayer() == k.F_Cu for t in arcs)
assert Counter(t.GetNetname() for t in arcs) == bend + bend
tears = 0
for obj in [*board.Zones(), *board.GetDrawings()]:
    if obj.GetLayer() not in (k.F_Cu, k.B_Cu) or (
        obj.GetClass() == "ZONE" and obj.GetIsRuleArea()
    ):
        continue
    bounds = obj.GetBoundingBox()
    assert bounds.GetRight() <= 118e6 or bounds.GetLeft() >= 126.5e6
    if obj.GetClass() == "PCB_SHAPE":
        tears += 1
        poly = obj.GetPolyShape().Outline(0)
        points = [
            (poly.CPoint(j).x / 1e6 - 100, poly.CPoint(j).y / 1e6 - 50)
            for j in range(poly.PointCount())
        ]
        copper.append(
            (obj.GetNetname(), str(int(obj.GetLayer() == k.B_Cu)), Polygon(points), 0)
        )
assert tears > 0
report.append(
    f"Hinge = 13 F.Cu crossings (1 supply, 6 returns and 6 signals), {len(arcs)} tangent arcs. No pads, parts, vias or pours. {tears} tapered copper tabs outside hinge."
)
report.append(
    f"Vias = {vias[0.45]} x 0.20/0.45 and {vias[0.6]} x 0.30/0.60 mm drill/land"
)
for side, extension in enumerate(["gts", "gbs"]):
    masks = regions(next(plots.glob("*." + extension)))
    if side:
        assert not masks
        report.append("gbs | full rear coverlay with no openings")
        continue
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
    "Track/via/teardrop separation to windows containing no land of the same net >= 0.15 mm. Shared windows require DFM."
)
stiff = regions(fab / (name + "-B_FR4_0.40.gbr"))
assert [tuple(round(v, 4) for v in p.bounds) for p in stiff] == [
    (0.3, 0.3, 18, 40.7),
    (26.5, 0.3, 42.7, 34.35),
]
assert all(any(plate.contains(p) for plate in stiff) for p in lands)
margin = min(
    max(18 - g.bounds[2], g.bounds[0] - 26.5)
    for g in lands + [g.buffer(r) for _, z, g, r in copper if z == "2"]
)
assert margin >= 0.50, margin
report.append(f"Nearest pad or via edge to hinge = {margin:.3f} mm")
drill = (plots / (name + "-PTH.drl")).read_text()
npth = (plots / (name + "-NPTH.drl")).read_text()
assert "M15" not in drill and not re.search("^X", npth, re.M)
assert len(re.findall(r"^X", drill, re.M)) == sum(vias.values())
report.append(
    "Two rear 0.40 mm FR4 stiffeners | all pad envelopes supported | plated vias only"
)
dp = length["USB_D+"] + length["USB_DP_MCU"]
dm = length["USB_D-"] + length["USB_DM_MCU"]
assert abs(dp - dm) < 0.50
report.append(
    f"USB service pads to RP2350, excluding resistors | DP {dp:.3f} mm | DM {dm:.3f} mm | absolute difference {abs(dp - dm):.3f} mm"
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
    plots / (name + "-PTH.drl")
]
assert len(set(files)) == 8 and all(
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
