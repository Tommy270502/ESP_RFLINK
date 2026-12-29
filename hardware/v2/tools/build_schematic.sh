#!/bin/bash
# Rebuilds the schematic from an empty sheet, then compares KiCad's netlist with the intended one.
set -e
H=$(cd "$(dirname "$0")/.." && pwd); SCH=$H/ESP-RFLINK/ESP-RFLINK.kicad_sch; K=~/.claude/skills/konnect/scripts/kicad_mcp.py; TMP=${TMPDIR:-/tmp}
[ -f "$H/tools/empty.kicad_sch" ] || cp "$SCH" "$H/tools/empty.kicad_sch"
cp "$H/tools/empty.kicad_sch" "$SCH"
python3 "$H/tools/draw_schematic.py" "$SCH" "$H/tools/02_schematic.json"
python3 $K run "$H/tools/02_schematic.json" --short > "$TMP/draw.log" || { grep -B2 -A12 -iE 'fail|error' "$TMP/draw.log" | head -40; exit 1; }
~/.local/bin/kicad-cli sch export netlist "$SCH" -o "$TMP/v2.net" > /dev/null
python3 "$H/tools/check_nets.py" "$H/tools/02_schematic.json.nets" "$TMP/v2.net"
~/.local/bin/kicad-cli sch erc "$SCH" --severity-all -o "$TMP/erc.txt" | tail -1; grep -A3 '^\[' "$TMP/erc.txt" | head -60
