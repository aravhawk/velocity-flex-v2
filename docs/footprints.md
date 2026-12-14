# Logger footprints for KiCad 9

Run `python3 tools/logger_footprints.py` from the project root to regenerate these seven files in `VF.pretty`. The script reads values and MPNs from `design.json`. Dimensions below are millimetres on the component side with +X right and +Y down, before placement rotation. The dot on F.SilkS marks IC pin 1. References and values are hidden on F.Fab. Courtyards cover the component and lands. Leave separate space for the wire harness.

## Routing and assembly

- **J1–J3** are etched ENIG pads without paste. Pins run left to right in the top view. J1 has four 1.00 × 1.70 pads on 1.80 pitch, J2 two 2.00 × 2.60 pads on 3.00 pitch and J3 nine 0.85 × 1.30 pads on 1.60 pitch. Support the board while probing and strain-relieve any wires.
- **U4** has an all-copper-layer keepout over the integral antenna, X ±6.6 and Y −8.3 to −2.9. Prefer antenna overhang beyond the host board. Check the surrounding enclosure, battery and board clearance against [Espressif's placement guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html). The keepout covers only the antenna itself. Connect all nine pad 49 islands and corner grounds. Thermal vias and ground stitching are board-level work.
- **U5 and U6** belong on a flat, supported area outside the bend zone. Keep unrelated copper routing and vias out from beneath the sensors. U5 needs 0.15 clearance between adjacent pads. The final plot groups closely spaced windows with a 0.50 minimum retained web. Check registration with the supplier. U6 uses a single 2.2 square F.Mask opening with separate paste apertures. Keep the exposed area free of stray copper, adhesives and coating and keep the pressure port clear.
- **U2** needs heat spreading into ground copper. No holes are embedded in the lands. Review via locations, fill or tenting and stencil thickness with the assembler. The illustrated TI via arrays are separate from the copper and paste geometry.

## Modules, sensors and power

| Ref | Source and pin 1 | Geometry |
| --- | --- | --- |
| U4 | [Espressif ESP32-C3-MINI-1, Figs. 3-1 and 11-1](https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf) and [vendor KiCad coordinates](https://github.com/espressif/kicad-libraries/blob/main/footprints/Espressif.pretty/ESP32-C3-MINI-1.kicad_mod). Pin 1 at (−5.9, −1.3), below corner 53. | Body 13.2 × 16.6 centred on origin, antenna up. 48 lands 0.4 × 0.8 on 0.8 pitch. Corner pads 50–53 are 0.7 square. Pad 49 has nine 1.45 squares on 1.975 pitch centred at (0, 2.7), upper left chamfered. |
| U5 | [ST LSM6DSO32X](https://www.st.com/resource/en/datasheet/lsm6dso32x.pdf) and [TN0018 §3.7](https://www.st.com/resource/en/technical_note/tn0018-surface-mounting-guidelines-for-mems-sensors-in-an-lga-package-stmicroelectronics.pdf). Pin 1 upper left on left edge. | 3 × 2.5 LGA. Nominal 0.475 × 0.25 contacts enlarged by 0.1 in each dimension. Four per side at X ±1.1625 and three at top and bottom at Y ±0.9125. Pitch 0.5. |
| U6 | [Bosch BMP581, Figs. 23, 30 and 32](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf). Pin 1 upper right on top edge in Fig. 23 orientation. | 2 × 2 LGA. Fig. 32 bottom view mirrored and rotated to match Fig. 23 top view. Lands 0.325 radially × 0.30 tangentially, 1.525 between opposite rows and 0.5 pitch. |
| U2 | [TI TPS63020/21 DSJ, drawing 4210895-2/E](https://www.ti.com/lit/ds/symlink/tps63021.pdf). Pin 1 upper left on left edge. | 3 × 4 VSON, 0.60 × 0.24 oval lands, 0.5 pitch, 2.8 row spacing. EP 15 is one PGND polygon with 1.58 × 2.85 core and eight 0.20 fingers spanning 4.4 overall. Four 0.66 × 1.25 and eight 0.20 × 0.85 stencil windows. |

## Checks and models

KiCad 9.0.8 checks every footprint against the resolved netlist. The project uses local VRML envelopes for U1, U4, U6 and L2. Other 3D references are stock KiCad models, including generic packages for U2 and U5. The render illustrates placement. Use the component drawings for fit and the copper and paste Gerbers for manufacturing.

## Board-specific adaptations

[lands.py](../tools/lands.py) starts from KiCad 9 footprint libraries. L1 pad 1 is the **left, dotted 1V1 end** in this view. Pad 2 faces VREG_LX. See [Raspberry Pi Minimal R4-S1](https://pip.raspberrypi.com/documents/RP-010328-CA). The generic L1 model has no winding information. C6 and C7 use 0.45 × 0.55 lands at 1.17 pitch for switch-node clearance. Q2 keeps its outside toes and use shorter inside ends to retain the coverlay web. Confirm the adjusted lands and stencil with assembly engineering.

The KiCad footprints derive in part from the [KiCad libraries](https://www.kicad.org/libraries/license/) under CC BY-SA 4.0 with the KiCad library exception. Original names appear in the generators.
