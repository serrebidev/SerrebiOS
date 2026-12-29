#!/usr/bin/python3
"""Run with python3 test-drivers.py. No network or package changes."""
import contextlib
import io
import json
import runpy
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

drivers = runpy.run_path(str(Path(__file__).parent / "overlay/usr/local/bin/serrebios-drivers"), run_name="drivers")
SPACE = drivers["show"].__globals__

VA = ("mesa-va-drivers-freeworld", "x86_64", "26.3.3-1.fc45")
VULKAN = [("mesa-vulkan-drivers-freeworld", arch, "26.3.3-1.fc45") for arch in ("i686", "x86_64")]
KERNEL = ("kernel", "x86_64", "7.3.12-300.fc45")
SKIPPED = """
Package                        Arch   Version         Repository                  Size
Installing:
 kernel                        x86_64 7.3.12-300.fc45 updates                    0.0   B
Skipping packages with broken dependencies:
 mesa-va-drivers-freeworld     x86_64 26.3.3-1.fc45   rpmfusion-free-updates  53.6 MiB
 mesa-vulkan-drivers-freeworld i686   26.3.3-1.fc45   rpmfusion-free-updates 178.9 MiB
 mesa-vulkan-drivers-freeworld x86_64 26.3.3-1.fc45   rpmfusion-free-updates 173.6 MiB

Transaction Summary:
 Installing:        1 package
"""
WORKING = "Working. Sound card, driver snd"


class Updates(unittest.TestCase):
    def show(self, upgrades, skipped="", failed=0):
        self.commands = []

        def read(*command):
            self.commands.append(command)
            if "check-upgrade" in command:
                found = [dict(zip(("name", "arch", "evr"), item)) for item in upgrades]
                return subprocess.CompletedProcess(command, failed, "" if failed else json.dumps({"upgrades": found} if found else {}), "")
            return subprocess.CompletedProcess(command, 0, skipped if "--assumeno" in command else "", "")

        text = io.StringIO()
        with patch.dict(SPACE, read=read, survey=lambda: [(3, WORKING, "", {})],
                        driver_packages=lambda: ["kernel", "mesa-va-drivers-freeworld"]), contextlib.redirect_stdout(text):
            drivers["show"]()
        return text.getvalue().splitlines()

    def test_lists_what_dnf_upgrade_offers(self):
        self.assertEqual(self.show([KERNEL]), ["Driver updates available, 1. kernel 7.3.12-300.fc45", WORKING])
        self.assertNotIn("--upgrades", sum(self.commands, ()))  # It ignores repository priorities.
        for command in self.commands:
            self.assertEqual(command[-2:], ("kernel", "mesa-va-drivers-freeworld"))

    def test_no_updates(self):
        self.assertEqual(self.show([]), [WORKING, "Driver packages are up to date."])

    def test_waiting_updates_are_separate(self):
        self.assertEqual(self.show([KERNEL, VA, *VULKAN], SKIPPED), [
            "Driver updates available, 1. kernel 7.3.12-300.fc45",
            "Waiting for matching packages from another repository, 2. "
            "mesa-va-drivers-freeworld 26.3.3-1.fc45, mesa-vulkan-drivers-freeworld 26.3.3-1.fc45", WORKING])

    def test_only_waiting_updates(self):
        rows = self.show([VA], SKIPPED)
        self.assertEqual(rows, ["Waiting for matching packages from another repository, 1. "
                                "mesa-va-drivers-freeworld 26.3.3-1.fc45", WORKING])

    def test_failed_check(self):
        self.assertEqual(self.show([], failed=1), [
            "Could not check for driver updates. Connect to the internet and check again.", WORKING])


class Matching(unittest.TestCase):
    def test_logitech_receivers_match_solaar(self):
        catalog = drivers["catalog"]()
        for modalias in ("usb:v046dpC52B", "usb:v046dpC548", "usb:v046dpC539"):
            self.assertEqual(drivers["match"](modalias, catalog), "solaar")
        self.assertEqual(drivers["match"]("usb:v046dp082D", catalog), "")  # Logitech webcam, not a receiver.


unittest.main()
