# Fabrication review · revision 3

Use the [five-unit bare flex specification](quote.md) and page 1 of the [mechanical drawing](../fab/assembly.pdf). The rear reinforcement Gerber is separate from the copper ZIP. Do not omit it. The blank bottom mask plot specifies intact rear coverlay.

## Flex process

The [JLCPCB flexible PCB capability table](https://jlcpcb.com/capabilities/flex-pcb-capabilities/) was checked 14 December 2026. Values are in mm unless marked otherwise.

| Feature | Published process | Selection |
| --- | --- | --- |
| Layers and PI | 1, 2 or 4 copper layers. With 25 µm core, single layer 0.07/0.11, double 0.11/0.12/0.20. With 50 µm core, single 0.12, double 0.19. Four layers 0.20 to 0.45 in 0.05 steps. | Two copper layers on 50 µm PI, 0.19 nominal. |
| Copper width and gap | 12 µm copper 3/3 mil regular, 2/2 extreme. 18 µm 3.5/3.5 mil. 35 µm 4/4 mil. | 18 µm each side, 0.10/0.10 minimum, 0.15 default track. |
| Vias | Regular drill/land 0.30/0.55. Two-layer extreme 0.10/0.30 extra cost, four-layer extreme 0.15/0.35. Diameter difference at least 0.20, preferably 0.25. | 0.30/0.60 and dense 0.20/0.45. Minimum ring 0.125. Confirm price tier for dense vias. |
| Component holes | Holes 0.10–6.50, ±0.08. PTH annulus 0.18 absolute, 0.25 recommended. Plated slot width ≥0.50. | No component holes or slots. |
| Clearance | Via ring to trace 0.10, exposed pad to trace 0.15, NPTH to copper 0.20, outline and routed slots to copper 0.30. Laser outline tolerance ±0.10. | Project minima and custom rules apply. |
| Coverlay | Yellow, black, white or transparent. For 50 µm PI use 25 µm PI plus 25 µm adhesive per face. For 25 µm PI and 0.5 oz use 12.5 µm PI plus 15 µm adhesive. | Yellow. 0.10 expansion per side, 0.50 retained bridge, 0.15 opening to unrelated traces. Tented vias. |
| Finish and legend | ENIG 1 or 2 µin. Legend height 1.0, stroke and pad gap 0.15 minimum. | 2 µin ENIG, white top legend. |
| Reinforcement | PI 0.10/0.15/0.20/0.225/0.25. FR4 0.10/0.20/0.40/0.60/0.80/1.0/1.2/1.6. Stainless steel 0.10/0.20/0.30. | Rear FR4 0.40, two islands. Check edge chipping, bond thickness and flatness. |

The nominal stack totals 186 µm before finish, legend and tolerances. Each supported island is approximately 0.59 mm overall. Check actual thickness and stiffener registration against the adhesive process.

## Mechanical review

The [fit model](fit.md) assumes a single static installation. The bare strip runs from X 18 to 26.50. Thirteen front tracks run over it with tangent arc pairs and straight entry and exit. They carry six returns, 3V3, battery sense and its enable, radio UART and two radio controls. The back is clear. The nearest via or pad edge is 0.625 mm back from the hinge. Tapers are confined to supported areas.

The [JLC bend guidance](https://jlcpcb.com/blog/flex-pcb-bend-radius) and capabilities table inform the provisional R3 lower bound. At the 24.8 mm pose, only 0.5 mm of flat lead remains at each end. Confirm static bend angle, copper type, transition support and springback with a coupon before fitting. Use no repeated bending.

ST2 ends at Y 34.35, 0.20 mm beyond the last land and 0.10 mm before the antenna exclusion. Confirm bonding registration. Keep the antenna end flat. The folded processor island may obstruct the antenna in a small bore. Evaluate [Espressif clearance guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html) and test installed radio performance with the harness and cell. The dimensional fit cannot establish radio range.

## Limits of checks

[ERC](../reports/erc.rpt) and [DRC with parity](../reports/drc.rpt) pass without warnings, errors or individual exclusions. The [export audit](../reports/export.txt) checks plotted webs, via covering, unrelated trace, via and teardrop clearance, support and the archive. Closely spaced lands share coverlay windows. Obtain supplier review for exposed necks in shared openings, pour edges, C6/C7 and thermal lands, registration, paste transfer and inspection. A clean CAD report does not qualify the assembly.
