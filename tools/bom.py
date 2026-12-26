"""Build a five-board hand-assembly order from the public LCSC stock snapshot."""

import csv
import json
from collections import defaultdict
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

if not __debug__:
    raise SystemExit("Run with Python assertions enabled (remove -O or PYTHONOPTIMIZE)")


@contextmanager
def order_files():
    # Validate and finish both CSVs before replacing either published file.
    with TemporaryDirectory(dir="fab") as stage:
        simple = Path(stage) / "BOM.csv"
        priced = Path(stage) / "priced.csv"
        with simple.open("w", newline="") as a, priced.open("w", newline="") as b:
            yield a, b
        for path in (simple, priced):
            path.replace(Path("fab") / path.name)


with Path("tools/lcsc.csv").open() as src:
    rows = list(csv.DictReader(src))
parts = {row["mpn"]: row for row in rows}
assert len(parts) == len(rows) == len({row["code"] for row in rows})
design = json.loads(Path("design.json").read_text())
groups = defaultdict(list)
for ref, part in design.items():
    if not part["mpn"].startswith("PCB-"):
        groups[part["mpn"]].append(ref)
assert parts.keys() == groups.keys()
total = Decimal(0)
with order_files() as (simple, priced):
    bom = csv.writer(simple, lineterminator="\n")
    detail = csv.writer(priced, lineterminator="\n")
    headers = [
        "Comment",
        "Designator",
        "Footprint",
        "LCSC Part #",
        "Manufacturer",
        "Manufacturer Part Number",
        "Qty",
        "Qty 5 boards",
        "Buy",
    ]
    bom.writerow(headers)
    detail.writerow(
        headers
        + [
            "Listing",
            "Minimum",
            "Multiple",
            "Unit USD",
            "Line USD 5 boards",
            "Stock snapshot",
            "Reviewed",
            "Source",
        ]
    )
    for mpn, refs in groups.items():
        row = parts[mpn]
        needed = 5 * len(refs)
        minimum, multiple = int(row["min"]), int(row["multiple"])
        if minimum <= 0 or multiple <= 0:
            raise ValueError(f"{mpn}: minimum and multiple must be positive")
        buy = ((max(minimum, needed) + multiple - 1) // multiple) * multiple
        assert buy <= int(row["stock"]), mpn
        tiers = {}
        for tier in row["tiers"].split():
            qty, usd = tier.split("=")
            threshold, price = int(qty), Decimal(usd)
            if (
                threshold <= 0
                or threshold in tiers
                or not price.is_finite()
                or price < 0
            ):
                raise ValueError(f"{mpn}: invalid price tier {tier}")
            tiers[threshold] = price
        price = tiers[max(k for k in tiers if k <= buy)]
        total += buy * price
        base = [
            design[refs[0]]["value"],
            ",".join(refs),
            row["package"],
            row["code"],
            row["maker"],
            mpn,
            len(refs),
            needed,
            buy,
        ]
        bom.writerow(base)
        detail.writerow(
            base
            + [
                row["listing"],
                minimum,
                multiple,
                price,
                buy * price,
                row["stock"],
                row["checked"],
                f"https://www.lcsc.com/product-detail/{row['code']}.html",
            ]
        )
print(
    f"{len(groups)} lines, {sum(map(len, groups.values()))} placements. "
    f"USD {total} for five including minimums, {total / 5} per board."
)
