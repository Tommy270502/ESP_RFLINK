# Use cases

ESP-RFLINK sits between small radio devices and the computer or phone you already have. These are the jobs the board was designed around, and what each of them needs.

| Job | How it works | You need |
| --- | --- | --- |
| Test an nRF24 product | Send known packets, check the answers, keep a report | One board, `wdb` or the SDK |
| Watch a radio protocol | Every packet appears live in the browser with its bytes and time | One board, local web workbench |
| Collect distant sensors | LoRa nodes report in; a script passes the packets to MQTT | One board indoors, LoRa nodes outside |
| Check a LoRa link | Send from one board, read signal strength and noise on the other | Two boards, two antennas |
| Join 2.4 GHz devices to a phone | The board forwards nRF24 packets over Bluetooth LE | One board, an app that speaks JSON over BLE |
| Add a sensor or display | Plug it into the Qwiic connector; needs your own firmware code | One board, a Qwiic module |

## Pass packets to MQTT

`examples/bridge_to_mqtt.py` forwards every packet event, whichever radio it came from. The `source` field says `rf` (nRF24) or `lora`.

```bash
cd sdk/python
python examples/bridge_to_mqtt.py --ws 192.168.4.1 --broker localhost --topic-prefix lab/bridge1
```

## Read a LoRa link

On both boards:

```bash
wdb --serial <port> lora-config --frequency-mhz 868.1 --bandwidth-khz 125 --spreading-factor 9
```

Send from one, then read `last_rssi_dbm` and `last_snr_db` on the other:

```bash
wdb --serial <port-a> lora-send --text "ping"
wdb --serial <port-b> lora-get-config
```

A higher spreading factor reaches further and takes longer. `lora-send` answers with the time the packet spends in the air (`airtime_ms`), which is the number that counts for duty-cycle limits.

## What it is not

- Not a LoRaWAN gateway: it has one channel and no network server connection.
- Not a certified product. The modules carry their makers' approvals; the finished board has none.
- Not battery powered. It runs from USB.
