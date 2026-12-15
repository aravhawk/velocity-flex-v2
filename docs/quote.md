# JLCPCB quote sheet · rev 4, five flex boards and one stencil

Use the [public flex quote form](https://cart.jlcpcb.com/quote) with the following settings. This is a quote specification. No file was submitted and no price or lead time is guaranteed.

| Field | Selection |
| --- | --- |
| Service | Flex PCB, one design, 5 individual units, no JLC assembly |
| Finished outline | 43.00 × 41.00 mm, R1.50 corners, laser cut. Single PCB, no customer panel or breakaway rails. |
| Stack | Two 18 µm copper layers (0.5 oz), 25 µm polyimide core. Nominal 0.12 mm finished flex. Request high-ductility rolled annealed copper if available and confirm R3 static suitability. |
| Coverlay and finish | Yellow PI on both faces, 12.5 µm film plus 15 µm adhesive each. White top legend, ENIG 1U (1 µin), no shield film. |
| Routing | 0.10/0.10 mm minimum trace/space. Copper to outline ≥0.30 mm. Plated vias only, 0.20/0.45 and 0.30/0.60 mm drill/land. Minimum radial ring 0.125 mm. Cover both sides. Confirm small-drill cost tier. |
| ST1 | Bottom 0.40 mm FR4. X 0.30–18.00, Y 0.30–40.70, R1.20. |
| ST2 | Bottom 0.40 mm FR4. X 26.50–42.70, Y 0.30–34.35, R0.85. |
| Exclusions | No stiffener, vias, components or copper fill at X 18–26.50. No host copper or backing at X ≥26.50 and Y ≥34.45. |
| Test | Flying probe electrical test. Request review of grouped openings, registration, coverlay over vias and stiffener bond. |
| Stencil | For hand placement and reflow, request **one non-framework (frameless) top stencil**, laser-cut stainless, 0.10 mm, single-up. No bottom stencil. Include it in the total. Use the supplied top paste file without another global reduction. |

Coordinates are millimetres looking at the component side from the upper left, X right and Y down. Supply the [Gerber and drill archive](../fab/velocity-flex-v2-gerbers.zip), [separate rear stiffener layer](../fab/velocity-flex-v2-B_FR4_0.40.gbr) and [mechanical drawing](../fab/assembly.pdf) together when requesting a quote. Select FR4 explicitly. The rear drawing is registered to the copper in top view. Dark means material.

The single-board paste Gerber omits J1–J3. Use an alignment carrier that supports the two rear plates and the intervening strip during printing and reflow. QFN, LGA and module underside joints need paste transfer and reflow. A soldering iron alone cannot reach them. Inspect hidden joints before use. If panel delivery becomes necessary, agree on rails, tab locations away from the hinge, fiducials and matching stencil artwork first.

See [JLC flex capabilities](https://jlcpcb.com/capabilities/flex-pcb-capabilities/), [stencil ordering](https://jlcpcb.com/help/article/how-to-order-a-stencil) and [manufacturing checks](fabrication.md).
