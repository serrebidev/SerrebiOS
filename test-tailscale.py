#!/usr/bin/python3
"""Run with xvfb-run -a python3 test-tailscale.py. No Tailscale login required."""
import runpy
from pathlib import Path
from unittest.mock import patch

menu = runpy.run_path(str(Path(__file__).parent / "overlay/usr/local/bin/serrebios-tailscale"))
state = {
    "Self": {"HostName": "Laptop", "TailscaleIPs": ["fd00::1", "100.64.0.1"]},
    "Peer": {
        "a": {"HostName": "desktop", "Online": False, "TailscaleIPs": ["100.64.0.2"]},
        "b": {"DNSName": "phone.example.", "TailscaleIPs": ["fd00::3"]},
        "c": {"HostName": "No address"},
    },
}
assert list(menu["devices"](state)) == [
    ("desktop", "100.64.0.2"), ("Laptop", "100.64.0.1"), ("phone", "fd00::3")]
assert not list(menu["devices"]({"Peer": None}))

devices_menu = menu["devices_menu"]
with patch.dict(devices_menu.__globals__, status=lambda: state):
    row = devices_menu()
    assert row.get_label() == "Devices"
    items = row.get_submenu().get_children()
    assert len(items) == 3
    with patch.object(menu["Gtk"].Clipboard, "get") as clipboard:
        items[2].activate()
        clipboard.return_value.set_text.assert_called_once_with("fd00::3", -1)
