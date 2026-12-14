# Budget for five units

USD, checked 14 December 2026 UTC. Prices exclude delivery, taxes, battery, harness, enclosure, firmware, test labour, attrition and minimum purchase quantities. No files were uploaded and no order was placed.

**Five bare boards — $87.08 displayed, 4–5 days indicated for standard fabrication.** The [public calculator](https://cart.jlcpcb.com/quote) was set to five individual 43 × 80 mm two-layer Flex boards, 50 µm core, 0.19 mm nominal, yellow coverlay, white legend, 0.5 oz ED copper, ENIG 2 µin, 0.60 mm FR4 stiffener and flying probe. The visible base, engineering, finish, gold and stiffener amounts added to $70.48. The displayed web price was $16.60 higher, matching the listed expedite increment. The breakdown did not establish whether it was applied. Budget the higher figure and verify timing, via tier and final DFM charges on quotation.

**Five assembled boards — approximately $439 total, or $88 each.** Flex PCBA required a Gerber upload for the final price. This estimate combines the calculator, the [published Standard PCBA rates](https://jlcpcb.com/help/article/pcb-assembly-price) and [dated stock and prices](sourcing.md). The calculator requested rails on four edges, one panel side of 79, 119 or 240 mm and the other at least 70 mm. A 79 × 90 mm individual-board quote under the same settings approximates the material area of a one-up panel with 18 mm side rails and 5 mm end rails. JLC lists at least four days for Standard assembly. Panel cost, fixture design, exact solder count, inspection count and final lead time remain unconfirmed.

| Item for five | Assumption | USD |
| --- | --- | ---: |
| Flex fabrication with rails | 79 × 90 mm area proxy | 91.03 |
| Parts | 520 fitted items plus five loose NTCs | 175.02 |
| Standard setup and stencil | One side, one design | 33.77 |
| Feeders | 40 groups × 1.53 | 61.20 |
| Placement | Approx. 423 joints × 5 × 0.0016 | 3.38 |
| X-ray | Six hidden-pad devices per board × 5 × 0.82 | 24.60 |
| Flex fixtures | Published 1–29 piece tier, two fixtures | 49.25 |
| Packing and placement confirmation | 0.51 + 0.45 | 0.96 |
| **Estimated total** | Rounded once using unrounded component and placement amounts | **439.22** |

The estimate allows for the loose NTC itself. Pack attachment, any manual USB shield work, tooling storage and supplier adjustments are extra. The [assembly capability page](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) and price table differ on fixture price. The table's batch fee is used here. This is a Standard-only estimate. The price comparison handling fee applies when both assembly services are offered.

**Eligibility remains open.** The anonymous calculator did not allow the aerospace selection. Its default category produced a budgeting figure only. Confirm whether JLC accepts this passive model-rocket application and which category applies before submitting any files.
