# Logger footprints for KiCad 9

Run `python3 tools/logger_footprints.py` from the project root to regenerate these seven files in `VF.pretty`. The script reads values and MPNs from `design.json`. Dimensions below are millimetres on the component side with +X right and +Y down, before placement rotation. Use the red pad-1 marks on [assembly page 2](../fab/assembly.pdf). References and values are hidden on F.Fab. Courtyards cover the component and lands. Leave separate space for the wire harness.

## Routing and assembly

- **J1–J3** are etched ENIG pads without paste. Pins run left to right in the top view. J1 has four 1.00 × 1.70 pads on 1.80 pitch, J2 two 2.00 × 2.60 pads on 3.00 pitch and J3 nine 0.85 × 1.30 pads on 1.60 pitch. Support the board while probing and strain-relieve any wires.
- **U4** has an all-copper-layer keepout over the integral antenna, X ±6.6 and Y −8.3 to −2.9. Prefer antenna overhang beyond the host board. Check the surrounding enclosure, battery and board clearance against [Espressif's placement guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html). The keepout covers only the antenna itself. Connect all nine pad 49 islands and corner grounds. Nine covered vias surround the centre array on the PCB.
- **U5 and U6** belong on a flat, supported area outside the bend zone. Keep unrelated copper routing and vias out from beneath the sensors. U5 needs 0.15 clearance between adjacent pads. The final plot groups closely spaced windows with a 0.50 minimum retained web. Check registration with the supplier. U6 uses a single 2.2 square F.Mask opening with separate paste apertures. Keep the exposed area free of stray copper, adhesives and coating and keep the pressure port clear.
- **U2** needs heat spreading into ground copper. No holes are embedded in the lands. Four covered vias sit just beyond the PGND fingers. Review the return path and stencil thickness with the assembler. The illustrated TI via arrays are separate from the copper and paste geometry.

## Modules, sensors and power

| Ref | Source and pin 1 | Geometry |
| --- | --- | --- |
| U4 | [Espressif ESP32-C3-MINI-1, Figs. 3-1 and 11-1](https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf) and [vendor KiCad coordinates](https://github.com/espressif/kicad-libraries/blob/main/footprints/Espressif.pretty/ESP32-C3-MINI-1.kicad_mod). Pin 1 at (−5.9, −1.3), below corner 53. | Body 13.2 × 16.6 centred on origin, antenna up. 48 lands 0.4 × 0.8 on 0.8 pitch. Corner pads 50–53 are 0.7 square. Pad 49 has nine 1.45 squares on 1.975 pitch centred at (0, 2.7), upper left chamfered. |
| U5 | [ST LSM6DSO32X](https://www.st.com/resource/en/datasheet/lsm6dso32x.pdf) and [TN0018 §3.7](https://www.st.com/resource/en/technical_note/tn0018-surface-mounting-guidelines-for-mems-sensors-in-an-lga-package-stmicroelectronics.pdf). Pin 1 upper left on left edge. | 3 × 2.5 LGA. Nominal 0.475 × 0.25 contacts enlarged by 0.1 in each dimension. Four per side at X ±1.1625 and three at top and bottom at Y ±0.9125. Pitch 0.5. |
| U6 | [Bosch BMP581, Figs. 23, 30 and 32](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf). Pin 1 upper right on top edge in Fig. 23 orientation. | 2 × 2 LGA. Fig. 32 bottom view mirrored and rotated to match Fig. 23 top view. Lands 0.325 radially × 0.30 tangentially, 1.525 between opposite rows and 0.5 pitch. |
| U2 | [TI TPS63020/21 DSJ, drawing 4210895-2/E](https://www.ti.com/lit/ds/symlink/tps63021.pdf). Pin 1 upper left on left edge. | 3 × 4 VSON, 0.60 × 0.24 oval lands, 0.5 pitch, 2.8 row spacing. EP 15 is one PGND polygon with 1.58 × 2.85 core and eight 0.20 fingers spanning 4.4 overall. Four 0.66 × 1.25 and eight 0.20 × 0.85 stencil windows. |

## Stencil and package cross-check

Specify the supplied top paste plot on a 0.10 mm stainless stencil. Retain these local reductions without a second blanket shrink. Align to the actual copper, support the flat board fully and inspect underside joints by X-ray. The [release check](../tools/check.py) checks flash locations from the plotted Gerber, including the unnumbered thermal windows. The [CPL](../fab/CPL.csv) uses the zero orientations described here.

| Part | Top-view check and deliberate departures |
| --- | --- |
| U1 | [RP2350A QFN-60](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), 7 × 7, pitch 0.40, pin 1 on the left at (−3.45, −2.8). Lands 0.20 × 0.80, between the lengths in the 0.875 land drawing and the 0.70 Minimal layout. EP 61 is 3.40 square, grounded. Nine round-cornered 0.91 square paste windows print about 61% of the EP. |
| U2 | The 12 windows above cover about 81% of the PGND polygon. Separate peripheral apertures match the ovals. No drill enters the copper lands. Inspect for bridges and voids. |
| U4 | The nine central tiles now have a 0.125 inset per side, yielding 1.20 squares with the chamfer preserved on one. About 68% paste by area limits floating. Edge and corner openings are 1:1. With 180° placement the antenna points to the bottom edge. |
| U5 | [ST TN0018 §§3.2, 3.3 and 3.10](https://www.st.com/resource/en/technical_note/tn0018-surface-mounting-guidelines-for-mems-sensors-in-an-lga-package-stmicroelectronics.pdf) calls for 70–90% stencil area. Openings 0.5175 × 0.315 give 81%. Keep vias and top routing out of the centre. Reverse-side signal routing is permitted. The installed pin 1 is upper right. |
| U6 | Ten 1:1 windows leave 0.20 between neighbours. No centre pad. The large coverlay opening clears the sensor underside. No rear signal traces or vias under the body. Avoid washing the port or ultrasonic cleaning. |
| U3 | [Winbond SI package](https://datasheet.lcsc.com/datasheet/pdf/d009d960f1daec6149edaa35b7dae856.pdf), wide SOIC-8, 1.27 pitch, 1.625 × 0.65 lands on 7.175 row centres. Pin 1 on left at top in the library, lower left on the board. |
| D1–D3 | SOD-523, pin 1 cathode on left in library. [WILLSEMI p. 5](https://datasheet.lcsc.com/datasheet/pdf/a38fdf34ad98d829821e945a5e7b13ef.pdf) data lands 0.60 × 0.70 on 1.40 centres. [TECH PUBLIC p. 4](https://datasheet.lcsc.com/datasheet/pdf/4572707352269a9bd0509d56cc414297.pdf) VBUS lands 0.60 × 0.80 on 1.70 centres. Install D1 and D3 bands left and D2 band right. |
| U8 | [TI DBV-5](https://www.ti.com/lit/ds/symlink/tmux1101.pdf) uses 0.95 pitch, 1.325 × 0.60 lands and 2.275 between rows. Pin 1 upper left, middle right lead omitted. |
| Q1, Q2 | [P-channel](https://datasheet.lcsc.com/datasheet/pdf/fee353dd1e9e0bc90b295f14f381aa4c.pdf) and [N-channel](https://datasheet.lcsc.com/datasheet/pdf/130876b936da464599428c58fd8de8f6.pdf) SOT-23. Gate upper left, source lower left, drain right. Left pin spacing 1.90. Lands 1.375 × 0.60 on 1.975 row centres. |
| Y1 | [Abracon ABM8-272-T3](https://datasheet.lcsc.com/datasheet/pdf/d5520a242c89eeaef42f6496027f72da.pdf), pin 1 lower left, installed upper left. Library lands 1.40 × 1.20 on 2.20 × 1.70 centres retain the 0.50 inner gap and extend 0.10 outward from the supplier's 1.40 × 1.10 on 2.20 × 1.60 centres. |
| L1, L2 | [Abracon](https://datasheet.lcsc.com/datasheet/pdf/0ca6a1bbc70fd13a89f7695ff7dd8558.pdf) L1 uses the Pi reference lands 0.70 × 1.70 on 1.40 centres. [Coilcraft XGL4020](https://www.coilcraft.com/getmedia/76c9c081-4945-4c85-9129-9356e1ad6734/xgl4020.pdf) uses 0.98 × 3.40 on 2.37 centres. |
| Indicators | [Broadcom HSMH-H170](https://datasheet.lcsc.com/datasheet/pdf/1d12b52da4d81df1f9d803895d1bb35d.pdf) 0805. Lands 0.975 × 1.40 on 1.875 centres. Pin 1 is the cathode, left in the library and down towards the white bar when installed. |
| Resistors and MLCCs | 0402 resistors use 0.54 × 0.64 on 1.02 centres. Standard 0402, 0603 and 0805 capacitors use 0.56 × 0.62, 0.90 × 0.95 and 1.00 × 1.45 on 0.96, 1.55 and 1.90 centres respectively. See C6/C7 below and [specific supplier packages](../fab/priced.csv). |

## Checks and models

KiCad 9.0.8 checks every footprint against the resolved netlist. The project uses local VRML envelopes for U1, U4, U6 and L2. Other 3D references are stock KiCad models, including generic packages for U2 and U5. The render illustrates placement. Use the component drawings for fit and the copper and paste Gerbers for manufacturing.

## Board-specific adaptations

[lands.py](../tools/lands.py) starts from KiCad 9 footprint libraries. L1 pad 1 is the **left, dotted 1V1 end** in this view. Pad 2 faces VREG_LX. See [Raspberry Pi Minimal R4-S1](https://pip.raspberrypi.com/documents/RP-010328-CA). The generic L1 model has no winding information. C6 and C7 use [0603 capacitors](https://www.lcsc.com/product-detail/C19666.html) on 0.60 × 0.80 lands at 1.32 pitch. The 0.72 inner gap leaves a 0.52 coverlay bridge over VREG_LX. Nominal body overlap is 0.44 per end, up from 0.14 with the smaller package. Q1 and Q2 keep their outside toes and use shorter inside ends to retain the coverlay web. Confirm the adjusted lands and stencil with assembly engineering.

The KiCad footprints derive in part from the [KiCad libraries](https://www.kicad.org/libraries/license/) under CC BY-SA 4.0 with the KiCad library exception. Original names appear in the generators.
