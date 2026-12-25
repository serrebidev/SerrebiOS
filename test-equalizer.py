#!/usr/bin/env python3
"""Checks of Equalizer that need no sound: python3 test-equalizer.py"""
import importlib.machinery
import importlib.util
import sys
from pathlib import Path

import numpy

sys.dont_write_bytecode = True
loader = importlib.machinery.SourceFileLoader("equalizer", str(Path(__file__).parent / "overlay/usr/local/bin/serrebios-equalizer"))
eq = importlib.util.module_from_spec(importlib.util.spec_from_loader("equalizer", loader))
loader.exec_module(eq)

APO = """Preamp: -6.5 dB
# a comment
Filter  1: ON  PK       Fc    50.0 Hz  Gain  -3.0 dB  Q 10.00
Filter 2: ON LSC 6 dB Fc 100 Hz Gain 5 dB
Filter 3: OFF None
Filter 4: ON HP Fc 30 Hz
Filter 5: ON PK Fc 1000 Hz Gain 2 dB BW Oct 1
Channel: L
Delay: 10 ms
Copy: L=0.5*L+-6dB*R
Channel: ALL
GraphicEQ: 25 0; 1000 -3.5; 16000 2
Filter 6: ON PK Fc 0 Hz Gain 2 dB Q 1
Eval: a=1
"""
items, unknown = eq.parse(APO)
assert [item["kind"] for item in items] == ["preamp", "filter", "filter", "filter", "filter", "delay", "copy", "graphic"]
assert unknown == ["Filter 6: ON PK Fc 0 Hz Gain 2 dB Q 1", "Eval: a=1"]
assert abs(items[4]["q"] - 1.414) < 0.001 and items[5]["channels"] == ["L"] and items[7]["channels"] == ["ALL"]
assert abs(items[6]["targets"]["L"][1][1] - 0.501) < 0.001
text = eq.text_of(items)
assert eq.text_of(eq.parse(text)[0]) == text
bass = eq.parse(eq.BUILT_IN["More bass"])[0]
quiet = eq.headroom(bass)
assert -12 < quiet < -5 and eq.response(bass, "L", numpy.geomspace(20, 20000, 999)).max() + quiet < 0.06
assert eq.headroom(eq.parse(eq.BUILT_IN["Flat, 31 bands"])[0]) == 0

# What Razer's own program sends, from captures. The headset takes firmware on the same port, so every byte counts.
frame, reply = eq.Kraken.frame, eq.Kraken.reply
sent = bytes.fromhex
assert frame(0x21, 0x40, [0x8A, 0, 1, 3]) == sent("01F3FF180221408A000103").ljust(27, b"\0") + b"\x72"
assert frame(0x21, 0x25, [1, 3]) == sent("01F3FF180221250103").ljust(28, b"\0")
status = sent("040E1C01F3FF00022024010EB61E").ljust(31, b"\0")
button = sent("040E1C01F3FF000220409001000103").ljust(30, b"\0") + b"\x6B"
assert reply(status[:1], 0x20, 0x24) is None and reply(b"\0\xff\x04\xff\x01\xe8" + status, 0x20, 0x24)[3] == 30
assert reply(button, 0x20, 0x40, [0x8B]) is None and reply(button + status, 0x20, 0x24)[0] == 1
# The graph for a device: one chain per channel, the filter values in the biquad's own config, and a volume at the end.
text, controls = eq.graph(eq.parse("Filter: ON PK Fc 440 Hz Gain 12 dB Q 1\n")[0], ["FL", "FR"])
assert "bq_raw" in text and "1.04239" in text and controls["level0:Gain 1"] == 1.0 and "level1:Gain 1" in controls
assert eq.graph(eq.parse("Filter: ON PK Fc 440 Hz Gain 6 dB Q 1\n")[0], ["FL", "FR"])[0] != text

print("Equalizer: all checks passed")
