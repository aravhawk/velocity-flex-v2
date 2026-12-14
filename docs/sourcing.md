# VELOCITY FLEX 2350 v2 sourcing

Use Standard PCBA for the [IMU](https://jlcpcb.com/partdetail/C1864162), [barometer](https://jlcpcb.com/partdetail/C5362283) and radio. The [assembly BOM](../fab/BOM.csv) covers 104 placements in 40 groups. All 40 showed enough stock for five builds before attrition. Confirm A4 silicon before accepting U1. The [priced list](../fab/priced.csv) includes RT1 as a separate manual item.

## Material estimates in USD

| Build | Board components | Remote NTC | Total | Per logger |
| --- | ---: | ---: | ---: | ---: |
| 1 | 35.3554 | 0.0935 | 35.4489 | 35.4489 |
| 5 | 174.5550 | 0.4675 | 175.0225 | 35.0045 |

Prices use the published tier for the combined quantity of each part, including ten switches and twenty LEDs for five units. They exclude PCB fabrication, assembly, setup, inspection, attrition, purchase minimums, freight, duties, tax and accessories such as batteries and wiring. A checkout quote could differ substantially.

## Inventory and exceptions

Public JLCPCB pages checked 2026-12-14 UTC. The priced list gives the retrieval time and links for each part. JLC stock is the page's `overseasStockCount`. Presale is `canPresaleNumber`, a separate field that must not be added to stock. Neither guarantees allocation. These figures describe the assembly library, not LCSC retail inventory. Direct LCSC requests returned HTTP 403. C numbers come from the JLC listings. C99-series assembly records do not establish retail availability.

| Ref | JLCPCB finding | Price used and action |
| --- | --- | --- |
| U1 | [C42411118](https://jlcpcb.com/partdetail/C42411118) has 7,178 RP2350A with unspecified stepping. The [A4 assembly record](https://jlcpcb.com/partdetail/JLCPCBAssembly-RP2350AA4/C9900206085) has zero. | $1.3137 at JLC. Confirm A4 against incoming lot. |
| U2 | [TPS63021](https://jlcpcb.com/partdetail/C202140) showed zero. [TPS63020](https://jlcpcb.com/partdetail/C15483) showed 14,826. | $0.9787. Adjustable version with R47 and R48 per TI table 3. |
| U4 | [N4X](https://jlcpcb.com/partdetail/C9900263492) showed zero. [N4](https://jlcpcb.com/partdetail/C2838502) showed 20,986. | $3.1207. Same antenna and pinout, older NRND module. Re-evaluate for volume builds. |
| RT1 | [C5346323](https://jlcpcb.com/partdetail/C5346323) has zero. | [C394020](https://jlcpcb.com/partdetail/C394020) MF52B 103F3435-100 has 8,907. $0.0935 each. Install separately and qualify the thermal response and cutoff window with the selected cell. |

RT1 is a leaded 10 kΩ 3435 K NTC. The assembly library price is a budget allowance for off-board sourcing. Confirm loose-part availability and the complete resistance curve before purchase. No stock reserved.

- [D1](https://jlcpcb.com/partdetail/C7519) and [L1](https://jlcpcb.com/partdetail/C42411119) showed 4,493 and 1,267 stock respectively but zero presale. Confirm availability at assembly. [LED1–4](https://jlcpcb.com/partdetail/C5354746) had 73 against 20 required for five.
- [J1](https://jlcpcb.com/partdetail/C3197815) is marked SMT with a Plugin package. Confirm solder coverage of its four through-hole shield tabs. [J3](https://jlcpcb.com/partdetail/C448647) uses Samtec's -K-TR pick pad and tape/reel option on the specified header.
- The [Basic flash](https://jlcpcb.com/partdetail/C97521) matches W25Q128JVSIQ in the 208 mil body. Overall, 15 Basic groups cover 68 placements. The other 25 groups have Extended listings.

## Passive alternates

The priced list pairs every design MPN with the selected catalog MPN. The assembly BOM uses the selected part. The design file remains unchanged. Resistor alternates are UNI-ROYAL 0402, 1%, 62.5 mW, 50 V, ±100 ppm/°C at the stated resistance. R25 and R26 retain their exact Yageo MPNs.

| Capacitor group | Selected part | Rating |
| --- | --- | --- |
| C1 | [CL10A475KO8NNNC](https://jlcpcb.com/partdetail/C19666) | 0603, 4.7 µF, 16 V X5R ±10% |
| All 100 nF | [CL05B104KO5NNNC](https://jlcpcb.com/partdetail/C1525) | 0402, 16 V X7R ±10% |
| C3, C4 | [0402CG150J500NT](https://jlcpcb.com/partdetail/C1548) | 0402, 15 pF, 50 V C0G ±5% |
| All 10 µF | [CL21A106KAYNNNE](https://jlcpcb.com/partdetail/C15850) | 0805, 25 V X5R ±10% |
| All 22 µF | [CL21A226MAQNNNE](https://jlcpcb.com/partdetail/C45783) | 0805, 25 V X5R ±20% |
| C28 | [CL10A105KB8NNNC](https://jlcpcb.com/partdetail/C15849) | 0603, 1 µF, 50 V X5R ±10% |

C6, C7, C9 and C10 retain the specified 0402 4.7 µF part. The alternates preserve nominal value, package, dielectric and tolerance with equal or higher voltage ratings. Check effective capacitance under DC bias and available height before release.

## Reproduction

Run `python tools/bom.py` from the project root. It reads [design.json](../design.json) and the [dated catalog snapshot](../tools/sourcing.csv) offline. Refresh the snapshot before repricing. The [JLCPCB BOM guide](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad) describes the import columns. No upload or assembly validation was performed.
