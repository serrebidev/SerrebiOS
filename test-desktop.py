"""Run with xvfb-run -a python3 test-desktop.py."""
import json
import os
import runpy
import subprocess
import tempfile
import time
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


class PanelMail(unittest.TestCase):
    def test_only_the_missing_thunderbird_is_replaced(self):
        script = BIN.parents[2] / "etc/X11/xinit/xinitrc.d/91-panel-mail.sh"
        for value, written in (("'/usr/share/applications/mozilla-thunderbird.desktop'", True), ("'/usr/share/applications/mine.desktop'", False), ("", False)):
            with tempfile.TemporaryDirectory() as folder:
                Path(folder, "dconf").write_text(f"""#!/bin/sh\n[ "$1" = read ] && echo "{value}" || echo "$3" >{folder}/written\n""")
                Path(folder, "dconf").chmod(0o755)
                subprocess.run(["sh", script], env=dict(os.environ, PATH=f"{folder}:{os.environ['PATH']}"), check=True)
                self.assertEqual(Path(folder, "written").exists(), written)


class FileSearch(unittest.TestCase):
    find = runpy.run_path(str(BIN / "serrebios-find"), run_name="find")

    def test_order(self):
        home = self.find["HOME"]
        paths = [f"{home}/.config/notes.txt", "/usr/share/notes.txt", f"{home}/a/my notes.txt", f"{home}/a/Notes of May.txt", f"{home}/b/notes.txt"]
        self.assertEqual(sorted(paths, key=lambda path: self.find["rank"](path, "notes")),
                         [paths[4], paths[3], paths[2], paths[1], paths[0]])

    def test_finds_new_files_on_every_index(self):
        with tempfile.TemporaryDirectory(dir=Path.home()) as folder:  # updatedb leaves /tmp out.
            home, cache = Path(folder, "home"), Path(folder, "cache/serrebios-find")
            (home / "Music").mkdir(parents=True)
            (home / "Music/It's a -test: 1.mp3").write_bytes(b"x" * 1500)
            (home / "Music/gone test.mp3").touch()
            (home / os.fsdecode(b"bad \xff test.mp3")).touch()
            values = dict(HOME=str(home), CACHE=cache, SYSTEM=Path("/nowhere"), roots=lambda: {"home": str(home)})
            with patch.dict(self.find["find"].__globals__, values):
                self.assertEqual(self.find["find"]("test"), ([], 0))
                self.assertEqual(self.find["refresh"](), "")
                (home / "Music/gone test.mp3").unlink()
                rows, _ = self.find["find"]("TEST mp3")
                self.assertEqual({path for _, path in rows}, {str(path) for path in home.rglob("*.mp3")})
                self.assertIn("It's a -test: 1.mp3, in Home/Music, 1.5 kB, ", [text for text, _ in rows if "It's" in text][0])
                self.assertEqual(len(self.find["find"]("music/ it*.mp3")[0]), 1)
                (home / "Music/[2020] mix\\ed.ogg").touch()
                self.find["refresh"]()
                self.assertEqual([len(self.find["find"](text)[0]) for text in ("[2020]", "[2020]*", "x\\e", "home/music/[2020]")], [1, 1, 1, 1])
                self.assertEqual(self.find["find"]("-t")[0][0][1], str(home / "Music/It's a -test: 1.mp3"))

    def test_network_shares(self):
        find = self.find["find"]
        with tempfile.TemporaryDirectory(dir=Path.home()) as folder:
            share = Path(folder, "gvfs/smb-share:server=nas,share=my%20music")
            other = Path(folder, "gvfs/smb-share:server=old,share=x")
            (share / "Live").mkdir(parents=True)
            other.mkdir()
            (share / "Live/concert.mp3").touch()
            (other / "concert.ogg").touch()
            values = dict(HOME=folder + "/home", CACHE=Path(folder, "cache/serrebios-find"), SYSTEM=Path("/nowhere"), roots=dict)
            with patch.dict(find.__globals__, values), patch.dict(os.environ, XDG_RUNTIME_DIR=folder):
                self.assertEqual(self.find["refresh_shares"](), "")
                rows, _ = find("concert")
                self.assertEqual([path for _, path in rows], [str(share / "Live/concert.mp3"), str(other / "concert.ogg")])
                self.assertTrue(rows[0][0].startswith("concert.mp3, in nas/my music/Live, 0 bytes, "), rows)
                with patch.dict(find.__globals__, describe=lambda path: time.sleep(5), PATIENCE=0.1):  # A server that does not answer.
                    self.assertEqual(find("concert")[0][0][0], "concert.mp3, in nas/my music/Live")
                other.rename(Path(folder, "away"))  # Not connected: not searched, but its index stays.
                self.assertEqual(self.find["refresh_shares"](), "")
                self.assertEqual(len(find("concert")[0]), 1)
                Path(folder, "away").rename(other)
                self.assertEqual(len(find("concert")[0]), 2)


class Sounds(unittest.TestCase):
    sounds = runpy.run_path(str(BIN / "serrebios-sounds"), run_name="sounds")

    def test_own_file_then_pack(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(self.sounds["load"].__globals__, CONFIG=Path(folder, "a/sounds.json")):
            load, own = self.sounds["load"], Path(folder, "own.mp3")
            own.touch()
            self.sounds["save"]({"off": ["login"], "files": {"usb-added": str(own)}})
            self.assertEqual(self.sounds["commands"]("usb-added", load()), [["paplay", str(own)], ["canberra-gtk-play", "--property=canberra.enable=1", "--id", "device-added"]])
            own.unlink()  # The pack's sound plays when the file is gone.
            self.assertEqual(self.sounds["commands"]("usb-added", load()), [["canberra-gtk-play", "--property=canberra.enable=1", "--id", "device-added"]])
            self.assertEqual(load()["off"], ["login"])
            for broken in ("", "[]", '{"off": 3}', '{"off": ["x"], "files": {"login": 1}}'):
                Path(folder, "a/sounds.json").write_text(broken)
                self.assertEqual(load(), {"off": [], "files": {}})

    def test_makes_a_pack_from_a_windows_disk(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, XDG_DATA_HOME=folder + "/data", XDG_DATA_DIRS="/nowhere"):
            media = Path(folder, "disk/Windows/Media")
            media.mkdir(parents=True)
            self.assertEqual(self.sounds["sounds_in"]("windows", folder + "/disk"), {})
            for name in ("windows logon.wav", "tada.wav", "Windows Hardware Insert.wav"):
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=0.1", media / name], check=True)
            found = self.sounds["sounds_in"]("windows", folder + "/disk")
            self.assertEqual({event: path.name for event, path in found.items()},
                             {"desktop-login": "windows logon.wav", "device-added": "Windows Hardware Insert.wav"})
            self.assertEqual(self.sounds["sounds_in"]("mac", folder + "/disk"), {})
            for _ in range(2):  # Adding them again replaces the pack.
                self.sounds["make_pack"]("windows", found)
            self.assertEqual(self.sounds["packs"](), {"windows": "Windows"})
            self.assertEqual(sorted(path.name for path in Path(folder, "data/sounds").rglob("*.wav")), ["desktop-login.wav", "device-added.wav"])
            self.assertEqual([path.name for path in Path(folder, "data/sounds").iterdir()], ["windows"])
            (media / "tada.wav").write_text("broken")
            with self.assertRaises(subprocess.CalledProcessError):
                self.sounds["make_pack"]("windows", {"desktop-login": media / "tada.wav"})
            self.assertEqual(len(list(Path(folder, "data/sounds").rglob("*.wav"))), 2)  # A failure leaves the old one.

    def test_logout_waits_for_the_sound(self):
        """A stand-in session manager ends the session. The answer may only come after the sound."""
        with tempfile.TemporaryDirectory() as folder:
            for player in ("paplay", "canberra-gtk-play"):
                Path(folder, player).write_text(f"#!/bin/sh\nsleep 0.3\necho \"$*\" >>{folder}/log\n")
                Path(folder, player).chmod(0o755)
            script = Path(folder, "manager.py")
            script.write_text(SESSION_MANAGER)
            env = dict(os.environ, PATH=f"{folder}:{os.environ['PATH']}", XDG_CONFIG_HOME=folder, GSETTINGS_BACKEND="memory",
                       DESKTOP_AUTOSTART_ID="start-7", LOG=folder + "/log")
            subprocess.run(["dbus-run-session", "python3", script, BIN / "serrebios-sounds"], env=env, check=True, timeout=30)
            self.assertEqual(Path(folder, "log").read_text().splitlines(), [
                "registered serrebios-sounds start-7", "--property=canberra.enable=1 --id desktop-login", "answered", "--property=canberra.enable=1 --id desktop-logout", "answered", "exit 0"])


SESSION_MANAGER = """
import os, subprocess, sys
from gi.repository import Gio, GLib
def log(text):
    with open(os.environ["LOG"], "a") as file:
        print(text, file=file)
loop, bus = GLib.MainLoop(), Gio.bus_get_sync(Gio.BusType.SESSION)
node = Gio.DBusNodeInfo.new_for_xml('''<node><interface name="org.gnome.SessionManager"><method name="RegisterClient">
<arg type="s" direction="in"/><arg type="s" direction="in"/><arg type="o" direction="out"/></method></interface>
<interface name="org.gnome.SessionManager.ClientPrivate"><method name="EndSessionResponse"><arg type="b" direction="in"/>
<arg type="s" direction="in"/></method></interface></node>''')
steps = ["QueryEndSession", "EndSession"]
def send():
    bus.emit_signal(None, "/client", "org.gnome.SessionManager.ClientPrivate", steps.pop(0), GLib.Variant("(u)", (0,)))
def called(_bus, _sender, _path, _interface, method, args, answer):
    if method == "RegisterClient":
        log("registered " + " ".join(args.unpack()))
        answer.return_value(GLib.Variant("(o)", ("/client",)))
        GLib.timeout_add(1500, send)
    else:
        log("answered")
        answer.return_value(None)
        send() if steps else loop.quit()
bus.register_object("/org/gnome/SessionManager", node.interfaces[0], called)
bus.register_object("/client", node.interfaces[1], called)
Gio.bus_own_name_on_connection(bus, "org.gnome.SessionManager", 0)
GLib.timeout_add_seconds(1, lambda: setattr(sys, "child", subprocess.Popen([sys.argv[1], "session"])))
GLib.timeout_add_seconds(15, loop.quit)
loop.run()
log(f"exit {sys.child.wait(5)}")
"""


class Transcribe(unittest.TestCase):
    whisper = runpy.run_path(str(BIN / "serrebios-transcribe"), run_name="transcribe")

    def test_chooses_the_card_with_its_own_memory(self):
        said = ("ggml_vulkan: Found 2 Vulkan devices:\n"
                "ggml_vulkan: 0 = AMD Radeon 780M (RADV PHOENIX) (radv) | uma: 1 | fp16: 1 | warp size: 64\n"
                "ggml_vulkan: 1 = NVIDIA GeForce RTX 4060 Laptop GPU (NVIDIA) | uma: 0 | fp16: 1 | warp size: 32\n")
        cards = self.whisper["cards"](said)
        self.assertEqual(cards, [(0, "AMD Radeon 780M (RADV PHOENIX)", False), (1, "NVIDIA GeForce RTX 4060 Laptop GPU", True)])
        self.assertEqual(self.whisper["best"](cards), 1)
        self.assertEqual(self.whisper["best"](cards[:1]), 0)
        self.assertIsNone(self.whisper["best"]([]))

    def test_falls_back_to_the_processor(self):
        with tempfile.TemporaryDirectory() as folder:
            fake, folder = Path(folder, "whisper"), Path(folder)
            fake.write_text("""#!/bin/sh
case "$*" in *-ng*) ;; *) echo "out of memory" >&2; exit 3 ;; esac
while [ "$1" != -of ]; do shift; done
echo "whisper_print_progress_callback: progress =  50%" >&2
printf ' Hello.\\n there\\n' >"$2.txt"; echo srt >"$2.srt"; echo vtt >"$2.vtt"
""")
            fake.chmod(0o755)
            (folder / "model.bin").touch()
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=0.2", folder / "a: b.wav"], check=True)
            told, parts = [], []
            job = self.whisper["Job"](told.append, parts.append)
            with patch.dict(job.run.__globals__, WHISPER=str(fake), MODELS=folder, CACHE=folder / "cache"):
                texts, used = job.transcribe(str(folder / "a: b.wav"), ("model.bin", "Test", 1, ""), "auto", False, 0)
                self.assertEqual((texts["txt"], used), ("Hello.\nthere\n", "processor"))
                self.assertIn(0.5, parts)
                self.assertTrue(any("graphics card could not" in text for text in told))
                self.assertFalse(list((folder / "cache").iterdir()))
                with self.assertRaisesRegex(ValueError, "No sound"):
                    job.transcribe(str(fake), ("model.bin", "Test", 1, ""), "auto", False, None)
                job.stop()
                with self.assertRaises(self.whisper["Stopped"]):
                    job.transcribe(str(folder / "a: b.wav"), ("model.bin", "Test", 1, ""), "auto", False, None)


class Browsers(unittest.TestCase):
    def test_keeps_what_people_chose_and_runs_once(self):
        defaults = runpy.run_path(str(BIN / "serrebios-browser-defaults"), run_name="browser_defaults")
        with tempfile.TemporaryDirectory() as folder:
            brave = Path(folder) / "BraveSoftware/Brave-Browser"
            preferences, local = brave / "Default/Preferences", brave / "Local State"
            preferences.parent.mkdir(parents=True)
            preferences.write_text('{"brave":{"new_tab_page":{"show_clock":true}},"other":"é"}')
            chosen = brave / "Profile 1/Preferences"
            chosen.parent.mkdir()
            chosen.write_text('{"default_search_provider_data":{"template_url_data":{"short_name":"DuckDuckGo"}}}')
            broken = Path(folder) / "google-chrome/Default/Preferences"
            broken.parent.mkdir(parents=True)
            broken.write_text("{")
            environment = {"XDG_CONFIG_HOME": folder, "XDG_STATE_HOME": folder + "/state"}
            with patch.dict(os.environ, environment), patch("shutil.which", lambda command: "edge" not in command), \
                    patch("sys.stderr"):
                (brave / "SingletonLock").symlink_to("host-99999999")  # left by a crash
                defaults["main"]()
                saved = json.loads(preferences.read_text())
                self.assertEqual(saved["other"], "é")
                self.assertTrue(saved["brave"]["new_tab_page"]["show_clock"])
                self.assertFalse(saved["brave"]["new_tab_page"]["show_stats"])
                self.assertIn("guid", saved["default_search_provider"])
                self.assertNotIn("default_search_provider", json.loads(chosen.read_text()))
                self.assertFalse(json.loads(local.read_text())["browser"]["hovercard"]["memory_usage_enabled"])
                self.assertEqual(broken.read_text(), "{")
                self.assertFalse((Path(folder) / "microsoft-edge").exists())
                local.unlink()
                defaults["main"]()
                self.assertFalse(local.exists())

    def test_no_policies(self):
        """With one, the browser says that an organization manages it."""
        self.assertEqual([*(BIN.parents[2] / "etc").glob("**/policies")], [])


if __name__ == "__main__":
    unittest.main()
