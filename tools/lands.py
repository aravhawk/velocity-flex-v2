"""Adapt stock KiCad 9 land patterns for the flex board."""

import json, os
from pathlib import Path
import re

root = Path(os.environ["KICAD9_FOOTPRINT_DIR"])
out = Path("VF.pretty")
parts = json.load(open("design.json"))

names = {
    "U1": "Package_DFN_QFN/QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm",
    "D1": "Package_TO_SOT_SMD/SOT-23-6",
    "Q1": "Package_TO_SOT_SMD/SOT-23",
    "Q2": "Package_TO_SOT_SMD/SOT-23",
    "U8": "Package_TO_SOT_SMD/SOT-23-5",
    "U3": "Package_SO/SOIC-8_5.3x5.3mm_P1.27mm",
    "L1": "Inductor_SMD/L_Murata_DFE201610P",
    "L2": "Inductor_SMD/L_Coilcraft_XxL4020",
    "Y1": "Crystal/Crystal_SMD_3225-4Pin_3.2x2.5mm",
}
for r in parts:
    if r.startswith("C"):
        size = (
            "0603_1608"
            if r in ["C1", "C28"]
            else "0805_2012"
            if parts[r]["value"] in ["10u", "22u"]
            else "0402_1005"
        )
        names[r] = "Capacitor_SMD/C_" + size + "Metric"
    if r.startswith("R") and r != "RT1":
        names[r] = "Resistor_SMD/R_0402_1005Metric"
    if r.startswith("LED"):
        names[r] = "LED_SMD/LED_0805_2012Metric"
for ref, name in names.items():
    lib, fp = name.split("/")
    data = (root / (lib + ".pretty") / (fp + ".kicad_mod")).read_text()
    data = data.replace('(footprint "' + fp + '"', '(footprint "' + ref + '"')

    def no_legend(m):
        return "" if '"F.SilkS"' in m.group(0) else m.group(0)

    data = re.sub(r"\n\t\(fp_.*?\n\t\)", no_legend, data, flags=re.S)
    if ref in ("C6", "C7"):
        data = data.replace("0.48 0)", "0.585 0)").replace(
            "(size 0.56 0.62)", "(size 0.45 0.55)"
        )
    if ref in ("Q1", "Q2"):
        # Keep outer toes, shorten the inner ends to leave 0.5 mm coverlay.
        data = data.replace("0.9375 ", "0.9875 ").replace("1.475 0.6", "1.375 0.6")
    if ref == "L1":
        data = data.replace("0.725 0)", "0.7 0)").replace(
            "(size 0.55 1.6)", "(size 0.7 1.7)"
        )
        data = re.sub(
            r"\(descr .*",
            '(descr "Abracon AOTA-B201610S3R3-101-T. Minimal R4-S1, dot on pad 1. Model envelope only.")',
            data,
        )
    (out / (ref + ".kicad_mod")).write_text(data)
(
    out / "RT1.kicad_mod"
).write_text("""(footprint "RT1" (version 20241229) (generator "pcbnew")
 (layer "F.Cu") (descr "Remote pack thermistor leads, hand solder")
 (attr smd exclude_from_pos_files)
 (fp_rect (start -2.3 -1.6)(end 2.3 1.6)(stroke(width 0.05)(type default))(fill none)(layer "F.CrtYd"))
 (pad "1" smd rect (at -1.25 0)(size 1.5 2.6)(layers "F.Cu" "F.Mask"))
 (pad "2" smd rect (at 1.25 0)(size 1.5 2.6)(layers "F.Cu" "F.Mask")))""")
