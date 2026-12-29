#!/bin/bash
# Pictures of the board: both faces and every copper layer. usage: look.sh OUT_DIR
H=$(cd "$(dirname "$0")/.." && pwd); B=$H/ESP-RFLINK/ESP-RFLINK.kicad_pcb; O=$1; C=~/.local/bin/kicad-cli
for s in top bottom; do $C pcb render "$B" -o "$O/$s.png" --side $s --width 2000 --height 1300 --zoom 1.0 --use-board-stackup-colors --quality basic --background opaque > /dev/null 2>&1 & done
for l in F B In1 In2; do ( $C pcb export pdf "$B" -o "$O/$l.pdf" --layers $l.Cu,Edge.Cuts --mode-single > /dev/null 2>&1; pdftoppm -r 260 -singlefile -png "$O/$l.pdf" "$O/$l"; python3 -c "
import sys
from PIL import Image, ImageOps
i=Image.open(sys.argv[1]).convert('RGB'); b=ImageOps.invert(i).crop((900,500,1960,1160)).getbbox(); i.crop((980,560,1880,1080)).save(sys.argv[1])" "$O/$l.png" ) & done; wait
