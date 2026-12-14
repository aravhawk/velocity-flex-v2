"""Build the JLCPCB BOM and cost breakdown offline from the dated sourcing snapshot."""

import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAB = ROOT / "fab"
NOTES = {
    "U1": "Require supplier confirmation of A4 stepping",
    "J1": "Verify shell tabs and solder process with assembler",
    "J3": "Pick pad and tape/reel suffix",
    "RT1": "Manual remote sensor. Qualify TS thresholds on actual pack.",
}


def price(tiers, qty):
    breaks = [item.split("=") for item in tiers.split()]
    return max((int(n), Decimal(p)) for n, p in breaks if int(n) <= qty)[1]


def build():
    design = json.loads((ROOT / "design.json").read_text())
    groups = defaultdict(list)
    for ref, part in design.items():
        if not ref.startswith("#"):
            groups[part["mpn"]].append(ref)
    with (ROOT / "tools/sourcing.csv").open() as file:
        sources = list(csv.DictReader(file))
    assert len(sources) == len(groups)
    assert {row["design_mpn"] for row in sources} == set(groups)
    bom = [["Comment", "Designator", "Footprint", "LCSC Part #"]]
    priced = [
        [
            "Designator",
            "Qty",
            "Value",
            "Design MPN",
            "Listed MPN",
            "Package",
            "JLCPCB Part #",
            "Library",
            "PCBA",
            "JLC stock",
            "JLC presale",
            "JLC checked UTC",
            "Unit USD 1 board",
            "Line USD 1 board",
            "Unit USD 5 boards",
            "Line USD 5 boards",
            "Note",
            "JLC URL",
            "Price URL",
        ]
    ]
    totals = defaultdict(Decimal)
    for row in sources:
        mpn = row["design_mpn"]
        refs = groups[mpn]
        ref = refs[0]
        qty = len(refs)
        names = ",".join(refs)
        listed = row["listed_mpn"]
        values = " / ".join(dict.fromkeys(design[r]["value"] for r in refs))
        note = NOTES.get(ref, "")
        if listed != mpn and not note:
            assert ref.startswith(("R", "C"))
            note = "Same-package passive alternate"
        if ref != "RT1":
            bom.append([listed, names, row["package"], row["code"]])
        tiers, link = row["tiers_usd"], row["url"]
        costs = []
        for boards in (1, 5):
            count = qty * boards
            unit = price(tiers, count)
            costs.extend([unit, unit * count])
            totals[boards, ref == "RT1"] += unit * count
        priced.append(
            [
                names,
                qty,
                values,
                mpn,
                listed,
                row["package"],
                row["code"],
                row["library"],
                row["pcba"],
                row["stock"],
                row["presale"],
                row["checked_utc"],
                *costs,
                note,
                row["url"],
                link,
            ]
        )
    for name, rows in (("BOM.csv", bom), ("priced.csv", priced)):
        with (FAB / name).open("w", newline="") as file:
            csv.writer(file).writerows(rows)
    for n in (1, 5):
        board, remote = totals[n, False], totals[n, True]
        print(
            f"{n} board(s): ${board:.4f} fitted + ${remote:.4f} remote = "
            f"${board + remote:.4f} (${(board + remote) / n:.4f} each)"
        )


if __name__ == "__main__":
    build()
