"""Run python3 test-clipboard.py. All clipboard I/O uses a private X server."""
import os
import runpy
import subprocess
import sys
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent / "overlay/usr/local/bin/serrebios-wine-clipboard"
URI = "text/uri-list"
MATE = "x-special/mate-copied-files"
GNOME = "x-special/gnome-copied-files"
EFFECT = "Preferred DropEffect"
COPY = b"\x01\0\0\0"
MOVE = b"\x02\0\0\0"


def wine(path):
    return b"file:///" + b"".join(b"%%%02x" % x for x in path[1:]) + b"\r\n"


if __name__ == "__main__" and "--private" not in sys.argv:
    env = dict(os.environ, NO_AT_BRIDGE="1", GDK_BACKEND="x11")
    result = subprocess.run(["xvfb-run", "-a", "-w", "1", sys.executable, __file__,
                             "--private", *sys.argv[1:]], env=env, timeout=30)
    sys.exit(result.returncode)

translate = runpy.run_path(str(SCRIPT))["translate"]


class Formats(unittest.TestCase):
    def test_wine_multiple_drives(self):
        paths = wine("/home/é #%.wav".encode()) + wine(b"/tmp/prefix/dosdevices/c:/two words")
        files = [b"file:///home/%C3%A9%20%23%25.wav", b"file:///tmp/prefix/dosdevices/c%3A/two%20words"]
        result = translate(URI, paths)
        self.assertEqual(result[URI], b"\r\n".join(files) + b"\r\n")
        self.assertEqual(result[MATE], b"\n".join([b"copy", *files]))
        self.assertEqual(result[GNOME], result[MATE])
        self.assertEqual(result[EFFECT], COPY)

    def test_move_only_when_explicit(self):
        for effect in (None, COPY, MOVE, b"\x03\0\0\0", b"\x02"):
            result = translate(URI, wine(b"/a"), effect)
            self.assertEqual(result[MATE].startswith(b"cut\n"), effect == MOVE)

    def test_special_only(self):
        for source in (MATE, GNOME):
            for command in (b"copy", b"cut"):
                result = translate(source, command + b"\nfile:///a%0Ab\nfile:///b%2520\0")
                self.assertEqual(result[EFFECT], MOVE if command == b"cut" else COPY)
                self.assertEqual(result[URI], b"file:///a%0Ab\r\nfile:///b%2520\r\n")

    def test_reject_whole_invalid_list(self):
        for bad in (b"file://host/a", b"https://site", b"file:///bad%0", b"file:///%00",
                    b"file:////share", b"file:///", b"file:///x?y", b"Z:\\unsafe"):
            self.assertIsNone(translate(GNOME, b"cut\nfile:///valid\n" + bad))
        for data in (b"", b"copy", b"link\nfile:///a", b"cut\n"):
            self.assertIsNone(translate(MATE, data))

    def test_ordinary_uris_untouched(self):
        for data in (b"file:///tmp/a%20b", b"https://example.org", b"hello"):
            self.assertIsNone(translate(URI, data))


@unittest.skipUnless(__name__ == "__main__", "requires private X server")
class Desktop(unittest.TestCase):
    def test_x11(self):
        from Xlib.display import Display
        display = Display()
        clipboard = display.intern_atom("CLIPBOARD")

        def owner():
            return display.get_selection_owner(clipboard)

        def read(target):
            return subprocess.check_output(["xclip", "-selection", "clipboard", "-o", "-t", target],
                                           timeout=2)

        def write(target, data):
            subprocess.run(["xclip", "-selection", "clipboard", "-t", target], input=data,
                           check=True, timeout=2, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)

        def expect(target, data):
            for _ in range(100):
                if target.encode() in read("TARGETS").splitlines():
                    break
                time.sleep(.02)
            self.assertIn(target.encode(), read("TARGETS").splitlines())
            self.assertEqual(read(target), data)

        with subprocess.Popen([SCRIPT]) as bridge:
            try:
                time.sleep(2)  # A busy computer needs more than half a second to start it.
                write(URI, wine(b"/a b"))
                expect(MATE, b"copy\nfile:///a%20b")
                expect(EFFECT, COPY)
                first = owner()
                time.sleep(.2)
                self.assertEqual(owner(), first)
                write(GNOME, b"cut\nfile:///two")
                expect(MATE, b"cut\nfile:///two")
                expect(EFFECT, MOVE)
                expect(URI, b"file:///two\r\n")
                for target, value in (("UTF8_STRING", "café".encode()), ("image/png", b"\x89PNG\0")):
                    write(URI, wine(b"/old"))
                    write(target, value)
                    original = owner()
                    time.sleep(.2)
                    self.assertEqual(owner(), original)
                    self.assertEqual(read(target), value)
                    self.assertNotIn(MATE.encode(), read("TARGETS"))
                self.assertIsNone(bridge.poll())
            finally:
                bridge.terminate()
                display.close()


if __name__ == "__main__":
    sys.argv.remove("--private")
    unittest.main()
