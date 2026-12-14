# Fabrication and release review

**Engineering prototype.** Electrical and geometric checks passed in KiCad 9.0.8. Supplier approval, enclosure fit, assembly registration, functional tests and environmental qualification remain open. See [quote and eligibility](quote.md).

## Files and orientation

- [Gerbers and Excellon](../fab/velocity-flex-v2-gerbers.zip) contain top and bottom copper and coverlay, top paste and legend, profile and separate plated and non-plated drill files. Use the profile centreline for 43 × 80 mm. The artwork is one unit with R2 corners.
- Supply [rear reinforcement artwork](../fab/velocity-flex-v2-B_FR4_0.60.gbr) separately with [assembly and dimension drawings](../fab/assembly.pdf). Dark areas are 0.60 mm FR4, clear areas are cutouts. The drawing and Gerber show the back through the top. Do not mirror the file. User.1 outlines reinforcement and User.2 locates the bend and antenna. The filled Gerber controls the cutouts.
- [BOM](../fab/BOM.csv) and [CPL](../fab/CPL.csv) cover top assembly only. Gerbers, drill and CPL use mm from lower left, Y up. Rotations are KiCad degrees counterclockwise. J2 pickup is shifted 1.75 mm toward the top from its contact origin. Compare every vendor rotation and polarity with the drawing before SMT. No JLC placement preview has been performed.
- RT1 is a remote hand-wired item without stencil paste. Include it separately using the [priced list](../fab/priced.csv). The board needs a fixture. Request supplier panelization with handling rails, tooling holes and fiducials added outside the supplied unit. Confirm rails, fiducials, tab positions and released outline on the factory panel.
- Use electrical testing, inspection of invisible joints and a separate DFM review. Do not substitute a rigid PCB stack or omit reinforcement.

## Flex process

The [JLCPCB flexible PCB capability table](https://jlcpcb.com/capabilities/flex-pcb-capabilities/) was checked 14 December 2026. Values are in mm unless marked otherwise.

| Feature | Published process | Selection |
| --- | --- | --- |
| Layers and PI | 1, 2 or 4 copper layers. With 25 µm core, single layer 0.07/0.11, double 0.11/0.12/0.20. With 50 µm core, single 0.12, double 0.19. Four layers 0.20 to 0.45 in 0.05 steps. | Two copper layers on 50 µm PI, 0.19 nominal. |
| Copper width and gap | 12 µm copper 3/3 mil regular, 2/2 extreme. 18 µm 3.5/3.5 mil. 35 µm 4/4 mil. | 18 µm each side, 0.10/0.10 minimum, 0.15 default track. |
| Vias | Regular drill/land 0.30/0.55. Two-layer extreme 0.10/0.30 extra cost, four-layer extreme 0.15/0.35. Diameter difference at least 0.20, preferably 0.25. | 0.30/0.60 and dense 0.20/0.45. Minimum ring 0.125. Confirm price tier for dense vias. |
| Component holes | Holes 0.10–6.50, ±0.08. PTH annulus 0.18 absolute, 0.25 recommended. Plated slot width ≥0.50. | Four USB shell slots 0.85 × 0.60, 0.25 annulus. NPTH locators 0.52 round and 0.72 × 0.52 obround. |
| Clearance | Via ring to trace 0.10, exposed pad to trace 0.15, NPTH to copper 0.20, outline and routed slots to copper 0.30. Laser outline tolerance ±0.10. | Project minima and custom rules apply. Mounting lands surround their own plated slots. |
| Coverlay | Yellow, black, white or transparent. For 50 µm PI use 25 µm PI plus 25 µm adhesive per face. For 25 µm PI and 0.5 oz use 12.5 µm PI plus 15 µm adhesive. | Yellow. 0.10 expansion per side, 0.50 retained bridge, 0.15 opening to unrelated traces. Tented vias. |
| Finish and legend | ENIG 1 or 2 µin. Legend height 1.0, stroke and pad gap 0.15 minimum. | 2 µin ENIG, white top legend. |
| Reinforcement | PI 0.10/0.15/0.20/0.225/0.25. FR4 0.10/0.20/0.40/0.60/0.80/1.0/1.2/1.6. Stainless steel 0.10/0.20/0.30. | Rear FR4 0.60, two islands. Check edge chipping, bond thickness and flatness. |

Stack from top down in µm is coverlay 25 PI + 25 adhesive, 18 copper, 50 PI, 18 copper, 25 adhesive + 25 PI. The material sum is 186 µm before finish, legend and tolerance. Reinforced thickness is about 0.79 mm. Confirm the 0.8 mm USB interface, plated slot tolerances, the six rear reliefs and access for soldering shell stakes. Inspect the [specific land patterns](footprints.md).

### Mechanical constraints

Coordinates here use the upper left looking down on the component side, Y increasing down. Reinforcement extends from X 0.5 to 42.5. Main Y 0.5–49.0 and radio Y 59.0–73.35. Keep the bend and its transitions free of joints and vias from Y 48–60. Form once at Y 54, R5 minimum, only within Y 50–58. Secure both islands. No repeated flexing. Four straight signal tracks cross with a 0.85 supply and four 0.60 returns. Rear diagonal hatch is 0.15 on 1.00 pitch. Tapered copper tabs reinforce selected land and via connections where clearance permits.

The antenna occupies the last 6.6 mm with no host copper or stiffener. The last module lands end at Y 73.10, leaving **0.25 mm** to the rear support edge. This is an exception to the proposed 1 mm setback at every stiffener edge. The 1 mm restriction applies to the two active bend transitions. Keep the antenna end flat. Confirm support registration and edge tolerances with JLC. Allow enclosure clearance per [Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html), including 15 mm free space where applicable, and test range with the battery and wiring installed.

### Limits of CAD checks

[ERC](../reports/erc.rpt) and [DRC including schematic parity](../reports/drc.rpt) have no warnings, errors or individual exclusions. Shared coverlay openings inside footprints are intentional. The [export audit](../reports/export.txt) checks both plotted coverlays, web width, pad centres, exposed via rings, and trace/via separation from windows without a matching net. It does not certify registration, exposed necks within common windows, copper fill edges, paste transfer or assembled solder bridges. Ask JLC to review grouped openings on fine-pitch parts, especially U1–U7 and J1, including the 0.4 mm QFN, and exposed copper between lands. Review C6/C7, thermal spreading, stencil apertures and via covering.
