"""Compare the V2 pin map in the firmware (Board.h) with the copper of the V2 board file."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOARD_H = ROOT / "Firmware/ESP32_RFLINK/include/Board.h"
PCB = ROOT / "hardware/v2/ESP-RFLINK/ESP-RFLINK.kicad_pcb"

# ESP32-S3-WROOM-1 datasheet v1.8, table 3-1: module pad -> GPIO.
PAD_GPIO = {
    4: 4, 5: 5, 6: 6, 7: 7, 8: 15, 9: 16, 10: 17, 11: 18, 12: 8, 13: 19, 14: 20, 15: 3, 16: 46, 17: 9,
    18: 10, 19: 11, 20: 12, 21: 13, 22: 14, 23: 21, 24: 47, 25: 48, 26: 45, 27: 0, 28: 35, 29: 36, 30: 37,
    31: 38, 32: 39, 33: 40, 34: 41, 35: 42, 36: 44, 37: 43, 38: 2, 39: 1,
}


def firmware_pins(text: str) -> dict[str, int]:
    v2 = text.split("namespace Board {", 1)[1].split("#if BOARD_REV == 2", 1)[1].split("#else", 1)[0]
    return {name: int(gpio) for name, gpio in re.findall(r"PIN_(\w+)\s*=\s*(\d+)\s*;", v2)}


def board_pins(text: str, reference: str = "U3") -> dict[str, int]:
    for block in re.split(r"\n\t\(footprint ", text)[1:]:
        if f'(property "Reference" "{reference}"' not in block:
            continue
        pins = {}
        for pad in re.split(r"\n\t\t\(pad ", block)[1:]:
            number = re.match(r'"(\d+)"', pad)
            net = re.search(r'\(net (?:\d+ )?"([^"]+)"\)', pad)
            if number and net and int(number[1]) in PAD_GPIO and not net[1].startswith("unconnected"):
                pins[net[1].lstrip("/")] = PAD_GPIO[int(number[1])]
        return pins
    raise SystemExit(f"{reference} not found in {PCB.name}")


def main() -> int:
    firmware = firmware_pins(BOARD_H.read_text(encoding="utf-8"))
    board = board_pins(PCB.read_text(encoding="utf-8"))
    issues = [
        f"{name}: firmware GPIO {gpio}, board GPIO {board.get(name, 'not connected')}"
        for name, gpio in firmware.items()
        if board.get(name) != gpio
    ]
    if issues or not firmware:
        print("Pin map differs from the board:")
        print("\n".join(f"  {issue}" for issue in issues) or "  no pins found in Board.h")
        return 1
    print(f"{len(firmware)} firmware pins match the board")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
