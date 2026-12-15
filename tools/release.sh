#!/usr/bin/env bash
# Rebuild from source in the project root with the KiCad 9 bindings.
set -euo pipefail
cd "$(dirname "$0")/.."
K=${KICAD_CLI:-kicad-cli}
P=${KICAD_PYTHON:-python3}
name=velocity-flex-v2
pcb=$name.kicad_pcb
mkdir -p build/plots reports fab docs build/tmp
export TMPDIR="$PWD/build/tmp"
"$P" tools/fit.py > reports/fit.txt
"$P" tools/bom.py
"$P" tools/schematic.py --check --cli "$K"
"$K" sch export netlist --format kicadxml -o build/sch.xml "$name.kicad_sch"
"$K" sch export netlist --format kicadsexpr -o "fab/$name.net" "$name.kicad_sch"
# Strip machine-specific absolute source and library paths from the public netlist.
sed -E -i 's@\((source|uri) "[^"]*/@(\1 "@g' "fab/$name.net"
"$P" tools/board.py
"$K" pcb drc --schematic-parity --all-track-errors --severity-all --exit-code-violations -o reports/drc.rpt "$pcb"
"$K" pcb export gerbers -o build/plots/ -l F.Mask,B.Mask,F.Paste,B.Cu,F.Cu,F.Silkscreen,Edge.Cuts --use-drill-file-origin "$pcb"
"$K" pcb export drill --drill-origin plot --excellon-separate-th --excellon-oval-format route -o build/plots/ "$pcb"
"$K" pcb export pos --format csv --units mm --side front --use-drill-file-origin -o build/pos.csv "$pcb"
"$P" tools/fabrication.py
"$P" tools/check.py
