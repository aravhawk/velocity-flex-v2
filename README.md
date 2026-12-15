# VELOCITY FLEX v2

VELOCITY FLEX is an RP2350-based flex flight computer for model rockets. The 43 × 41 mm board logs flight data on a two-layer polyimide circuit.

**Revision 3** passes ERC, DRC and schematic parity. Physical validation, supplier review and live DigiKey inventory confirmation are pending.

Two FR4-stiffened islands share an 8.5 mm static hinge. The [fit model](docs/fit.md) uses a 3 mm inside bend radius for BT-50 and 8 mm for BT-60. [Formed sections on page 3](fab/assembly.pdf) show the estimated fit in 24.8 mm and 41.6 mm bores. Use external protected 1S power and charge externally. The USB pads carry data and sense VBUS. See [changes from 2024 and revision 2](NOTES.md).

![KiCad render of VELOCITY FLEX](renders/3d.png)

## Fabrication and hand assembly

Arav Jain hand-assembled revision 3 from bare flex PCBs.

1. Review the [fabrication notes](docs/fabrication.md) with the fabricator. The two-layer board uses a 50 µm polyimide core, 0.19 mm nominal flex thickness, 0.40 mm rear FR4 stiffeners, 0.10/0.10 mm minimum trace/space and a 0.20 mm minimum drill.
2. Use the [Gerber ZIP](fab/velocity-flex-v2-gerbers.zip) with the **separate [rear stiffener Gerber](fab/velocity-flex-v2-B_FR4_0.40.gbr)** and [assembly drawing](fab/assembly.pdf). Confirm the bend and stiffener transitions before fabrication.
3. Source parts from the [DigiKey BOM](fab/BOM.csv). Use the Qty column for one board. Keep the board flat and supported while soldering, and check orientation against the drawing and [placement file](fab/CPL.csv).
4. Inspect the joints and check for shorts before applying power. Verify the fit on a coupon before forming the hinge once, with components facing inward and both islands flat.

## Previous version

[VELOCITY FLEX 2350 v1 on Flux](https://www.flux.ai/aravhawk/velocity-flex-2350~q0) · [v1 schematic](https://www.flux.ai/aravhawk/velocity-flex-2350~q0/schematic)

## Open the design

Open [velocity-flex-v2.kicad_pro](velocity-flex-v2.kicad_pro) in KiCad 9, then launch the Schematic Editor or PCB Editor. Keep the project directory intact so KiCad can find the local symbols, footprints, and 3D models.

## Repository layout

- The root contains the KiCad project, schematic, board, and design rules. Local libraries and models live in `VF.kicad_sym`, `VF.pretty/`, and `models/`.
- [fab/](fab/) contains the [Gerber archive](fab/velocity-flex-v2-gerbers.zip), [rear stiffener layer](fab/velocity-flex-v2-B_FR4_0.40.gbr), [DigiKey BOM](fab/BOM.csv), [placement CSV](fab/CPL.csv), assembly drawing, and netlist.
- [docs/](docs/) includes the [schematic PDF](docs/velocity-flex-v2-schematic.pdf), [fabrication notes](docs/fabrication.md), [tube fit](docs/fit.md), [electrical details](docs/electrical.md), [sourcing notes](docs/sourcing.md) and the [JLC quote specification](docs/quote.md).
- [tools/](tools/) contains design and export scripts. [reports/](reports/) and [renders/](renders/) contain check results and board images.
- [Top](renders/top.png), [bottom](renders/bottom.png) and [perspective](renders/3d.png) show the flat board before adding rear stiffeners and wiring. Some models are approximate.
- The [export audit](reports/export.txt) includes the totals from [priced.csv](fab/priced.csv), hinge checks and signal lengths.

## Rebuild

Run with KiCad 9.0.8, its matching Python pcbnew bindings, the KiCad 9 model library and the packages in [requirements.txt](requirements.txt). The project libraries and custom VRML models are local. Set KICAD_CLI and KICAD_PYTHON to executable paths if needed. The default executables are kicad-cli and python3.

```bash
tools/release.sh
tools/render.sh
```

The first command rewrites the schematic and layout from [design.json](design.json), [placement](tools/placement.py), [fixed routing](tools/fixed.py), [reviewed routes](tools/routes.txt) and [stitching](tools/stitches.txt). It exports plots only after ERC, netlist comparison and DRC pass. The final audit checks the generated coverlay, via and bend restrictions, BOM counts, placement and archive. Timestamps and KiCad UUIDs can change. Save manual edits separately before regeneration. The sourcing snapshot is offline and time-sensitive.

The optional land generators are [lands.py](tools/lands.py) and [logger_footprints.py](tools/logger_footprints.py). Regenerating stock-derived lands requires KICAD9_FOOTPRINT_DIR. [models.py](tools/models.py) builds the custom package illustrations. The development [router](tools/router.cpp) reads pad groups from [prepare.py](tools/prepare.py) and writes candidate paths under build. The released routing includes manual corrections and stays separate.

## Licenses

The hardware design, KiCad files, Gerbers, other fabrication outputs, and documentation use [CERN-OHL-P-2.0](LICENSE). Scripts and other code use the [MIT License](LICENSE-MIT).
