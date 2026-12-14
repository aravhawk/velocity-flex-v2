# VELOCITY FLEX

VELOCITY FLEX is an RP2350-based flex flight computer for model rockets. The 43 × 80 mm board logs flight data on a two-layer polyimide circuit.

**Status** — The design has not yet been validated on a physical prototype.

![KiCad render of VELOCITY FLEX](renders/3d.png)

## Open the design

Open [velocity-flex-v2.kicad_pro](velocity-flex-v2.kicad_pro) in KiCad 9, then launch the Schematic Editor or PCB Editor. Keep the project directory intact so KiCad can find the local symbols, footprints, and 3D models.

## Repository layout

- The root contains the KiCad project, schematic, board, and design rules. Local libraries and models live in `VF.kicad_sym`, `VF.pretty/`, and `models/`.
- [fab/](fab/) contains the [Gerber archive](fab/velocity-flex-v2-gerbers.zip), stiffener layer, bill of materials, component placement CSV, assembly drawing, and netlist.
- [docs/](docs/) includes the [schematic PDF](docs/velocity-flex-v2-schematic.pdf), [fabrication notes](docs/fabrication.md), electrical details, and sourcing notes.
- [tools/](tools/) contains design and export scripts. [reports/](reports/) and [renders/](renders/) contain check results and board images.

## Licenses

The hardware design, KiCad files, Gerbers, other fabrication outputs, and documentation use [CERN-OHL-P v2](LICENSE). Scripts and other code use the [MIT License](LICENSE-MIT).
