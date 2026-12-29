#!/usr/bin/python3
"""Run with xvfb-run -a python3 test-store.py. No network or package changes."""
import json
import runpy
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

with patch.object(Gtk, "main"):
    store = runpy.run_path(str(Path(__file__).parent / "overlay/usr/local/bin/serrebios-store"), run_name="store")
SPACE = store["packages"].__globals__

UPGRADES = [("mesa-va-drivers-freeworld", "x86_64", "26.3.3-1.fc45"), ("mesa-vulkan-drivers-freeworld", "i686", "26.3.3-1.fc45"),
            ("vim", "x86_64", "2:9.2-1.fc45")]
SKIPPED = """
Package                        Arch   Version       Repository                  Size
Upgrading:
 vim                           x86_64 2:9.2-1.fc45  updates                  1.0 MiB
   replacing vim               x86_64 2:9.1-1.fc45  updates                  1.0 MiB
Skipping packages with broken dependencies:
 mesa-va-drivers-freeworld     x86_64 26.3.3-1.fc45 rpmfusion-free-updates  53.6 MiB
 mesa-vulkan-drivers-freeworld i686   26.3.3-1.fc45 rpmfusion-free-updates 178.9 MiB

Transaction Summary:
 Upgrading:         1 package
"""


class Updates(unittest.TestCase):
    def packages(self, upgrades, skipped=""):
        self.commands = []

        def run(command):
            self.commands.append(command)
            if "check-upgrade" in command:
                found = [dict(zip(("name", "arch", "evr"), item)) for item in upgrades]
                text = json.dumps({"upgrades": found} if found else {})
            elif "repoquery" in command:
                # One has no summary, as when its repository just changed.
                text = "vim.x86_64|Editor | with a bar\nmesa-va-drivers-freeworld.x86_64|Video drivers\n"
            else:
                text = skipped
            return subprocess.CompletedProcess(command, 0, text, "")

        with patch.dict(SPACE, run=run):
            return store["packages"](None)

    def test_only_what_dnf_upgrade_offers(self):
        rows = self.packages(UPGRADES[2:])
        self.assertEqual(rows, [("vim.x86_64", "vim.x86_64, 2:9.2-1.fc45, Editor | with a bar")])
        self.assertNotIn("--upgrades", sum(self.commands, []))  # It ignores repository priorities.
        self.assertIn("vim-2:9.2-1.fc45.x86_64", self.commands[1])

    def test_no_updates(self):
        self.assertEqual(self.packages([]), [])
        self.assertEqual(len(self.commands), 1)  # A repoquery without names would list every package.

    def test_waiting_updates_are_labelled(self):
        rows = dict(self.packages(UPGRADES, SKIPPED))
        self.assertEqual(rows["mesa-va-drivers-freeworld.x86_64"],
                         f"mesa-va-drivers-freeworld.x86_64, 26.3.3-1.fc45, {store['WAITING']}, Video drivers")
        self.assertEqual(rows["mesa-vulkan-drivers-freeworld.i686"],
                         f"mesa-vulkan-drivers-freeworld.i686, 26.3.3-1.fc45, {store['WAITING']}")
        self.assertNotIn(store["WAITING"], rows["vim.x86_64"])

    def show(self, *rows):
        page = store["updates"]
        page.reset()
        page.finish(list(rows), ["System 1"], [])
        with patch.dict(SPACE, message=lambda *text: self.said.append(text)), \
                patch.object(SPACE["Path"], "read_text", return_value="quiet"), \
                patch.object(subprocess, "Popen") as terminal:
            self.said = []
            page.review()
        return page, terminal

    def test_only_waiting_updates_start_nothing(self):
        page, terminal = self.show(("mesa.x86_64", f"System, mesa, 2, {store['WAITING']}", "System"))
        self.assertIn(f"1 {store['WAITING']}", page.status.get_text())
        self.assertIn("none ready", page.action.get_label())
        terminal.assert_not_called()
        self.assertEqual(self.said[0][0], "Nothing to install yet.")

    def test_waiting_source_does_not_join_the_others(self):
        page, terminal = self.show(("mesa.x86_64", f"System, mesa, 2, {store['WAITING']}", "System"),
                                   ("app/a/x86_64/stable", "Flatpak, A", "Flatpak"))
        self.assertIn("(Flatpak)", page.action.get_label())
        self.assertEqual(terminal.call_args[0][0][-1], "flatpak update")


unittest.main()
