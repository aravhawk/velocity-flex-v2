# Contributing

Bug reports, design review and first-board results are welcome as [issues](https://github.com/aravhawk/velocity-flex-v2/issues) or pull requests. Report security vulnerabilities privately, as described in [SECURITY.md](SECURITY.md). Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Set up and test

Follow [Test and rebuild](README.md#test-and-rebuild) in the README, then run:

```bash
python3 -m unittest discover
```

## Change the design

`tools/release.sh` regenerates the schematic and board, so a change made only in the KiCad editors is lost on the next build. Edit the source instead:

| Change | Source |
| --- | --- |
| Parts, values and connections | `design.json` |
| Schematic sheet and symbols | `tools/schematic.py` |
| Placement | `tools/placement.py` |
| Routing and vias | `tools/fixed.py`, `tools/routes.txt`, `tools/stitches.txt` |
| Board setup and stack-up | `tools/board.py`, `tools/stack.txt` |
| Footprints | `tools/lands.py`, `tools/logger_footprints.py` |
| Parts pricing and stock | `tools/lcsc.csv` |

Then:

1. Run the land generator first if you changed footprints.
2. Run `tools/release.sh`, and `tools/render.sh` if the board looks different.
3. Run the tests. They compare a fresh build with the committed BOM, placement and reports.
4. Commit the source and its regenerated outputs together. Leave out files where only timestamps or UUIDs changed, if the change does not affect them.

`tools/check.py` asserts the released part counts, pin order and geometry. If your change means to alter one of these, update the assertion and explain why in the pull request. Do not loosen a check to get a pass.

## Pull requests

- Branch from `main` and keep one change per pull request.
- Say what you checked, and whether it was tested on hardware.
- Cite the datasheet or fabricator page behind a new part, land pattern or process value.

## Licensing

By contributing you agree that hardware, fabrication outputs and documentation are licensed under [CERN-OHL-P-2.0](LICENSE), and scripts and other code under the [MIT License](LICENSE-MIT).
