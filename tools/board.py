"""Build the KiCad board using the KiCad 9 pcbnew Python bindings."""

import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import pcbnew as k
from finish import expand, fillets
from fixed import fixed
from legend import draw
from placement import positions

if not __debug__:
    raise SystemExit("Run with Python assertions enabled (remove -O or PYTHONOPTIMIZE)")

N = "velocity-flex-v2"
work = Path("build")
work.mkdir(exist_ok=True)
design = json.load(open("design.json"))
assert positions.keys() == design.keys(), positions.keys() ^ design.keys()
mm = k.FromMM


def xy(x, y):
    return k.VECTOR2I(mm(100 + x), mm(50 + y))


def vec(x, y):
    return k.VECTOR2I(mm(x), mm(y))


def local(p):
    return round(k.ToMM(p.x) - 100, 6), round(k.ToMM(p.y) - 50, 6)


b = k.BOARD()
b.SetCopperLayerCount(2)
title = k.TITLE_BLOCK()
title.SetTitle("VELOCITY FLEX 2350")
title.SetRevision("4")
b.SetTitleBlock(title)
ds = b.GetDesignSettings()
ds.SetBoardThickness(mm(0.116))
ds.m_MinClearance = mm(0.1)
ds.m_CopperEdgeClearance = mm(0.3)
ds.m_SolderMaskExpansion = mm(0.1)
ds.m_SolderMaskMinWidth = mm(0.50)
ds.m_AllowSoldermaskBridgesInFPs = True
ds.m_TentViasFront = ds.m_TentViasBack = True
ds.m_TrackMinWidth = mm(0.1)
ds.m_HoleClearance = mm(0.2)
ds.m_ViasMinAnnularWidth = mm(0.125)
ds.m_MinThroughDrill = mm(0.2)
ds.m_ViasMinSize = mm(0.45)
ds.m_MinSilkTextHeight = mm(1)
ds.m_MinSilkTextThickness = mm(0.15)
ds.m_SilkClearance = mm(0.15)
ds.SetAuxOrigin(xy(0, 41))
nets = {}
for name in sorted({v for p in design.values() for v in p["pins"].values() if v}):
    nets[name] = k.NETINFO_ITEM(b, name)
    b.Add(nets[name])

nc = {}
for net_element in ET.parse(work / "sch.xml").findall("nets/net"):
    name = net_element.attrib["name"]
    if name.startswith("unconnected-"):
        (node,) = net_element.findall("node")
        key = node.attrib["ref"], node.attrib["pin"]
        nc[key] = k.NETINFO_ITEM(b, name.replace("/", "{slash}"))
        b.Add(nc[key])
pads = []
for r, part in design.items():
    pos = positions[r]
    f = k.FootprintLoad(str(Path("VF.pretty").resolve()), r)
    model = r
    if Path("models", model + ".wrl").exists():
        f.Models().clear()
        m = k.FP_3DMODEL()
        m.m_Filename = "${KIPRJMOD}/models/" + model + ".wrl"
        f.Add3DModel(m)

    f.SetReference(r)
    f.SetValue(part["value"])
    f.SetFPIDAsString("VF:" + r)
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    f.SetPosition(xy(*pos[:2]))
    f.SetOrientationDegrees(pos[2] if len(pos) > 2 else 0)
    path = k.KIID_PATH()
    for key in ["sheet", r]:
        path.append(k.KIID(str(uuid5(NAMESPACE_URL, N + "/" + key))))
    f.SetPath(path)
    b.Add(f)
    seen = set()
    for p in f.Pads():
        if not p.IsOnLayer(k.F_Cu):
            continue
        num = p.GetNumber()
        if num:
            seen.add(num)
        net = part["pins"].get(num)
        if net:
            p.SetNet(nets[net])
            if net == "GND" and r not in ("U1", "J1", "J2", "J3"):
                # Keep solder on each small land. Use explicit escape traces.
                p.SetLocalZoneConnection(k.ZONE_CONNECTION_NONE)
        elif num:
            p.SetNet(nc[r, num])
        box = p.GetBoundingBox()
        x, y = local(p.GetPosition())
        w, h = round(k.ToMM(box.GetWidth()), 5), round(k.ToMM(box.GetHeight()), 5)
        pads.append(
            (r + "." + (num or "_"), net or "-", x, y, w, h, int(p.IsOnLayer(k.B_Cu)))
        )
    assert seen == set(part["pins"]), (r, seen ^ set(part["pins"]))
with open(work / "pads", "w") as out:
    for pad in pads:
        print(*pad, file=out)


def shape(pts, layer=k.Edge_Cuts, width=0.05):
    s = k.PCB_SHAPE(b)
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    if len(pts) == 3:
        s.SetShape(k.SHAPE_T_ARC)
        s.SetArcGeometry(*(xy(*p) for p in pts))
    else:
        s.SetShape(k.SHAPE_T_SEGMENT)
        s.SetStart(xy(*pts[0]))
        s.SetEnd(xy(*pts[1]))
    b.Add(s)


def outline(x, y, w, h, r, layer=k.Edge_Cuts):
    for cx, cy, a in [
        (x + r, y + r, 180),
        (x + w - r, y + r, 270),
        (x + w - r, y + h - r, 0),
        (x + r, y + h - r, 90),
    ]:
        pts = [
            (
                cx + r * math.cos(math.radians(a + t)),
                cy + r * math.sin(math.radians(a + t)),
            )
            for t in (0, 45, 90)
        ]
        shape(pts, layer)
    for yy in (y, y + h):
        shape([(x + r, yy), (x + w - r, yy)], layer)
    for xx in (x, x + w):
        shape([(xx, y + r), (xx, y + h - r)], layer)


outline(0, 0, 43, 41, 1.5)


def save():
    b.BuildConnectivity()
    k.SaveBoard(str(Path(N + ".kicad_pcb").resolve()), b)
    f = Path(N + ".kicad_pro")
    project = json.loads(f.read_text())
    settings = project["board"]["design_settings"]
    # Also check the optional courtyard and library diagnostics in KiCad 9.
    for rule in (
        "footprint_filters_mismatch",
        "footprint_type_mismatch",
        "missing_courtyard",
        "npth_inside_courtyard",
        "pth_inside_courtyard",
    ):
        settings["rule_severities"][rule] = "warning"
    settings["rules"].update(
        min_clearance=0.1,
        min_copper_edge_clearance=0.3,
        min_hole_clearance=0.2,
        min_hole_to_hole=0.2,
        min_silk_clearance=0.15,
        min_text_height=1,
        min_text_thickness=0.15,
        min_through_hole_diameter=0.2,
        min_track_width=0.1,
        min_via_annular_width=0.125,
        min_via_diameter=0.45,
    )
    settings["via_dimensions"] = [
        {"diameter": d, "drill": q} for d, q in [(0, 0), (0.6, 0.3), (0.45, 0.2)]
    ]
    settings["track_widths"] = [0, 0.1, 0.15, 0.2, 0.3, 0.5, 0.6, 0.8, 1]
    cl = project["net_settings"]["classes"][0]
    cl.update(
        clearance=0.1,
        track_width=0.15,
        via_diameter=0.60,
        via_drill=0.30,
        diff_pair_width=0.1,
        diff_pair_gap=0.2,
    )
    f.write_text(json.dumps(project, indent=2) + "\n")


if "place" in sys.argv:
    save()
    sys.exit()


def addroute(n, z, x, y, u, v, w):
    if x == 19 and u == 25.5:
        # Equal-radius S pair with horizontal entry and exit tangents.
        span = (u - x) / 2
        rise = (v - y) / 2
        radius = (span**2 + rise**2) / (2 * rise)
        sag = radius - math.sqrt(radius**2 - (span / 2) ** 2)
        mid = xy(x + span, y + rise)
        for p, m, q in [
            (xy(x, y), xy(x + span / 2, y + sag), mid),
            (mid, xy(u - span / 2, v - sag), xy(u, v)),
        ]:
            a = k.PCB_ARC(b)
            a.SetStart(p)
            a.SetMid(m)
            a.SetEnd(q)
            a.SetLayer(k.F_Cu)
            a.SetNet(nets[n])
            a.SetWidth(mm(w))
            b.Add(a)
        return
    if z == 2:
        t = k.PCB_VIA(b)
        t.SetPosition(xy(x, y))
        t.SetDrill(mm(0.2 if w < 0.55 else 0.3))
        t.SetLayerPair(k.F_Cu, k.B_Cu)
    else:
        t = k.PCB_TRACK(b)
        t.SetLayer([k.F_Cu, k.B_Cu][z])
        t.SetStart(xy(x, y))
        t.SetEnd(xy(u, v))
    t.SetWidth(mm(w))
    t.SetNet(nets[n])
    b.Add(t)


with open(work / "fixed", "w") as out:
    for a in fixed:
        print(*a, file=out)
        addroute(*a)
if "fixed" in sys.argv:
    save()
    sys.exit()
routes = []
for row in (Path("tools/routes.txt")).read_text().splitlines():
    n, z, *v = row.split()
    routes.append((n, int(z), *map(float, v)))
for row in Path("tools/stitches.txt").read_text().splitlines():
    n, z, *v = row.split()
    routes.append((n, int(z), *map(float, v)))

expand(routes, fixed, pads)
with open(work / "finished", "w") as out:
    for a in routes:
        print(*a, file=out)
        addroute(*a)

draw(k, b, xy, vec, mm, shape, outline)

for n, z, pts in fillets(routes + fixed, pads):
    s = k.PCB_SHAPE(b)
    s.SetLayer([k.F_Cu, k.B_Cu][z])
    s.SetShape(k.SHAPE_T_POLY)
    s.SetPolyPoints([xy(*i) for i in pts])
    s.SetFilled(True)
    s.SetWidth(0)
    s.SetNet(nets[n])
    b.Add(s)


def zone(z, name, coords, style="plane", clear=0.23):
    a = k.ZONE(b)
    a.SetLayer(z)
    a.SetZoneName(name)
    poly = a.Outline()
    poly.NewOutline()
    for pt in coords:
        poly.Append(xy(*pt))
    if style in ["bend", "rf", "no-fill", "pour-only"]:
        a.SetIsRuleArea(True)
        a.SetDoNotAllowTracks(style == "rf")
        a.SetDoNotAllowCopperPour(True)
        a.SetDoNotAllowVias(style != "pour-only")
        a.SetDoNotAllowPads(style in ("bend", "rf"))
        a.SetDoNotAllowFootprints(style == "bend")
    else:
        a.SetNet(nets["GND"])
        a.SetLocalClearance(mm(clear))
        a.SetMinThickness(mm(0.1))
        a.SetPadConnection(k.ZONE_CONNECTION_FULL)
    b.Add(a)


def rect(t, bottom, x=0.45, u=42.55):
    return [(x, t), (u, t), (u, bottom), (x, bottom)]


# Keep stray top metal out of the MEMS cavities and the regulator winding.
zone(k.F_Cu, "VSON coverlay", rect(7.55, 12.45, 33.1, 36.9), "pour-only")
zone(k.F_Cu, "IMU clearance", rect(22.18, 25.22, 1.18, 3.72), "no-fill")
zone(k.F_Cu, "IMU coverlay rim", rect(22.10, 25.30, 1.10, 3.80), "pour-only")
zone(k.F_Cu, "Barometer clearance", rect(29.05, 31.25, 2.25, 4.45), "no-fill")
zone(k.F_Cu, "Core inductor clearance", rect(9.68, 11.63, 10.9, 13.1), "no-fill")
zone(k.B_Cu, "Core inductor rear clearance", rect(9.68, 11.63, 10.9, 13.1), "no-fill")
for z in (k.F_Cu, k.B_Cu):
    zone(z, "Flex • only continuous traces", rect(0, 41, 18, 26.5), "bend")
    zone(z, "Module antenna • no host copper", rect(34.45, 41, 26.5, 43), "rf")
    zone(
        z,
        "Processor return",
        rect(0.45, 40.55, 0.45, 17.85),
        clear=0.285 if z == k.F_Cu else 0.11,
    )
    zone(
        z,
        "Power and radio return",
        rect(0.45, 34.32, 26.65, 42.55),
        clear=0.285 if z == k.F_Cu else 0.11,
    )
b.BuildConnectivity()
save()
file = Path(N + ".kicad_pcb")
file.write_text(
    file.read_text().replace(
        "(setup\n", "(setup\n" + Path("tools/stack.txt").read_text(), 1
    )
)
b = k.LoadBoard(str(Path(N + ".kicad_pcb").resolve()))
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
save()
