"""Run with xvfb-run -a python3 test-desktop.py."""
import os
import runpy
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


if __name__ == "__main__":
    unittest.main()
