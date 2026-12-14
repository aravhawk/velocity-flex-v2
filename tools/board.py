"""Build the KiCad board using the KiCad 9 pcbnew Python bindings."""

import json, sys, math
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import pcbnew as k
from placement import positions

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
ds = b.GetDesignSettings()
ds.SetBoardThickness(mm(0.186))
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
ds.SetAuxOrigin(xy(0, 80))
nets = {}
for name in sorted({v for p in design.values() for v in p["pins"].values() if v}):
    nets[name] = k.NETINFO_ITEM(b, name)
    b.Add(nets[name])
import xml.etree.ElementTree as ET

nc = {}
for n in ET.parse(work / "sch.xml").findall("nets/net"):
    if n.get("name").startswith("unconnected-"):
        node = n.find("node")
        name = n.get("name").replace("/", "{slash}")
        nc[node.get("ref"), node.get("pin")] = k.NETINFO_ITEM(b, name)
        b.Add(nc[node.get("ref"), node.get("pin")])
items = {}
pads = []
for r, part in design.items():
    pos = positions[r]
    f = k.FootprintLoad(str(Path("VF.pretty").resolve()), r)
    model = "SW" if r in ("SW1", "SW2") else r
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
    items[r] = f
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
    for a in pads:
        print(*a, file=out)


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


outline(0, 0, 43, 80, 2)


def save():
    b.BuildConnectivity()
    k.SaveBoard(str(Path(N + ".kicad_pcb").resolve()), b)
    f = Path(N + ".kicad_pro")
    project = json.loads(f.read_text())
    settings = project["board"]["design_settings"]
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
from fixed import fixed


def addroute(n, z, x, y, u, v, w):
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
from finish import expand

expand(routes, fixed, pads)
with open(work / "finished", "w") as file:
    for a in routes:
        print(*a, file=file)
        addroute(*a)
from legend import draw

draw(k, b, xy, vec, mm, shape, outline)
from finish import fillets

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
    if style in ["bend", "rf"]:
        a.SetIsRuleArea(True)
        a.SetDoNotAllowTracks(style == "rf")
        a.SetDoNotAllowCopperPour(style == "rf")
        a.SetDoNotAllowVias(True)
        a.SetDoNotAllowPads(True)
        a.SetDoNotAllowFootprints(style == "bend")
    else:
        a.SetNet(nets["GND"])
        a.SetLocalClearance(mm(clear))
        a.SetMinThickness(mm(0.1))
        a.SetPadConnection(k.ZONE_CONNECTION_FULL)
        if style == "hatch":
            a.SetFillMode(k.ZONE_FILL_MODE_HATCH_PATTERN)
            a.SetHatchThickness(mm(0.15))
            a.SetHatchGap(mm(0.85))
            a.SetHatchOrientation(k.EDA_ANGLE(45, k.DEGREES_T))
            a.SetHatchSmoothingLevel(2)
            a.SetHatchSmoothingValue(0.15)
            a.SetAssignedPriority(2)
    b.Add(a)


def rect(t, bottom, x=0.45, u=42.55):
    return [(x, t), (u, t), (u, bottom), (x, bottom)]


for z in (k.F_Cu, k.B_Cu):
    zone(z, "No joints • static bend", rect(48, 60, 0, 43), "bend")
    zone(z, "Antenna • all copper excluded", rect(73.4, 80, 0, 43), "rf")
    zone(
        z,
        "Main ground",
        rect(0.4, 49 if z == k.B_Cu else 47.9),
        clear=0.25 if z == k.F_Cu else 0.11,
    )
    zone(
        z,
        "Radio ground",
        rect(59 if z == k.B_Cu else 60.1, 73.25),
        clear=0.25 if z == k.F_Cu else 0.11,
    )
zone(k.B_Cu, "PI • diamond mesh", rect(48.95, 59.05), "hatch")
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
