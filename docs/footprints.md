# Logger footprints for KiCad 9

Run `python3 tools/logger_footprints.py` from the project root to regenerate these 12 files in `VF.pretty`. The script reads values and MPNs from `design.json`. Dimensions below are millimetres on the component side with +X right and +Y down, before placement rotation. The dot on F.SilkS marks pin 1 or A1. References and values are hidden on F.Fab. Courtyards cover the component and lands. Leave separate space for mating, actuation and cable bends.

## Routing and assembly

- **J1** needs local mechanical support. Molex specifies 0.8 board thickness. Confirm the assembled flex and stiffener thickness, slot plating, locator routing and backside clearance for protruding stakes with the fabricator. The footprint does not define the stiffener. Support the other connectors and switches against insertion and actuation forces as well.
- **U4** has an all-copper-layer keepout over the integral antenna, X ±6.6 and Y −8.3 to −2.9. Prefer antenna overhang beyond the host board. Check the surrounding enclosure, battery and board clearance against [Espressif's placement guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html). The keepout covers only the antenna itself. Connect all nine pad 49 islands and corner grounds. Thermal vias and ground stitching are board-level work.
- **U5 and U6** belong on a flat, supported area outside the bend zone. Keep unrelated copper routing and vias out from beneath the sensors. U5 needs 0.15 clearance between adjacent pads. The final plot groups closely spaced windows with a 0.50 minimum retained web. Check registration with the supplier. U6 uses a single 2.2 square F.Mask opening with separate paste apertures. Keep the exposed area free of stray copper, adhesives and coating and keep the pressure port clear.
- **U2 and U7** need heat spreading into ground copper. No holes are embedded in the lands. Review via locations, fill or tenting and stencil thickness with the assembler. The illustrated TI via arrays are separate from the copper and paste geometry.

## Connectors

| Ref | Drawing and orientation | Geometry |
| --- | --- | --- |
| J1 | [Molex 2171820001 Rev B, sheet 2](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/217/217182/2171820001_sd.pdf) · [drawing mirror](https://www.rxelectronics.se/datasheet/55/2171820001.pdf). A1 upper left, B1 lower right. SH1–4 clockwise from upper left. | Vertical. Lands 0.30 × 0.87 at X ±0.25, ±0.75, ±1.25, ±2.75 and Y ±0.865. Plated slots 0.85 × 0.60 in 1.35 × 1.10 lands at (±2.4, ±2.15). Locators at X ±3.75, round Ø0.52 left and 0.72 × 0.52 slot right, both NPTH. Courtyard includes the pickup cap. |
| J2 | [JST PH SM4 top entry, pp. 1 and 3](https://s3.amazonaws.com/snapeda/datasheet/B2B-PH-SM4-TB_JST.pdf). Circuit 1 left. Verify battery lead polarity. | KiCad 9 JST PH B2B-PH-SM4-TB origin. Lands 1 × 5.5 at (±1, 0.5), two unnumbered 1.6 × 3 tabs at (±3.4, −1.75). Body centre (0, −1.75). |
| J3 | [Samtec FTSH DV Rev H, Fig. 1](https://suddendocs.samtec.com/prints/ftsh-1xx-xx-xxx-dv-xxx-footprint.pdf). Pin 1 lower left, odds along bottom. | Pitch 1.27, lands 0.74 × 2.79 at Y ±2.035. No alignment holes on the plain DV variant. |

## Modules, sensors and power

| Ref | Source and pin 1 | Geometry |
| --- | --- | --- |
| U4 | [Espressif ESP32-C3-MINI-1, Figs. 3-1 and 11-1](https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf) and [vendor KiCad coordinates](https://github.com/espressif/kicad-libraries/blob/main/footprints/Espressif.pretty/ESP32-C3-MINI-1.kicad_mod). Pin 1 at (−5.9, −1.3), below corner 53. | Body 13.2 × 16.6 centred on origin, antenna up. 48 lands 0.4 × 0.8 on 0.8 pitch. Corner pads 50–53 are 0.7 square. Pad 49 has nine 1.45 squares on 1.975 pitch centred at (0, 2.7), upper left chamfered. |
| U5 | [ST LSM6DSO32, Figs. 3 and 22](https://www.st.com/resource/en/datasheet/lsm6dso32.pdf) and [TN0018 §3.7](https://www.st.com/resource/en/technical_note/tn0018-surface-mounting-guidelines-for-mems-sensors-in-an-lga-package-stmicroelectronics.pdf). Pin 1 upper left on left edge. | 3 × 2.5 LGA. Nominal 0.475 × 0.25 contacts enlarged by 0.1 in each dimension. Four per side at X ±1.1625 and three at top and bottom at Y ±0.9125. Pitch 0.5. |
| U6 | [Bosch BMP581, Figs. 23, 30 and 32](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf). Pin 1 upper right on top edge in Fig. 23 orientation. | 2 × 2 LGA. Fig. 32 bottom view mirrored and rotated to match Fig. 23 top view. Lands 0.325 radially × 0.30 tangentially, 1.525 between opposite rows and 0.5 pitch. |
| U2 | [TI TPS63020/21 DSJ, drawing 4210895-2/E](https://www.ti.com/lit/ds/symlink/tps63021.pdf). Pin 1 upper left on left edge. | 3 × 4 VSON, 0.60 × 0.24 oval lands, 0.5 pitch, 2.8 row spacing. EP 15 is one PGND polygon with 1.58 × 2.85 core and eight 0.20 fingers spanning 4.4 overall. Four 0.66 × 1.25 and eight 0.20 × 0.85 stencil windows. |
| U7 | [TI BQ24074 RGT0016C, drawing 4222419/E](https://www.ti.com/lit/ds/symlink/bq24074.pdf). Pin 1 upper left on left edge. | 3 × 3 VQFN, 0.60 × 0.24 lands with R0.05 corners, 0.5 pitch, 2.8 opposing centres. EP 17 is 1.68 square with 1.55 square paste. |

## Controls and sound

- **SW1, SW2** follow [E-Switch TL3315NF160Q P010337 Rev B](https://xonstorage.z8.web.core.windows.net/pdf/eswitch_tl3315nf160q_apr22_xonlink.pdf). The SPST schematic confirms 1–2 common on top and 3–4 common below. Pressing joins the rows. Pin 1 upper left. Stepped lands at (±2.225, ±1.75) have a 0.50 × 0.70 inner section and 0.20 × 1.10 outer ear.
- **SW3** follows [C&K TDA series, S terminal drawing and one-position table](https://www.littelfuse.com/assetdocs/littelfuse-ck-dip-tda-series-datasheet?assetguid=64af3702-c5de-4e46-848e-afcd91f9180f). Body width 2.4, lands 0.76 × 1.27 on 7.62 centres. Pin 1 below and ON toward the top by project convention.
- **BZ1** follows [Murata P37E, printed p. 20](https://www.murata.com/-/media/webrenewal/support/faqs/products/sound/sounder/char/sc0002/p37e.ashx?la=en) and KiCad's PKLCS1212E. Body 12 square, lands 1.2 × 4 at X ±5.6. Pin 1 left by convention. Keep the sound outlet clear.

## Checks and models

KiCad 9.0.8 loaded all 12 footprints and the unique numbered pad sets matched the project pin map. An isolated board with distinct nets per pin and the nine U4 pad 49 islands joined passed DRC at 0.15 clearance. This check excludes final routing, flex process qualification, mechanical fit and RF performance.

Stock STEP references use KICAD9_3DMODEL_DIR. J3 and U5 use generic header and LGA models. U2 and U7 use generic package envelopes whose underside details differ from the TI lands. The board uses project VRML envelopes for the missing models and several custom packages. See [models.py](../tools/models.py). Renders illustrate placement. Do not derive mechanical dimensions from them.


## Board-specific adaptations

[lands.py](../tools/lands.py) starts from KiCad 9 footprint libraries. L1 pad 1 is the **left, dotted 1V1 end** in this view. Pad 2 faces VREG_LX. See [Raspberry Pi Minimal R4-S1](https://pip.raspberrypi.com/documents/RP-010328-CA). The generic L1 model has no winding information. C6 and C7 use 0.45 × 0.55 lands at 1.17 pitch for switch-node clearance. Q1 and Q2 keep their outside toes and use shorter inside ends to retain the coverlay web. Confirm the adjusted lands and stencil with assembly engineering. J1 includes two locator openings and four through-plated shell slots. Check solder access after bonding.

The KiCad footprints derive in part from the [KiCad libraries](https://www.kicad.org/libraries/license/) under CC BY-SA 4.0 with the KiCad library exception. Original names appear in the generators.
