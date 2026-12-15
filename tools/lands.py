"""Adapt stock KiCad 9 land patterns for the flex board."""

import json
import os
import re
from pathlib import Path

root = Path(os.environ["KICAD9_FOOTPRINT_DIR"])
out = Path("VF.pretty")
parts = json.load(open("design.json"))

names = {
    "U1": "Package_DFN_QFN/QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm",
    **{ref: "Diode_SMD/D_SOD-523" for ref in ("D1", "D2", "D3")},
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
            if r in ("C6", "C7", "C28")
            else "0805_2012"
            if parts[r]["value"] in ["10u", "22u"]
            else "0402_1005"
        )
        names[r] = "Capacitor_SMD/C_" + size + "Metric"
    if r.startswith("R"):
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
        # 0603 with a continuous coverlay web over LX between the lands.
        data = (
            data.replace("0.775 0)", "0.66 0)")
            .replace("(size 0.9 0.95)", "(size 0.60 0.80)")
            .replace("1.48 ", "1.22 ")
        )
    if ref == "D3":
        # TECH PUBLIC PESD5Z6.0 suggested SOD-523 land pattern, page 4.
        data = data.replace("0.7 0 180)", "0.85 0 180)").replace(
            "(size 0.6 0.7)", "(size 0.6 0.8)"
        )
        data = data.replace("1.25 ", "1.40 ")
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
