# Velocity Flex 2350 v2

A 43 × 80 mm passive RP2350A data logger on two-layer polyimide flex. The KiCad hardware is routed and checked. **Prototype hold** pending supplier review, lot confirmation, battery qualification and bench tests. See [changes from 2024](NOTES.md).

![KiCad perspective render](renders/3d.png)

## Design and manufacturing files

- [KiCad project](velocity-flex-v2.kicad_pro) · [Schematic PDF](docs/velocity-flex-v2-schematic.pdf) · [Electrical netlist](fab/velocity-flex-v2.net)
- [Gerber and drill ZIP](fab/velocity-flex-v2-gerbers.zip) · [Separate rear stiffener artwork](fab/velocity-flex-v2-B_FR4_0.60.gbr) · [Mechanical and assembly drawing](fab/assembly.pdf)
- [Assembly BOM](fab/BOM.csv) · [CPL](fab/CPL.csv) · [Priced BOM including manual RT1](fab/priced.csv) · [Sourcing](docs/sourcing.md) · [Five-unit estimate](docs/quote.md)
- [Fabrication rules and holds](docs/fabrication.md) · [Footprints](docs/footprints.md) · [Electrical review](docs/electrical.md)
- [ERC](reports/erc.rpt) · [DRC and parity](reports/drc.rpt) · [Export audit](reports/export.txt)
- [Top](renders/top.png) · [Bottom](renders/bottom.png) · [Perspective](renders/3d.png). The renders show the unformed FPC before rear stiffeners and harness installation. Some package models are approximate.

## Rebuild

Run with KiCad 9.0.8, its matching Python pcbnew bindings, the KiCad 9 model library and the packages in [requirements.txt](requirements.txt). The project libraries and custom VRML models are local. Set KICAD_CLI and KICAD_PYTHON to executable paths if needed. The default executables are kicad-cli and python3.

```bash
tools/release.sh
tools/render.sh
```

The first command rewrites the schematic and layout from [design.json](design.json), [placement](tools/placement.py), [fixed routing](tools/fixed.py), [reviewed routes](tools/routes.txt) and [stitching](tools/stitches.txt). It exports plots only after ERC, netlist comparison and DRC pass. The final audit checks the generated coverlay, via and bend restrictions, BOM counts, placement and archive. Timestamps and KiCad UUIDs can change. Save manual edits separately before regeneration. The sourcing snapshot is offline and time-sensitive.

The optional land generators are [lands.py](tools/lands.py) and [logger_footprints.py](tools/logger_footprints.py). Regenerating stock-derived lands requires KICAD9_FOOTPRINT_DIR. [models.py](tools/models.py) builds the custom package illustrations. The development [router](tools/router.cpp) reads pad groups from [prepare.py](tools/prepare.py) and writes candidate paths under build. The released routing includes manual corrections and stays separate.
