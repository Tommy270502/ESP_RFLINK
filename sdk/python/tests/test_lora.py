from __future__ import annotations

import pytest
from test_client_bridge import FakeTransport

from wireless_dev_bridge import WirelessDevBridge
from wireless_dev_bridge.cli import build_parser, run_command


def run_cli(*argv):
    transport = FakeTransport()
    run_command(WirelessDevBridge(transport), build_parser().parse_args(list(argv)))
    return transport.payloads[-1]


def test_client_sends_lora_commands():
    transport = FakeTransport()
    dev = WirelessDevBridge(transport)

    dev.lora_get_config()
    dev.lora_config(frequency_mhz=869.5, spreading_factor=9)
    dev.lora_send_bytes(b"\x01\xab")
    dev.lora_listen(False)

    assert transport.payloads == [
        {"cmd": "lora_get_config"},
        {"cmd": "lora_config", "frequency_mhz": 869.5, "spreading_factor": 9},
        {"cmd": "lora_send", "hex": "01AB"},
        {"cmd": "lora_listen", "enable": False},
    ]


def test_cli_maps_lora_arguments():
    assert run_cli("lora-get-config") == {"cmd": "lora_get_config"}
    assert run_cli("lora-config", "--bandwidth-khz", "250", "--power-dbm", "-3", "--sync-word", "0x34") == {
        "cmd": "lora_config",
        "bandwidth_khz": 250.0,
        "power_dbm": -3,
        "sync_word": 0x34,
    }
    assert run_cli("lora-send", "--text", "hi") == {"cmd": "lora_send", "hex": "6869"}
    assert run_cli("lora-listen", "start") == {"cmd": "lora_listen", "enable": True}


def test_cli_rejects_invalid_spreading_factor():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["lora-config", "--spreading-factor", "6"])
