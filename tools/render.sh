#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p renders
render() {
  "${KICAD_CLI:-kicad-cli}" pcb render --quality high -o "renders/$1.png" "${@:2}" velocity-flex-v2.kicad_pcb
}
render top --width 1850 --height 1850 --zoom 0.90
render bottom --side bottom --width 1850 --height 1850 --zoom 0.90
render 3d --width 2100 --height 2100 --zoom 0.66 --perspective --rotate "-35,0,30"
