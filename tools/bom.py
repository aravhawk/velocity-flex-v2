"""Generate exact-quantity USD estimates from public DigiKey product page snapshots."""

import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

rows = {}
for source in sorted(Path("tools").glob("dk_*.csv")):
    with source.open() as f:
        for row in csv.DictReader(f):
            assert row["mpn"] not in rows and row["url"].startswith(
                "https://www.digikey.com/en/products/detail/"
            )
            rows[row["mpn"]] = row

design = json.loads(Path("design.json").read_text())
groups = defaultdict(list)
for ref, part in design.items():
    if not part["mpn"].startswith("PCB-"):
        groups[part["mpn"]].append(ref)
assert set(rows) == set(groups)
totals = [Decimal(0), Decimal(0)]
with (
    open("fab/BOM.csv", "w", newline="") as simple,
    open("fab/priced.csv", "w", newline="") as priced,
):
    bom = csv.writer(simple, lineterminator="\n")
    detail = csv.writer(priced, lineterminator="\n")
    headers = [
        "DigiKey Part Number",
        "Manufacturer Part Number",
        "Value",
        "Designator",
        "Qty",
        "Qty 5 boards",
    ]
    bom.writerow(headers)
    detail.writerow(
        headers
        + [
            "USD qty 1",
            "Unit USD 1 board",
            "Line USD 1 board",
            "Unit USD 5 boards",
            "Line USD 5 boards",
            "Stock snapshot",
            "Reviewed",
            "DigiKey product page",
            "Source notes",
        ]
    )
    for mpn, refs in groups.items():
        row = rows[mpn]
        q = len(refs)
        assert int(row["stock"]) >= q * 5
        tiers = {
            int(k): Decimal(v) for k, v in (s.split("=") for s in row["tiers"].split())
        }
        base = [row["digikey"], mpn, design[refs[0]]["value"], ",".join(refs), q, q * 5]
        bom.writerow(base)
        prices = [tiers[1]]
        for i, count in enumerate((q, q * 5)):
            price = tiers[max(k for k in tiers if k <= count)]
            totals[i] += count * price
            prices.extend([price, count * price])
        detail.writerow(
            base + prices + [row[k] for k in ("stock", "checked", "url", "notes")]
        )
print(
    f"{len(groups)} lines, {sum(map(len, groups.values()))} placements. USD {totals[0]} for one, {totals[1]} for five, {totals[1] / 5} each at five."
)
