# ESP-RFLINK

**A USB-C radio bridge for the bench and the home.** Plug it in and send, receive and watch radio packets from a script, a browser or a phone. No radio firmware to write.

![ESP-RFLINK V2, rendered](hardware/v2/docs/board_angle.png)

One board, four radios, one JSON command set:

| Radio | Part | Good for |
| --- | --- | --- |
| Long range, 868/915 MHz | SX1262 (Ra-01SH), SMA antenna | Garden, garage and field sensors over LoRa |
| 2.4 GHz packets | nRF24L01P (E01-ML01S) | The many nRF24 sensors, remotes and hobby nodes |
| Wi-Fi 2.4 GHz | ESP32-S3 | Control and live packets in a browser or over WebSocket |
| Bluetooth LE | ESP32-S3 | Control and live packets on a phone or laptop |

Every packet that arrives is passed on to USB, Wi-Fi and Bluetooth at the same time.

> **Status.** V2 is designed and checked in software: electrical and layout rules, firmware builds, SDK tests. No V2 board has been built yet, so everything that needs hardware is still open. [Validation](docs/validation.md) lists what is proven and what is not.

## Quick start

Build and flash (PlatformIO):

```bash
cd Firmware/ESP32_RFLINK
pio run -e v2_node1 --target upload
```

Install the tools and say hello:

```bash
cd sdk/python
python -m pip install -e ".[all]"
wdb discover
wdb --serial /dev/ttyACM0 identify
```

Send a packet over each radio (fit the SMA antenna first):

```bash
wdb --serial /dev/ttyACM0 lora-send --text "hello"
wdb --serial /dev/ttyACM0 rf-send --text "hello"
```

Prefer clicking? `python application/main.py` opens the local web workbench. The full walk-through is in [Getting started](docs/getting-started.md).

## What is in the box

| Folder | What it is |
| --- | --- |
| [`hardware/v2`](hardware/v2/docs/design-spec.md) | The current board: KiCad project, own libraries, build scripts, design decisions |
| [`hardware/v1`](hardware/v1/README.md) | The first board, archived |
| `Firmware/ESP32_RFLINK` | ESP32-S3 firmware for both boards |
| `sdk/python` | Python library, `wdb` command line, examples, tests |
| `application` | Local web workbench at `http://127.0.0.1:5173` |
| `docs` | Guides and reference |

## Documentation

| I want to … | Read |
| --- | --- |
| get a board running | [Getting started](docs/getting-started.md) |
| know what it is for | [Use cases](docs/use-cases.md) |
| understand or change the board | [Hardware](docs/hardware.md), [design specification](hardware/v2/docs/design-spec.md) |
| order boards | [Ordering at JLCPCB](hardware/v2/production/README.md) |
| write software against it | [API reference](docs/api-reference.md), [Python SDK](sdk/python/python-sdk-guide.md) |
| change the firmware | [Firmware](docs/firmware.md), [Architecture](docs/architecture.md) |
| fix a problem | [Troubleshooting](docs/troubleshooting.md) |

Everything else is in the [documentation index](docs/documentation-index.md).

## Good to know

- nRF24 packets carry up to 32 bytes, LoRa packets up to 200.
- LoRa here is point to point, not LoRaWAN. You choose the frequency and are responsible for your region's limits on band, power and airtime.
- The Wi-Fi, WebSocket and Bluetooth controls are made for a trusted bench or home network. See the [security model](docs/security-model.md).

## License

Software: [MIT](LICENSE). Hardware: see [hardware/LICENSE.md](hardware/LICENSE.md).
