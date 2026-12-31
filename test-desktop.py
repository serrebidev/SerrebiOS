"""Run with xvfb-run -a python3 test-desktop.py."""
import json
import os
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

BIN = Path(__file__).parent / "overlay/usr/local/bin"


class Desktop(unittest.TestCase):
    def test_recover_notification_after_truncated_record(self):
        history = runpy.run_path(str(BIN / "serrebios-notification-history"))
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "notifications.jsonl"
            log.write_bytes(b'{"summary":"first"}\n{"summary":')
            with patch.dict(history["save"].__globals__, LOG=log, KEEP=3):
                history["save"]({"summary": "second"})
                self.assertEqual([e["summary"] for e in history["load"]().values()], ["first", "second"])
                history["save"]({"summary": "third"})
                self.assertEqual(len(log.read_bytes().splitlines()), 3)

    def test_rclone_private_connection(self):
        manager = runpy.run_path(str(BIN / "serrebios-rclone"), run_name="rclone_manager")
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, RCLONE_CONFIG=folder + "/rclone.conf"):
            setup = manager["Setup"]()
            try:
                services = manager["services"](setup.call("config/providers")["providers"])
                self.assertIn("webdav", [s["Name"] for _, s in services])
                self.assertFalse(setup.call("config/listremotes")["remotes"])
            finally:
                setup.close()
            self.assertFalse(Path(setup.socket).exists())

    def test_accounts_at_login(self):
        manager = runpy.run_path(str(BIN / "serrebios-rclone"), run_name="rclone_manager")
        self.assertEqual(manager["login_unit"]("gdrive"), "serrebi-rclone-gdrive.service")
        self.assertEqual(manager["login_unit"]("Work mail"), r"serrebi-rclone@Work\x20mail.service")
        self.assertEqual(manager["mount_path"]("gdrive"), Path.home() / "GoogleDrive")
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, RCLONE_CONFIG=folder + "/rclone.conf"):
            folder = Path(folder)
            (folder / "rclone.conf").write_text("[Work]\ntype = drive\n[School]\ntype = drive\n[Box]\ntype = box\n")
            (folder / "wants").mkdir()
            (folder / "wants/serrebi-rclone@Work.service").symlink_to("/nowhere")
            with patch.dict(manager["manage"].__globals__, LOGIN=folder / "wants", ROOT=folder / "Cloud"):
                self.assertEqual(manager["manage"]("Refresh", None), [("Box", False, False), ("School", False, False), ("Work", False, True)])
                with patch.dict(manager["manage"].__globals__, ONLY_GOOGLE=True):
                    self.assertEqual([row[0] for row in manager["manage"]("Refresh", None)], ["School", "Work"])
            (folder / "rclone.conf").write_text("# Encrypted rclone configuration File\n\nRCLONE_ENCRYPT_V0:\nabc\n")
            with self.assertRaisesRegex(ValueError, "password"):
                manager["connect_at_login"]("Work", True)


class DataDisks(unittest.TestCase):
    """Two disks of the same model: Windows on one, data on the other."""
    disks = runpy.run_path(str(BIN / "serrebios-disks"), run_name="data_disks")
    fstab = "# comment\nUUID=ROOT-1 / btrfs subvol=root 0 0\nUUID=ROOT-1 /home btrfs subvol=home 0 0\nUUID=AAAA /mnt/by\\040hand ntfs-3g defaults 0 0\n"

    def devices(self):
        def part(path, uuid, kind="ntfs", **more):
            return {"path": path, "size": 10**12, "fstype": kind, "uuid": uuid, "mountpoints": [None], **more}
        disk = {"size": 10**12, "fstype": None, "uuid": None, "model": "Samsung SSD 870 ", "rm": False, "mountpoints": [None]}
        return [
            {**disk, "path": "/dev/sda", "serial": "S1", "children": [
                part("/dev/sda1", "E1", "vfat", parttype="c12a7328-f81f-11d2-ba4b-00a0c93ec93b"),
                part("/dev/sda2", "ROOT-1", "btrfs", mountpoints=["/home", "/"]), part("/dev/sda3", "AAAA", label="Old")]},
            {**disk, "path": "/dev/sdb", "serial": "S2", "children": [
                part("/dev/sdb1", "BBBB", label="My Data", mountpoints=["/run/media/me/My Data"]),
                {**part("/dev/sdb2", "C", "crypto_LUKS"), "children": [part("/dev/mapper/x", "D", "ext4")]}]},
            {**disk, "path": "/dev/sdc", "rm": True, "children": [part("/dev/sdc1", "STICK", "vfat")]}]

    def test_lists_only_data(self):
        rows = self.disks["partitions"](self.devices(), self.fstab)
        self.assertEqual([(r["path"], r["name"], r["serial"], r["folder"], r["ours"]) for r in rows],
                         [("/dev/sda3", "Old", "S1", "/mnt/by hand", False), ("/dev/sdb1", "My Data", "S2", None, False)])

    def test_live_session_has_no_fstab(self):
        with patch.dict(self.disks["read"].__globals__, FSTAB=Path("/nonexistent")):
            self.assertIsInstance(self.disks["read"](), list)

    def test_adds_and_removes_one_line(self):
        row = self.disks["partitions"](self.devices(), self.fstab)[1]
        folder = self.disks["new_folder"]("My Data", {"/media/My Data"})
        self.assertEqual(folder, "/media/My Data 2")
        self.assertEqual(self.disks["new_folder"]("../../etc", set()), "/media/_.._etc")
        fstab = self.fstab + self.disks["new_line"](row, folder, 1000, 1000)
        self.assertIn("nofail", fstab)
        self.assertIn(r"/media/My\040Data\0402 ntfs-3g", fstab)
        row = self.disks["partitions"](self.devices(), fstab)[1]
        self.assertEqual((row["folder"], row["ours"]), (folder, True))
        with tempfile.NamedTemporaryFile("w") as file:
            file.write(fstab)
            file.flush()
            read = json.loads(subprocess.check_output(["findmnt", "--fstab", "--tab-file", file.name, "--json", "-o", "TARGET"], text=True))
            self.assertEqual(read["filesystems"][-1]["target"], folder)
        self.assertEqual(self.disks["without"](fstab, "bbbb"), self.fstab)
        self.assertEqual(self.disks["without"](fstab, "AAAA"), fstab)


if __name__ == "__main__":
    unittest.main()
