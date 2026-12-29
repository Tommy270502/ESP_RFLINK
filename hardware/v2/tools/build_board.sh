#!/bin/bash
# Routes the placed board from scratch and runs DRC. Needs tools/placed.kicad_pcb (the board after 03_placement.json).
H=$(cd "$(dirname "$0")/.." && pwd); B=$H/ESP-RFLINK/ESP-RFLINK.kicad_pcb; K=~/.claude/skills/konnect/scripts/kicad_mcp.py; TMP=${TMPDIR:-/tmp}
cp "$H/tools/placed.kicad_pcb" "$B"
python3 "$H/tools/route_board.py" "$H" "$H/tools/04_routing.json" && python3 $K run "$H/tools/04_routing.json" --short > "$TMP/route.log" || tail -5 "$TMP/route.log"
~/.local/bin/kicad-cli pcb drc "$B" --severity-all --schematic-parity -o "$TMP/drc.txt" | tail -3; grep '^\[' "$TMP/drc.txt" | sort | uniq -c
