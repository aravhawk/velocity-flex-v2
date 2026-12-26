# VELOCITY FLEX v2

VELOCITY FLEX is an RP2350-based flex flight computer for model rockets. The 43 × 41 mm board logs flight data on a two-layer polyimide circuit.

**Revision 4** is the five-board fabrication release. [ERC](reports/erc.rpt), [DRC and parity](reports/drc.rpt) and the [manufacturing file checks](reports/export.txt) pass. The hardware has yet to be tested. Confirm the grouped coverlay openings, stiffener placement and bend with the fabricator. Check one assembly before populating the rest.

Two rear FR4 plates leave an 8.5 mm static hinge. The [fit model](docs/fit.md) and [formed sections](fab/assembly.pdf) use R3 for BT-50 (24.8 mm bore) and R8 for BT-60 (41.6 mm). Use a protected 1S pack with an external disconnect and charger. The USB pads carry data and sense VBUS. [Revision history](NOTES.md) · [First-board checks](docs/electrical.md)

![KiCad render of VELOCITY FLEX](renders/3d.png)

## Fabrication and hand assembly

1. Use the [quote sheet](docs/quote.md) and [fabrication notes](docs/fabrication.md). Two 18 µm copper layers sandwich a 25 µm PI core. Each face has 12.5 µm yellow PI and 15 µm adhesive. Specify ENIG 1U, approximately 0.12 mm flex and 0.40 mm rear FR4.
2. Supply the [Gerber and drill ZIP](fab/velocity-flex-v2-gerbers.zip), **separate [stiffener Gerber](fab/velocity-flex-v2-B_FR4_0.40.gbr)** and [assembly drawing](fab/assembly.pdf). Include one 0.10 mm top stencil using the supplied paste layer.
3. Follow the [sourcing notes](docs/sourcing.md) and [priced BOM](fab/priced.csv). Verify A4 silicon for U1 and the winding dot on L1. Compare [placements](fab/CPL.csv) to the [land patterns](docs/footprints.md) and drawing.
4. Support the board flat during printing and reflow. Inspect the hidden joints and test on a current-limited supply. Qualify a coupon, then form once with parts inward. Test installed radio range and sensor offsets.

## Previous version

[VELOCITY FLEX 2350 v1 on Flux](https://www.flux.ai/aravhawk/velocity-flex-2350~q0) · [v1 schematic](https://www.flux.ai/aravhawk/velocity-flex-2350~q0/schematic)

## Open the design

Open [velocity-flex-v2.kicad_pro](velocity-flex-v2.kicad_pro) in KiCad 9, then launch the Schematic Editor or PCB Editor. Keep the project directory intact so KiCad can find the local symbols, footprints, and 3D models.

## Repository layout

- The root contains the KiCad project, schematic, board, and design rules. Local libraries and models live in `VF.kicad_sym`, `VF.pretty/`, and `models/`.
- [fab/](fab/) contains the [Gerber archive](fab/velocity-flex-v2-gerbers.zip), [rear stiffener layer](fab/velocity-flex-v2-B_FR4_0.40.gbr), [LCSC BOM](fab/BOM.csv), [placement CSV](fab/CPL.csv), assembly drawing, and netlist.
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

The first command rewrites the schematic and layout from [design.json](design.json), [placement](tools/placement.py), [fixed routing](tools/fixed.py), [reviewed routes](tools/routes.txt) and [stitching](tools/stitches.txt). It exports plots only after ERC, netlist comparison and DRC pass. The final audit checks the generated coverlay, via and bend restrictions, BOM counts, placement and archive. Timestamps and KiCad UUIDs can change. Save manual edits separately before regeneration. Regeneration uses the dated [LCSC snapshot](tools/lcsc.csv) offline. Refresh prices and stock before buying.

Run `python3 -m unittest discover` with the same KiCad setup and a C++20 compiler (`CXX`, default `c++`). The tests rebuild in a temporary copy and leave the project files untouched.

The optional land generators are [lands.py](tools/lands.py) and [logger_footprints.py](tools/logger_footprints.py). Regenerating stock-derived lands requires KICAD9_FOOTPRINT_DIR. [models.py](tools/models.py) builds the custom package illustrations. The development [router](tools/router.cpp) reads pad groups from [prepare.py](tools/prepare.py) and writes candidate paths under build. The released routing includes manual corrections and stays separate.

## Licenses

The hardware design, KiCad files, Gerbers, other fabrication outputs, and documentation use [CERN-OHL-P-2.0](LICENSE). Scripts and other code use the [MIT License](LICENSE-MIT).
