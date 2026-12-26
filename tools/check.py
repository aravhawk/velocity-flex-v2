"""Audit generated KiCad, CAM and purchasing data before creating the ZIP."""

import csv
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal
from math import cos, hypot, radians, sin
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew as k
from shapely import LineString, Point, Polygon, STRtree, box, union_all
from fit import Board

if not __debug__:
    raise SystemExit("Run with Python assertions enabled (remove -O or PYTHONOPTIMIZE)")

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
assert len(parts) == 85 and len(pins) == 335 and nets.pop(None) == 36
assert len(nets) == 59 and min(nets.values()) >= 2
assert Counter(parts["U4"]["pins"].values())["GND"] == 22
assert parts["L1"]["pins"] == {"1": "1V1", "2": "VREG_LX"}
assert parts["J2"]["pins"] == {"1": "CELL_P", "2": "GND"}
assert parts["U2"]["pins"]["3"] == "3V3" and parts["U2"]["mpn"] == "TPS63021DSJT"
# Pin order from the package drawings, independent of schematic generation.
for ref, order in {
    "Q1": "GND VBAT CELL_P",
    "Q2": "VBUS_GATE GND VBUS_N",
    "R41": "VBUS VBUS_GATE",
    "R46": "VBUS_GATE GND",
    "D1": "USB_D+ GND",
    "D2": "USB_D- GND",
    "D3": "VBUS GND",
    "J1": "GND USB_D+ USB_D- VBUS",
    "J3": "3V3 DBG_TX DBG_RX SWCLK SWDIO USB_BOOT GND RUN GPIO25",
    "U2": "VINA GND 3V3 3V3 3V3 BB_L2 BB_L2 BB_L1 BB_L1 VBAT VBAT VBAT GND - GND",
    "U3": "QSPI_SS QSPI_SD1 QSPI_SD2 GND QSPI_SD0 QSPI_SCLK QSPI_SD3 3V3",
    "U5": "IMU_MISO GND GND IMU_INT 3V3 GND GND 3V3 - - - IMU_CS_N IMU_SCK IMU_MOSI",
    "U6": "3V3 SCL GND SDA GND 3V3 BARO_INT GND GND 3V3",
    "U8": "SENSE_SW VBAT GND SENSE_EN VBAT",
    "Y1": "XIN GND XTAL_OUT GND",
    "R37": "SENSE_SW VBAT_SENSE",
    "R38": "VBAT_SENSE GND",
    "R39": "VBAT_SENSE GND",
    "C38": "VBAT_SENSE GND",
    "C34": "VINA GND",
    "R40": "SENSE_EN GND",
    "R7": "USB_D+ USB_DP_MCU",
    "R8": "USB_D- USB_DM_MCU",
}.items():
    assert parts[ref]["pins"] == {
        str(i): None if n == "-" else n for i, n in enumerate(order.split(), 1)
    }, ref
for ref, value in {
    "R7": "27",
    "R8": "27",
    "R37": "2.2k",
    "R38": "2.2k",
    "R39": "2.2k",
    "R40": "10k",
    "R41": "1k",
    "R46": "100k",
    "C40": "4.7u",
    "C38": "100n",
    "C34": "100n",
    "Q1": "AO3401A",
}.items():
    assert parts[ref]["value"] == value, ref
for ref, critical in {
    "U4": {
        3: "3V3",
        5: "WIFI_IO2",
        8: "WIFI_EN",
        22: "WIFI_IO8",
        23: "WIFI_BOOT_N",
        30: "WIFI_RX",
        31: "WIFI_TX",
        49: "GND",
    },
    "U1": {
        17: "SENSE_EN",
        18: "WIFI_BOOT_N",
        19: "WIFI_CTL",
        27: "WIFI_RX",
        28: "WIFI_TX",
        40: "VBAT_SENSE",
        47: "GND",
        48: "VREG_LX",
        50: "1V1",
        51: "USB_DM_MCU",
        52: "USB_DP_MCU",
        60: "QSPI_SS",
        61: "GND",
    },
}.items():
    for pin, net in critical.items():
        assert pins[f"{ref}.{pin}"] == net, (ref, pin)
report.append("85 footprints | 335 logical terminals | 59 named nets | 36 separate NCs")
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
# Offsets from the unrotated body centre to pin 1, top view, positive Y down.
pin1 = {
    "U1": (-3.45, -2.8),
    "U2": (-1.4, -1.5),
    "U3": (-3.5875, -1.905),
    "U4": (-5.9, -1.3),
    "U5": (-1.1625, -0.75),
    "U6": (0.25, -0.7625),
    "U8": (-1.1375, -0.95),
    "D1": (-0.7, 0),
    "D2": (-0.7, 0),
    "D3": (-0.85, 0),
    "Y1": (-1.1, 0.85),
    "Q1": (-0.9875, -0.95),
    "Q2": (-0.9875, -0.95),
    "L1": (-0.7, 0),
    **{f"LED{i}": (-0.9375, 0) for i in range(1, 5)},
}
expected_paste: Counter[tuple[str, int, int]] = Counter()
for row in cpl:
    ref = row["Designator"]
    fp = board.FindFootprintByReference(ref)
    pos = fp.GetPosition()
    assert abs(pos.x / 1e6 - 100 - float(row["Mid X"])) < 0.0001
    assert abs(91 - pos.y / 1e6 - float(row["Mid Y"])) < 0.0001
    assert fp.GetOrientationDegrees() % 360 == float(row["Rotation"])
    if ref in pin1:
        a = radians(float(row["Rotation"]))
        x, y = pin1[ref]
        p = fp.FindPadByNumber("1").GetPosition()
        assert abs((p.x - pos.x) * 1e-6 - (x * cos(a) + y * sin(a))) < 1e-5, ref
        assert abs((p.y - pos.y) * 1e-6 - (y * cos(a) - x * sin(a))) < 1e-5, ref
    for pad in fp.Pads():
        if pad.IsOnLayer(k.F_Paste):
            p = pad.GetPosition()
            expected_paste[ref, p.x - 100000000, 91000000 - p.y] += 1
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
for group in priced:
    refs = group["Designator"].split(",")
    assert len(refs) == int(group["Qty"])
    assert int(group["Qty 5 boards"]) == 5 * len(refs)
    buy = int(group["Buy"])
    assert (
        max(int(group["Minimum"]), 5 * len(refs)) <= buy <= int(group["Stock snapshot"])
    )
    assert int(group["Minimum"]) > 0 and int(group["Multiple"]) > 0
    assert buy % int(group["Multiple"]) == 0
    unit = Decimal(group["Unit USD"])
    assert unit.is_finite() and unit >= 0
    assert Decimal(group["Line USD 5 boards"]) == buy * unit
    for ref in refs:
        placement = next(r for r in cpl if r["Designator"] == ref)
        assert (
            parts[ref]["mpn"]
            == group["Manufacturer Part Number"]
            == placement["Manufacturer Part Number"]
        )
        assert placement["LCSC Part #"] == group["LCSC Part #"]
    assert any(all(group[k] == v for k, v in row.items()) for row in bom)
report.append(
    f"{len(bom)} LCSC lines | {len(cpl)} top placements | stock snapshot covers five including order multiples, verify U1 A4 lot"
)
total = sum(Decimal(r["Line USD 5 boards"]) for r in priced)
report.append(f"Five boards including minimum quantities = USD {total:.4f}")


# Keep the audited bytes even if another export replaces a plot before packaging.
layers = {
    "F_Cu.gtl": "Copper,L1,Top",
    "B_Cu.gbl": "Copper,L2,Bot",
    "F_Paste.gtp": "Paste,Top",
    "F_Silkscreen.gto": "Legend,Top",
    "F_Mask.gts": "Soldermask,Top",
    "B_Mask.gbs": "Soldermask,Bot",
    "Edge_Cuts.gm1": "Profile,NP",
}
gerbers = {}
for layer, function in layers.items():
    data = (plots / f"{name}-{layer}").read_bytes().decode()
    assert data.rstrip().endswith("M02*"), layer
    assert f"%TF.FileFunction,{function}*%" in data.splitlines(), layer
    if layer != "Edge_Cuts.gm1":
        polarity = "Negative" if "Mask" in layer else "Positive"
        assert f"%TF.FilePolarity,{polarity}*%" in data.splitlines(), layer
    gerbers[layer] = data


def audit_paste():
    # KiCad X2 flashes with component attributes. D-codes change between plots.
    data = gerbers["F_Paste.gtp"]
    assert "%FSLAX46Y46*%" in data and "%MOMM*%" in data and "G36*" not in data
    flashes = Counter()
    shapes = defaultdict(Counter)
    codes = {}
    for line in data.splitlines():
        if m := re.fullmatch(r"%ADD(\d+)(\w+),(.+)\*%", line):
            code, shape, params = m.groups()
            v = [float(s) for s in params.split("X")]
            if shape == "RoundRect":
                # Macro contains corner radius followed by four (x, y) pairs.
                v = [2 * (v[0] + max(map(abs, v[i:9:2]))) for i in (1, 2)]
            codes[code] = (shape, *sorted(round(x, 6) for x in v))
        elif m := re.fullmatch(r"D(\d+)\*", line):
            aperture = codes[m[1]]
        elif line.startswith("%TO.C,"):
            ref = line[6:-2]
        elif line.startswith("X"):
            m = re.fullmatch(r"X(\d+)Y(\d+)D03\*", line)
            assert m and ref in wanted, line
            flashes[ref, int(m[1]), int(m[2])] += 1
            shapes[ref][aperture] += 1
    assert flashes == expected_paste
    assert shapes["U1"] == {("RoundRect", 0.91, 0.91): 9, ("RoundRect", 0.2, 0.8): 60}
    assert shapes["U2"] == {
        ("O", 0.24, 0.6): 14,
        ("R", 0.66, 1.25): 4,
        ("R", 0.2, 0.85): 8,
    }
    assert shapes["U4"] == {
        ("R", 0.4, 0.8): 48,
        ("R", 0.7, 0.7): 4,
        ("R", 1.2, 1.2): 8,
        ("FreePoly0", 180.0): 1,
    }
    assert shapes["U5"] == {("R", 0.315, 0.5175): 14}
    assert shapes["U6"] == {("R", 0.3, 0.325): 10}
    for ref in ("C6", "C7"):
        assert parts[ref]["mpn"] == "CL10A475KO8NNNC"
        assert shapes[ref] == {("RoundRect", 0.60, 0.80): 2}
    report.append(
        f"{flashes.total()} top paste flashes match pad locations | QFN, VSON, module and LGA apertures checked | {len(pin1)} pin-1 orientations checked against CPL"
    )


audit_paste()


def silk_clearances(openings):
    # KiCad plots the legend as round strokes and paired semicircles for
    # pin-1 dots. Bound each semicircle by its entire stroked disk.
    data = gerbers["F_Silkscreen.gto"]
    assert "%FSLAX46Y46*%" in data and "%MOMM*%" in data and "G36*" not in data
    codes = {}
    previous = None
    for line in data.splitlines():
        if m := re.fullmatch(r"%ADD(\d+)C,([\d.]+)\*%", line):
            codes[m[1]] = float(m[2]) / 2
        elif m := re.fullmatch(r"D(\d+)\*", line):
            radius = codes[m[1]]
        elif line.startswith("X"):
            m = re.fullmatch(r"X(\d+)Y(\d+)(?:I(-?\d+)J(-?\d+))?D0([12])\*", line)
            assert m, line
            x, y = int(m[1]) / 1e6, 41 - int(m[2]) / 1e6
            if m[5] == "1":
                assert previous is not None
                px, py = previous
                if m[3] is not None:
                    dx, dy = int(m[3]) / 1e6, -int(m[4]) / 1e6
                    centre = Point(px + dx, py + dy)
                    yield centre.distance(openings) - hypot(dx, dy) - radius
                else:
                    assert 2 * radius >= 0.14999, line
                    yield LineString([(px, py), (x, y)]).distance(openings) - radius
            previous = x, y


def regions(text):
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
    r, n, *dimensions, back = line.split()
    x, y, w, h = map(float, dimensions)
    if not r.endswith("._"):
        assert n == (pins[r] or "-"), r
        physical[r] = pins[r]
    assert x + w / 2 <= 18 or x - w / 2 >= 26.5
    assert x < 18 or y + h / 2 <= 34.45
    pads.append((r, n, Point(x, y), int(back)))
    lands.append(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
assert physical == pins
assert sum(r == "U4.49" for r, *_ in pads) == 9

length: defaultdict[str, float] = defaultdict(float)
vias: Counter[float] = Counter()
bend: Counter[str] = Counter()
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
    length[net] += 0.043 if z == "2" else g.length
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

# Removing C7.1 must isolate the FB trace from every load and distribution
# via. Ordinary netlist checks cannot distinguish these branches of 1V1.
core_lands = {r: land for (r, n, _, _), land in zip(pads, lands) if n == "1V1"}
cout = core_lands.pop("C7.1")
feedback = core_lands.pop("U1.50")
core = [(z, g, radius) for n, z, g, radius in copper if n == "1V1"]
core_vias = union_all([g.buffer(r) for z, g, r in core if z == "2"])
core_top = union_all(
    [feedback, *core_lands.values(), core_vias]
    + [g.buffer(r) if r else g for z, g, r in core if z == "0"]
)
sense = next(p for p in core_top.difference(cout).geoms if p.covers(feedback.centroid))
assert sense.touches(cout) and sense.disjoint(core_vias)
assert all(sense.disjoint(land) for land in core_lands.values())
assert core_vias.distance(cout.centroid) < 0.75
assert any(z == "1" and r >= 0.21 and g.length >= 4.9 for z, g, r in core)
report.append("U1.50 feedback isolated at C7 from the 1V1 distribution vias and loads")

# Check the filled zone polygons too. A clearance around a land does not
# necessarily keep copper outside a merged coverlay window.
fills = defaultdict(list)
for zone in board.Zones():
    if zone.GetIsRuleArea():
        continue
    assert zone.GetNetname() == "GND"
    polys = zone.GetFilledPolysList(zone.GetLayer())
    for i in range(polys.OutlineCount()):
        poly = polys.Outline(i)
        outline = Polygon(
            [
                (poly.CPoint(j).x * 1e-6 - 100, poly.CPoint(j).y * 1e-6 - 50)
                for j in range(poly.PointCount())
            ]
        ).buffer(0)
        fills[zone.GetLayer()].append(outline)
        assert outline.disjoint(box(26.5, 34.45, 43, 41))
front = union_all(fills[k.F_Cu])
imu = box(1.2, 22.2, 3.7, 25.2)
baro = box(2.35, 29.15, 4.35, 31.15)
centres = union_all([box(1.9, 22.9, 3, 24.5), box(2.81, 29.61, 3.89, 30.69)])
assert not front.is_empty and front.disjoint(imu) and front.disjoint(baro)
assert front.disjoint(box(11, 9.78, 13, 11.38))
assert union_all(fills[k.B_Cu]).disjoint(box(11, 9.78, 13, 11.38))
for net, z, g, radius in copper:
    if z == "2":
        assert g.distance(imu) > radius and g.distance(baro) > radius, (net, g)
    elif z == "1":
        assert g.distance(baro) > radius, (net, g)
    else:
        assert g.distance(centres) > radius, (net, g)
report.append(
    "Sensor centres clear on top, no sensor vias or rear traces under U6, antenna area free of host copper"
)
report.append(
    f"Hinge = 13 F.Cu crossings (1 supply, 6 returns and 6 signals), {len(arcs)} tangent arcs. No pads, parts, vias or pours. {tears} tapered copper tabs outside hinge."
)
report.append(
    f"Vias = {vias[0.45]} x 0.20/0.45 and {vias[0.6]} x 0.30/0.60 mm drill/land"
)
for side, layer in enumerate(["F_Mask.gts", "B_Mask.gbs"]):
    masks = regions(gerbers[layer])
    if side:
        assert not masks
        report.append("gbs | full rear coverlay with no openings")
        continue
    web = min(a.distance(b) for i, a in enumerate(masks) for b in masks[:i])
    assert web >= 0.49999, web
    openings = union_all(masks)
    silk = min(silk_clearances(openings))
    assert silk >= 0.1499, silk
    report.append(f"Plotted legend to coverlay openings = {silk:.4f} mm minimum")
    # Shared solder windows must not expose the surrounding ground flood.
    for m in masks:
        if front.intersection(m).area > 1e-6:
            assert any(
                r in {"J1.1", "J2.2", "J3.7", "U1.61"} and m.contains(p)
                for r, _, p, _ in pads
            ), m.bounds
    report.append("Top ground fill exposed only at service grounds and U1 thermal pad")
    assert all(openings.contains(p) for r, n, p, back in pads if not side or back)
    intents = [
        {n for r, n, p, back in pads if (not side or back) and a.contains(p)}
        for a in masks
    ]
    clearance = min(
        m.distance(front) for m, nets in zip(masks, intents) if "GND" not in nets
    )
    assert clearance >= 0.1499, clearance
    report.append(
        f"Plotted openings without GND to filled top ground = {clearance:.4f} mm minimum"
    )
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
        f"gts | {len(masks)} windows | {web:.4f} mm minimum web | all pad centres open, no via rings exposed"
    )
report.append(
    "Track/via/teardrop separation to windows containing no land of the same net >= 0.15 mm. Shared windows require DFM."
)
stiff = regions((fab / (name + "-B_FR4_0.40.gbr")).read_text())
assert [tuple(round(v, 4) for v in p.bounds) for p in stiff] == [
    (0.3, 0.3, 18, 40.7),
    (26.5, 0.3, 42.7, 34.35),
]
assert all(any(plate.contains(p) for plate in stiff) for p in lands)
assert all(
    any(s.covers(g) for s in stiff) for _, _, g, _ in copper if isinstance(g, Polygon)
)
margin = min(
    max(18 - g.bounds[2], g.bounds[0] - 26.5)
    for g in lands + [g.buffer(r) for _, z, g, r in copper if z == "2"]
)
assert margin >= 0.50, margin
report.append(f"Nearest pad or via edge to hinge = {margin:.3f} mm")
drill = (plots / (name + "-PTH.drl")).read_bytes().decode()
npth = (plots / (name + "-NPTH.drl")).read_text()
assert "M15" not in drill and not re.search("^X", npth, re.M)
assert "METRIC" in drill and "G90" in drill
diameters = dict(re.findall(r"^(T\d+)C([\d.]+)$", drill, re.M))
holes: Counter[tuple[float, float, float]] = Counter()
for line in drill.splitlines():
    if line in diameters:
        diameter = float(diameters[line])
    elif line.startswith("X"):
        x, y = map(float, line[1:].split("Y"))
        holes[x, y, diameter] += 1
assert holes == Counter(
    (round(g.x, 3), round(41 - g.y, 3), 0.2 if r == 0.225 else 0.3)
    for _, z, g, r in copper
    if z == "2"
)
profile = gerbers["Edge_Cuts.gm1"]
assert profile.count("G02*") == 4
assert Counter(re.findall(r"^X(\d+)Y(\d+)", profile, re.M)) == Counter(
    {
        (str(round(x * 1000000)), str(round(y * 1000000))): 2
        for x, y in [
            (0, 1.5),
            (0, 39.5),
            (1.5, 0),
            (1.5, 41),
            (41.5, 0),
            (41.5, 41),
            (43, 1.5),
            (43, 39.5),
        ]
    }
)
report.append(
    "43 x 41 mm profile | two rear 0.40 mm FR4 stiffeners support pads and tapers | plated drill sizes and positions match"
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
    and spec["GeneralSpecs"]["BoardThickness"] == 0.116
    and spec["GeneralSpecs"]["Finish"] == "ENIG 1U"
    and spec["GeneralSpecs"]["ProjectId"]["Revision"] == "4"
    and Board().flex == 0.12
    and Board().backing == 0.40
)
assert [
    layer["Thickness"] for layer in spec["MaterialStackup"] if "Thickness" in layer
] == [0.0275, 0.018, 0.025, 0.018, 0.0275]
report.append("Rev 4 stack = 116 um before finish, 0.12 mm nominal for fit | ENIG 1U")
assert sorted(entry["Path"] for entry in spec["FilesAttributes"]) == sorted(
    f"{name}-{layer}" for layer in layers
)
assert drill.strip().endswith("M30")
archive = fab / (name + "-gerbers.zip")
with TemporaryDirectory(dir=fab) as stage:
    candidate = Path(stage) / archive.name
    with ZipFile(candidate, "w", ZIP_DEFLATED) as out:
        for layer, data in gerbers.items():
            out.writestr(f"{name}-{layer}", data)
        out.writestr(name + "-PTH.drl", drill)
    with ZipFile(candidate) as src:
        assert src.testzip() is None
    candidate.replace(archive)
report.append(
    "Gerber and drill archive passed ZIP integrity check. Apply separate stiffener artwork."
)
result = "\n".join(report) + "\n"
Path("reports/export.txt").write_text(result)
print(result, end="")
