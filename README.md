# VELOCITY FLEX v2

VELOCITY FLEX is an RP2350-based flex flight computer for model rockets. The 43 × 41 mm, two-layer polyimide board folds once to fit a body tube and logs flight data. This repository holds the KiCad 9 design, the revision 4 fabrication files and the scripts that regenerate and check them.

**Status:** revision 4 is the five-board fabrication release. [ERC](reports/erc.rpt), [DRC and parity](reports/drc.rpt) and the [manufacturing file checks](reports/export.txt) pass. These are file checks. The hardware has yet to be powered or tested, and **no firmware is included**.

![KiCad render of VELOCITY FLEX](renders/3d.png)

## Hardware

- RP2350A (stepping A4) with 16 MB QSPI flash
- LSM6DSO32X motion sensor and BMP581 pressure sensor
- ESP32-C3-MINI-1 radio module
- TPS63021 3.3 V buck-boost supply. Use a protected 1S pack with an external disconnect and charger.
- USB pads for data and VBUS sense, SWD and UART service pads, four LEDs
- No ignition or actuation outputs

Two rear FR4 plates leave an 8.5 mm static hinge. The [fit model](docs/fit.md) and [formed sections](fab/assembly.pdf) use an inside radius of R3 for BT-50 (24.8 mm bore) and R8 for BT-60 (41.6 mm). The bend and radio range are unqualified. See the [first-board tests](docs/electrical.md).

## Open the design

Install KiCad 9, then:

```bash
git clone https://github.com/aravhawk/velocity-flex-v2.git
```

Open `velocity-flex-v2.kicad_pro` and launch the Schematic Editor or PCB Editor. Keep the project directory intact so KiCad can find the local symbols, footprints and 3D models. To read the circuit without KiCad, use the [schematic PDF](docs/velocity-flex-v2-schematic.pdf).

## Order and assemble

1. Use the [quote sheet](docs/quote.md) and [fabrication notes](docs/fabrication.md). Two 18 µm copper layers sandwich a 25 µm PI core. Each face has 12.5 µm yellow PI and 15 µm adhesive. Specify ENIG 1U, approximately 0.12 mm flex and 0.40 mm rear FR4.
2. Supply the [Gerber and drill ZIP](fab/velocity-flex-v2-gerbers.zip), the **separate [stiffener Gerber](fab/velocity-flex-v2-B_FR4_0.40.gbr)** and the [assembly drawing](fab/assembly.pdf). Include one 0.10 mm top stencil using the supplied paste layer. Confirm the grouped coverlay openings, stiffener placement and bend with the fabricator.
3. Follow the [sourcing notes](docs/sourcing.md) and [priced BOM](fab/priced.csv). Verify A4 silicon for U1 and the winding dot on L1. Compare [placements](fab/CPL.csv) to the [land patterns](docs/footprints.md) and drawing.
4. Support the board flat during printing and reflow. Assemble and check one board before populating the rest. Inspect the hidden joints and test on a current-limited supply.
5. Qualify a bend coupon, then form once with parts inward. Test installed radio range and sensor offsets.

## Test and rebuild

You need:

- KiCad 9.0.8 with its matching `pcbnew` Python bindings and libraries
- A C++20 compiler
- GNU sed (the release script uses its `-i` syntax, which the default macOS `sed` rejects)
- The Python packages in [requirements.txt](requirements.txt)

The virtual environment uses `--system-site-packages` so it can import KiCad's `pcbnew`. If `pcbnew` belongs to another interpreter, create the environment with that one.

```bash
python3 -m venv --system-site-packages ~/.venvs/velocity-flex
source ~/.venvs/velocity-flex/bin/activate
pip install -r requirements.txt
python3 -m unittest discover
```

The tests rebuild in a temporary copy and leave the project files untouched.

| Variable | Default | Purpose |
| --- | --- | --- |
| `KICAD_CLI` | `kicad-cli` | KiCad command-line executable |
| `KICAD_PYTHON` | `python3` (in tests, the interpreter running them) | Python that can import `pcbnew` |
| `CXX` | `c++` | Compiler for the router tests |
| `KICAD9_FOOTPRINT_DIR` | none | Stock footprint library, needed only by [lands.py](tools/lands.py) |

### Without installing KiCad

With Docker, run the tests in the official KiCad image from the project root. The project is mounted read-only. The image and packages are downloaded on first use.

```bash
docker run --rm -u root -v "$PWD:/src:ro" --entrypoint bash kicad/kicad:9.0.8-full -c '
  set -e
  apt-get update -qq
  apt-get install -y -qq g++ python3-venv >/dev/null
  cp -r /src /tmp/project && cd /tmp/project
  python3 -m venv --system-site-packages /tmp/venv
  . /tmp/venv/bin/activate
  pip install -q -r requirements.txt
  python3 -m unittest discover'
```

### Regenerate the release

```bash
tools/release.sh   # schematic, layout, checks and fab files
tools/render.sh    # board renders
```

These overwrite committed files, so commit or save manual KiCad edits first. `release.sh` rebuilds the schematic and layout from [design.json](design.json), [placement](tools/placement.py), [fixed routing](tools/fixed.py), [reviewed routes](tools/routes.txt) and [stitching](tools/stitches.txt). It exports plots only after ERC, netlist comparison and DRC pass, then audits the coverlay, via and bend restrictions, BOM counts, placement and archive. Timestamps, KiCad UUIDs and footprint order can change between runs.

Regeneration uses the [LCSC snapshot](tools/lcsc.csv) of 15 December 2026 offline. Refresh prices and stock before buying.

The land generators are [lands.py](tools/lands.py) and [logger_footprints.py](tools/logger_footprints.py), and [models.py](tools/models.py) builds the custom package models. The development [router](tools/router.cpp) reads pad groups from [prepare.py](tools/prepare.py) and writes candidate paths under `build/`. The released routing includes manual corrections and stays separate.

## Agent setup prompt

Paste this into Claude Code, Codex or Grok Bot:

```text
Clone https://github.com/aravhawk/velocity-flex-v2.git and verify it.
It is a KiCad hardware project with no firmware and nothing to deploy. Read README.md first.

1. Check for KiCad 9.0.8 (kicad-cli version), pcbnew (python3 -c "import pcbnew; print(pcbnew.Version())"),
   a C++20 compiler and GNU sed.
2. If all are present, create a venv outside the repo with --system-site-packages,
   pip install -r requirements.txt and run python3 -m unittest discover.
   Set KICAD_CLI, KICAD_PYTHON or CXX only if the defaults do not resolve.
3. If KiCad is missing and Docker works, use the README's Docker command. Otherwise ask me before
   installing system packages.
4. Do not run tools/release.sh or tools/render.sh in the clone unless I ask. They overwrite committed files.
5. Report the test count and result, any failure output and what reports/erc.rpt, drc.rpt,
   export.txt and fit.txt say. These are file checks, not hardware tests.
```

## Repository layout

| Path | Contents |
| --- | --- |
| `velocity-flex-v2.kicad_*` | KiCad project, schematic, board and design rules |
| `VF.kicad_sym`, `VF.pretty/`, `models/` | Local symbols, footprints and 3D models |
| `design.json` | Electrical source: every part and pin |
| [fab/](fab/) | Gerber archive, stiffener layer, BOM, placement, assembly drawing and netlist |
| [docs/](docs/) | Schematic, [electrical](docs/electrical.md), [fabrication](docs/fabrication.md), [fit](docs/fit.md), [footprints](docs/footprints.md), [quote](docs/quote.md) and [sourcing](docs/sourcing.md) notes |
| [reports/](reports/) | ERC, DRC, export audit and fit results |
| [renders/](renders/) | [Top](renders/top.png), [bottom](renders/bottom.png) and [perspective](renders/3d.png) views of the flat board without stiffeners or wiring. Some models are approximate. |
| [tools/](tools/), `tests/` | Design, export and check scripts and their tests |

## History

[Revision history](NOTES.md). The previous design is [VELOCITY FLEX 2350 v1 on Flux](https://www.flux.ai/aravhawk/velocity-flex-2350~q0) ([schematic](https://www.flux.ai/aravhawk/velocity-flex-2350~q0/schematic)).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

## Licenses

The hardware design, KiCad files, Gerbers, other fabrication outputs and documentation use [CERN-OHL-P-2.0](LICENSE). Scripts and other code use the [MIT License](LICENSE-MIT). Some footprints derive from the KiCad libraries and keep [their license](docs/footprints.md#board-specific-adaptations).
