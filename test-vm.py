#!/usr/bin/python3
"""Boot the ISO in QEMU/KVM and check, from a root shell on the serial port, that Linda
speaks in the live session and in the installer, the accessibility switches reached the
session, and the login screen starts Orca.

With --install it instead erases a disk that holds Windows through the installer, as a person
with a screen reader does, then starts the installed system without the USB stick.

Run as root on a Linux host with KVM and ntfs-3g:  python3 test-vm.py /path/to.iso [--install]
"""

import base64
import hashlib
import mmap
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

ISO = sys.argv[1]
INSTALL = "--install" in sys.argv
WORK = tempfile.mkdtemp(prefix="serrebios-vm-", dir="/var/tmp")  # /tmp can be too small for an installed system
SOCK = f"{WORK}/serial.sock"
MNT = f"{WORK}/iso"
os.mkdir(MNT)
subprocess.run(["mount", "-o", "loop,ro", ISO, MNT], check=True)

# Boot the way a PC does: USB stick, UEFI with Secure Boot and Microsoft's keys, the ISO's own
# shim, GRUB and kernel. Only the menu is replaced (GRUB's config is not signed), in an
# overlay, by its first entry with a debug shell and no wait.
cfg = open(f"{MNT}/boot/grub2/grub.cfg", "rb").read()
text = cfg.decode()
m = re.search(r"^\s*(linux\S*\s+.*)\n\s*(initrd\S*\s+.*)$", text, re.M)
linux, initrd = re.sub(r"\b(quiet|rhgb|rd\.live\.check)\b", "", m.group(1)), m.group(2)
# Kernel console (and its login prompt) on ttyS0, the root debug shell alone on ttyS1.
linux += " console=ttyS0,115200 systemd.debug_shell=ttyS1"
print("boot:", linux)
assert 'set default="0"' in text and "rd.live.check" not in m.group(1), "the default boot entry is the silent media check"
assert 'menuentry "Start SerrebiOS"' in text and 'CDLABEL=SerrebiOS-MATE-Live-45' in m.group(1)
patched = (text[:text.index("menuentry ")] + f"{linux}\n{initrd}\nboot\n").encode()
assert len(patched) <= len(cfg)
with open(ISO, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as iso:
    at = iso.find(cfg)
    assert at > 0 and at % 2048 == 0 and iso.find(cfg, at + 1) < 0, "grub.cfg not found once in the ISO"
    size = -(-len(cfg) // 2048) * 2048
    sectors = patched.ljust(len(cfg), b"\n") + iso[at + len(cfg):at + size]
open(f"{WORK}/grub.cfg", "wb").write(sectors)
subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", "raw", "-b", os.path.abspath(ISO), f"{WORK}/usb.qcow2"], check=True)
subprocess.run(["qemu-io", "-c", f"write -s {WORK}/grub.cfg {at} {size}", f"{WORK}/usb.qcow2"], check=True, stdout=subprocess.DEVNULL)
shutil.copy("/usr/share/OVMF/OVMF_VARS_4M.ms.fd", f"{WORK}/vars.fd")

# An internal NVMe disk with a Windows partition. Nothing may write to it before someone installs.
DISK = f"{WORK}/windows.img"
subprocess.run(f"""truncate -s {'64G' if INSTALL else '1G'} {DISK} && truncate -s 1022M {WORK}/ntfs.img && mkntfs -q -F -Q -L Windows {WORK}/ntfs.img
printf 'label: gpt\nstart=2048, size=2093056, type=EBD0A0A2-B9E5-4433-87C0-68B6B72699C7\n' | sfdisk -q {DISK}
dd if={WORK}/ntfs.img of={DISK} bs=1M seek=1 conv=notrunc,sparse status=none && rm {WORK}/ntfs.img""", shell=True, check=True)


def disk_hash() -> str:
    with open(DISK, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


untouched = None if INSTALL else disk_hash()

QEMU = [
    "qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-m", "4096", "-smp", "4", "-machine", "q35,smm=on",
    "-global", "driver=cfi.pflash01,property=secure,value=on", "-global", "ICH9-LPC.disable_s3=1",
    "-drive", "if=pflash,format=raw,unit=0,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.secboot.fd",
    "-drive", f"if=pflash,format=raw,unit=1,file={WORK}/vars.fd",
    "-drive", f"if=none,id=win,format=raw,cache=unsafe,file={DISK}", "-device", "nvme,drive=win,serial=windows",
    "-display", "none", "-vga", "virtio",
    # The sound card plays into a WAV file, so the test hears what the session plays.
    "-audiodev", f"wav,id=snd,path={WORK}/audio.wav", "-device", "intel-hda", "-device", "hda-duplex,audiodev=snd",
    "-serial", f"file:{WORK}/console.log",
    "-serial", f"unix:{SOCK},server=on,wait=off",
]
USB = ["-drive", f"if=none,id=usb,format=qcow2,file={WORK}/usb.qcow2",
       "-device", "qemu-xhci", "-device", "usb-storage,drive=usb,removable=on"]


def start(*extra: str) -> tuple[subprocess.Popen, socket.socket]:
    """Start the VM and connect to its serial root shell."""
    vm = subprocess.Popen([*QEMU, *extra])
    time.sleep(3)
    shell = socket.socket(socket.AF_UNIX)
    shell.connect(SOCK)
    shell.settimeout(1)
    return vm, shell


qemu, s = start(*USB)


def run(cmd: str, wait: float = 60) -> str:
    """Run cmd in the serial root shell and return its output."""
    n = time.monotonic_ns()
    mark = f"__END{n}__"
    # Typed as __END""<n>__ so only the command's output, not an echoed command line, matches.
    s.sendall(f'\necho __BEGIN""{n}__; {cmd}; echo __END""{n}__\n'.encode())
    out, end = b"", time.time() + wait
    while time.time() < end and mark.encode() not in out:
        try:
            out += s.recv(65536)
        except socket.timeout:
            pass
    text = out.decode(errors="replace")
    body = text.split(f"__BEGIN{n}__")[-1].split(mark)[0]
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", body)


def wait_for(cmd: str, pattern: str, timeout: float) -> str:
    end = time.time() + timeout
    while time.time() < end:
        out = run(cmd, 20)
        if re.search(pattern, out):
            return out
        time.sleep(5)
    return out


results = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "\n" + detail[-1500:]))


def finish() -> None:
    print(f"{sum(results)}/{len(results)} passed")
    if not all(results):  # keep the VM for a look: vmsh.py SOCKET 'command'
        s.close()
        print(f"VM left running, shell: {SOCK}")
        sys.exit(1)
    qemu.kill()
    subprocess.run(["umount", MNT])
    sys.exit(0)


def shell_ready() -> None:
    print("waiting for the debug shell")
    wait_for("echo shell-ready", "shell-ready", 300)
    run("stty -echo; export TERM=dumb SYSTEMD_PAGER= PAGER=cat")


shell_ready()
identity = run("cat /etc/os-release /etc/system-release; grep ^Name= /usr/share/applications/liveinst.desktop")
check("SerrebiOS identity and installer", all(s in identity for s in (
    'NAME="SerrebiOS"', 'PRETTY_NAME="SerrebiOS 45 (MATE)"', 'SerrebiOS release 45', 'Name=Install SerrebiOS')), identity)
U = "runuser -u liveuser -- env DISPLAY=:0 XDG_CURRENT_DESKTOP=MATE XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus"

sb = run("mokutil --sb-state; cat /sys/kernel/security/lockdown; modprobe nvidia 2>&1; modprobe nouveau 2>&1 && echo nouveau-ok; "
         "dmesg | grep -i -E 'snd|hda|lockdown|secure|nouveau|nvidia|patch' | tail -40")
check("Secure Boot is on", "SecureBoot enabled" in sb, sb)
check("nouveau loads under Secure Boot", "nouveau-ok" in sb, sb)
print(sb)

out = wait_for("pgrep -u liveuser -a -f nix/store.*linda | head -3", "linda", 300)
check("Linda runs in the live session", "linda" in out, out)

# Finds installer controls by role and name, and presses them, as a screen reader does.
UI = base64.b64encode(rb"""
import re, sys, time
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi
S = Atspi.StateType

def nodes():
    desktop = Atspi.get_desktop(0)
    todo = [desktop.get_child_at_index(i) for i in range(desktop.get_child_count())]
    todo = [app for app in todo if app and "firefox" in (app.get_name() or "").lower()]
    while todo:
        node = todo.pop()
        try:
            state = node.get_state_set()
            if state.contains(S.SHOWING):
                yield node, f"{node.get_role_name()} | {(node.get_name() or '').strip()}", state
            todo += filter(None, (node.get_child_at_index(i) for i in reversed(range(node.get_child_count()))))
        except Exception:  # the page replaced this part while we read it
            pass

action, pattern, wait = sys.argv[1], sys.argv[2], float(sys.argv[3])
end = time.time() + wait
while time.time() < end:
    for node, text, state in nodes():
        if re.search(pattern, text) and state.contains(S.ENABLED):
            if action == "press":
                node.get_action_iface().do_action(0)
            elif action == "focus":
                node.get_component_iface().grab_focus()
            print("found", text)
            sys.exit()
    time.sleep(1)
print("not found:", pattern)
for _, text, state in nodes():
    print("  ", text[:150], "" if state.contains(S.ENABLED) else "(disabled)")
""").decode()


def ui(action: str, pattern: str, wait: int = 60) -> bool:
    out = run(f"{U} python3 /tmp/ui.py {action} '{pattern}' {wait}", wait + 60)
    ok = "found " in out and "not found" not in out
    if not ok:
        print(out)
    return ok


def fill(text: str) -> None:
    run(f"sleep 1; {U} xdotool key ctrl+a sleep .5 type --delay 80 '{text}'; sleep 1")


if INSTALL:
    PASSPHRASE = "correct horse 45"
    run(f"echo {UI} | base64 -d >/tmp/ui.py")
    # Close Linda's welcome window, which holds the focus.
    wait_for(f"{U} xdotool getactivewindow getwindowname", "Welcome to Linda", 60)
    run(f"{U} xdotool key Escape; {U} xhost +si:localuser:root; "
        "(PKEXEC_UID=1000 DISPLAY=:0 setsid liveinst >/tmp/liveinst.log 2>&1 < /dev/null &)")
    steps = [ui("press", r"^button \| Next$", 300), ui("find", r"^heading \| Date and time"),
             ui("press", r"^button \| Next$"), ui("find", r"^heading \| How would you like"),
             ui("press", r"^radio button \| Use entire disk"), ui("press", r"^button \| Next$"),
             ui("find", r"^check box \| Encrypt my data"), ui("press", r"^button \| Next$"),
             ui("focus", r"^entry \| Full name")]
    fill("Test User")
    steps.append(ui("focus", r"^password text"))
    fill(PASSPHRASE)
    run(f"{U} xdotool key Tab sleep .5 key Tab")
    fill(PASSPHRASE)
    steps += [ui("press", r"^button \| Next$"), ui("find", r"Test User \(")]
    check("The installer reaches its review page with named controls", all(steps), str(steps))
    check("The review says Windows will be deleted", ui("find", "Windows will be deleted"))
    before = run("blkid /dev/nvme0n1p1")
    check("The disk still holds Windows on the review page", 'LABEL="Windows"' in before, before)
    ui("press", r"^check box \| I understand")
    pressed = ui("press", r"^button \| Erase data and install")
    done = pressed and ui("find", r"Successfully installed|Installation failed", 1500) and ui("find", "Successfully installed", 5)
    check("The installer erases the disk and finishes", done)
    if not done:
        print(run("grep -hE 'rsync: |rsync error|^ERROR|Error: ' /tmp/packaging.log | cut -c1-400 | tail -20; "
                  "grep -hE ' (ERR|CRT) ' /tmp/anaconda.log /tmp/storage.log | tail -20; lsblk /dev/nvme0n1"))
        finish()
    # Only this test needs a serial root shell in the installed system.
    added = run("mkdir -p /tmp/boot; mount /dev/nvme0n1p2 /tmp/boot && "
                "sed -i '/^options /s/$/ console=ttyS0,115200 systemd.debug_shell=ttyS1/' /tmp/boot/loader/entries/*.conf; "
                "cat /tmp/boot/loader/entries/*.conf; umount /tmp/boot; sync")
    print(added)
    s.sendall(b"\nsystemctl poweroff\n")
    qemu.wait(180)
    s.close()
    qemu, s = start()
    shell_ready()
    system = run("findmnt -no SOURCE,FSTYPE /; mokutil --sb-state; getent passwd 1000; id liveuser; cat /etc/os-release; cat /proc/cmdline")
    check("The installed system starts from the disk with Secure Boot on", "/dev/nvme0n1p3" in system and "btrfs" in system
          and "SecureBoot enabled" in system and ":Test User:" in system and 'PRETTY_NAME="SerrebiOS 45 (MATE)"' in system
          and "rd.live.image" not in system, system)
    check("The live user is gone", "no such user" in system, system)
    ssd = run("basename $(readlink -f /sys/block/nvme0n1/device/device/driver); cat /sys/block/nvme0n1/queue/scheduler; "
              "grep -c 'nvme0q[1-9]' /proc/interrupts; lsblk -no NAME,TYPE /dev/nvme0n1")
    print(ssd)
    check("The disk uses the kernel's NVMe driver with one queue per CPU", ssd.split()[:1] == ["nvme"]
          and re.search(r"(?m)^[4-9]\s*$", ssd) and "crypt" not in ssd, ssd)
    out = wait_for("pgrep -a -u lightdm orca", "orca", 180)
    check("Orca speaks at the login screen", "orca" in out, out + run("pgrep -a -u lightdm"))
    run("DISPLAY=:0 XAUTHORITY=$(ls /run/lightdm/root/:0 /var/run/lightdm/root/:0 2>/dev/null | head -1) "
        f"xdotool sleep 5 type --delay 80 '{PASSPHRASE}'; "
        "DISPLAY=:0 XAUTHORITY=/run/lightdm/root/:0 xdotool key Return")
    out = wait_for("pgrep -u 1000 -a -f nix/store.*linda | head -3", "linda", 240)
    check("Linda starts after login", "linda" in out, out + run("loginctl; journalctl -b -p err --no-pager | tail -20"))
    U = U.replace("liveuser", run("id -nu 1000").strip())
    # Evolution and others keep sign-in tokens here. Login must open it, or they ask again each time.
    store = run(f"{U} busctl --user call org.freedesktop.secrets /org/freedesktop/secrets/aliases/default "
                "org.freedesktop.DBus.Properties Get ss org.freedesktop.Secret.Collection Locked; "
                f"echo -n kept | {U} timeout 10 secret-tool store --label test app test; {U} timeout 10 secret-tool lookup app test")
    check("The login password opens the password store", "v b false" in store and "kept" in store, store)
    voice = run(f"{U} gsettings get org.mate.interface accessibility; systemctl is-active driver-install.timer; systemctl --failed --no-legend")
    print(voice)
    check("Accessibility is on and driver updates are scheduled", voice.split()[:2] == ["true", "active"], voice)
    place = run("curl -fsS https://geoip.fedoraproject.org/city | python3 -c 'import json, sys; print(json.load(sys.stdin)[\"time_zone\"])'").strip()
    zone = "timedatectl show --property=Timezone --value"
    found = run(f"{zone}; systemctl is-enabled serrebios-timezone; ls /var/lib/serrebios")
    check("The installer detected the time zone online", "/" in place and found.split() == [place, "enabled", "timezone-checked"], place + found)
    # As after an offline installation: New York, and nothing detected.
    run(f"sed -i '/Geoloc: using timezone/d' /var/log/anaconda/anaconda.log; timedatectl set-timezone America/New_York; rm /var/lib/serrebios/timezone-checked; "
        "nmcli networking off; systemctl restart serrebios-timezone; sleep 3")
    offline = run(f"{zone}; ls /var/lib/serrebios")
    run("nmcli networking on")
    online = wait_for(f"{zone}; ls /var/lib/serrebios", "timezone-checked", 120)
    check("The time zone is set once an offline installation goes online", offline.split() == ["America/New_York"]
          and online.split() == [place, "timezone-checked"], f"{place}\n{offline}\n{online}" + run("systemctl status serrebios-timezone"))
    finish()

env = run("tr '\\0' '\\n' </proc/$(pgrep -u liveuser -x mate-session | head -1)/environ | grep -E 'ACCESSIBILITY|QT_|GTK_MODULES'")
check("accessibility variables in the session", "ACCESSIBILITY_ENABLED=1" in env and "QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1" in env, env)
gs = run(f"{U} gsettings get org.mate.interface accessibility; {U} gsettings get org.gnome.desktop.interface toolkit-accessibility")
check("accessibility gsettings on", gs.count("true") >= 2, gs)
keys = run(f"{U} gsettings list-recursively org.mate.Marco.global-keybindings | grep switch-to-workspace-")
check("Ctrl+Super+Arrow switches workspaces", all(
    f"switch-to-workspace-{d.lower()} '<Control><Super>{d}'" in keys
    for d in ("Left", "Right", "Up", "Down")), keys)
apps = run(f"{U} fenrir --check-config && for app in fenrir fastedit fastsmrw fastplay fastroute frplay; do "
           'exe=$(command -v "$app") && test -x "$exe" && ! ldd "$exe" | grep "not found" || break; '
           'test "$app" = frplay || test -s /usr/local/share/applications/$app.desktop || break; echo "ready $app"; done')
check("Fenrir and Fast apps installed with runtime libraries", apps.count("ready ") == 6, apps)
radio = run("exe=$(readlink -f $(command -v blindradio)) && ! ldd $exe | grep 'not found' && "
            "test -s /usr/local/share/applications/blindradio.desktop && echo radio-ok")
check("BlindRadio installed with runtime libraries", "radio-ok" in radio, radio)
keyd = run("keyd check /etc/keyd/serrebios.conf; systemctl is-enabled keyd; systemctl show keyd -p ActiveState -p ConditionResult")
check("Fn key map is valid and stays off on other computers", "No errors" in keyd and "enabled" in keyd
      and "ActiveState=inactive" in keyd and "ConditionResult=no" in keyd, keyd)
trim = run("rpm -q marco mate-desktop vlc >/dev/null && test -x /usr/local/bin/serrebitorrent && "
           "! rpm -q --quiet compiz && ! rpm -q --quiet parole && ! rpm -q --quiet transmission-gtk && echo trim-ok")
check("Marco, VLC and SerrebiTorrent kept without duplicate apps", "trim-ok" in trim, trim)
slim = run("rpm -q pluma evolution evolution-ews seadrive-gui seadrive-daemon dropbox onedrive rclone python3-caja && "
           "test -x /usr/local/bin/serrebios-cloud && "
           "test -f /usr/share/caja-python/extensions/serrebios_cloud.py && "
           "test ! -d /var/cache/fauxdacious-src && test ! -d /var/cache/openevv-src && "
           "! rpm -q --quiet libreoffice-core && ! rpm -q --quiet thunderbird && echo slim-ok")
check("Pluma, Evolution and cloud clients installed without office suite or build caches", "slim-ok" in slim, slim)
evolution = run("rpm -q --qf '%{VERSION}\\n' evolution evolution-data-server evolution-ews")
versions = re.findall(r"(?m)^(\d+)\.(\d+)\.\d+\r?$", evolution)
check("Evolution, Data Server and EWS are at least 3.63", len(versions) == 3 and
      all(tuple(map(int, version)) >= (3, 63) for version in versions), evolution)
evolution = run("ldd /usr/bin/evolution /usr/libexec/evolution-data-server/evolution-oauth2-handler")
check("Evolution and its OAuth2 handler resolve runtime libraries", "libevolution-shell" in evolution and
      "evolution-oauth2-handler:" in evolution and "not found" not in evolution, evolution)
evolution = run(f"{U} gsettings get org.gnome.evolution.shell skip-warning-dialog")
check("Evolution skips the development notice", bool(re.search(r"(?m)^true\r?$", evolution)), evolution)
cloud = run(f"{U} systemctl --user is-enabled onedrive.service; "
            "pgrep -u liveuser -ax 'onedrive|dropbox|seadrive-gui|seadrive|rclone' || echo idle")
check("Cloud clients wait for user setup", "disabled" in cloud and "idle" in cloud, cloud)

# Restart Linda with speech logging, then open the installer.
run("pkill -u liveuser -f nix/store.*bin/linda; sleep 3")
run(f"({U} setsid /usr/local/bin/linda --debug-logging >/dev/null 2>&1 < /dev/null &)")
LOG = "/home/liveuser/.local/state/linda/nvda.log"
out = wait_for(f"grep -c -i 'speak' {LOG}", r"(?m)^[1-9]", 120)
check("Linda speaks after restart", bool(re.search(r"^[1-9]", out.strip(), re.M)), run(f"tail -30 {LOG}"))
voice = wait_for(f"grep 'Loaded synthDriver' {LOG} | tail -1", "Loaded", 30)
check("Linda loads ReLoq C by default", "Loaded synthDriver reloqC" in voice, voice)
volume = run(f"{U} wpctl get-volume @DEFAULT_AUDIO_SINK@")
check("Fresh audio output starts at 70 percent", "Volume: 0.70" in volume and "MUTED" not in volume, volume)
volume = run(f"{U} pactl get-source-volume @DEFAULT_SOURCE@; {U} pactl get-default-source")
level = re.search(r": (\d+) /", volume)
check("Fresh audio input starts at 20000 of 65536", bool(level) and abs(int(level[1]) - 20000) < 100
      and "alsa_input" in volume, volume)


def loud_bytes() -> int:
    """How many 16-bit samples in the VM's sound output are above near-silence."""
    data = open(f"{WORK}/audio.wav", "rb").read()[44:]
    return sum(1 for i in range(0, len(data) - 1, 2) if abs(int.from_bytes(data[i:i + 2], "little", signed=True)) > 500)


before = loud_bytes()
run(f"{U} xdotool key ctrl+alt+d 2>/dev/null; {U} mate-terminal >/dev/null 2>&1 & sleep 15")
heard = loud_bytes() - before
check("speech reaches the sound card", heard > 1000,
      f"{heard} loud samples\n" + run(f"{U} wpctl status; {U} pactl list sinks short; tail -20 {LOG}", 30))
run("pkill -u liveuser mate-terminal; sleep 3")  # its focus would keep the installer from being read

run(f"{U} xdotool key Super_L")
launcher = wait_for(f"{U} xdotool getactivewindow getwindowname", "Applications", 12)
if "Applications" in launcher:
    run(f"{U} xdotool type pluma; {U} xdotool key Return")
    launcher = wait_for(f"{U} xdotool getactivewindow getwindowname", "Pluma", 15)
check("Windows key search launches Pluma with Enter", "Pluma" in launcher, launcher)
old = run("pgrep -u liveuser -x xcape").split()
run("pkill -KILL -u liveuser -x xcape")
new = wait_for("pgrep -u liveuser -x xcape", r"\d", 20).split()
run(f"{U} xdotool keydown Super_L sleep 1.5 keyup Super_L")
launcher = wait_for(f"{U} xdotool getactivewindow getwindowname", "Applications", 12)
check("The Windows key works after xcape dies and after a slow tap", len(old) == len(new) == 1 and old != new
      and "Applications" in launcher, f"{old} {new} {launcher}")
leak = run("grep -c 'key event' /home/liveuser/.xsession-errors /home/liveuser/.cache/*/*.log 2>/dev/null; "
           "journalctl -b --no-pager | grep -c 'Intercepted key event'")
check("No log records the keys pressed", not re.search(r"(?m)(^|:)[1-9]\d*\s*$", leak), leak)
run(f"{U} xdotool key Escape; sleep 1")


def hear(keys: str, pattern: str, wait: int = 10) -> str:
    """Press keys and return what Linda says, waiting until pattern is spoken."""
    return run(f"start=$(stat -c%s {LOG}); {U} xdotool key {keys}; "
               f"for i in $(seq {wait * 4}); do tail -c +$((start+1)) {LOG} | grep -a Speaking | grep -qE \"{pattern}\" && break; sleep .25; done; "
               f"tail -c +$((start+1)) {LOG} | grep -a Speaking", wait + 20)


spoken = hear("alt+F1", "'Applications', 'subMenu'") + hear("Down", "'Accessories', 'subMenu'")
check("Alt+F1 opens the panel menu and Linda reads it", "'Applications', 'subMenu'" in spoken and "'Accessories'" in spoken, spoken)
run(f"{U} xdotool key Escape Escape; sleep 1")
active = f"{U} xdotool getactivewindow getwindowname"
# Hold the Windows key like a person does: xcape takes xdotool's instant chord for a tap.
chord = "keydown Super_L sleep 0.1 key {} sleep 0.1 keyup Super_L"
for label, keys in (("Ctrl+Alt+D", "key ctrl+alt+d"), ("Windows+D", chord.format("d"))):
    run(f"{U} xdotool {keys}")
    shown = wait_for(active, "Desktop", 8)
    run(f"{U} xdotool {keys}")
    back = wait_for(active, "Pluma", 8)
    check(f"{label} shows the desktop and returns to the app", "Desktop" in shown and "Pluma" in back, shown + back)
run(f"{U} xdotool {chord.format('m')}")
shown = wait_for(active, "Desktop", 8)
state = run(f"{U} xprop -id $({U} xdotool search --class pluma | tail -1) WM_STATE")
check("Windows+M minimizes apps and focuses the desktop", "Desktop" in shown and "Iconic" in state, shown + state)
run("pkill -u liveuser -x pluma; sleep 1")
run(f"{U} xdotool key Super_L")
wait_for(active, "Applications", 12)
spoken = hear("Tab", "'Matching applications'") + hear("Tab", "'Folders'") + hear("Down", "'Downloads'")
check("Tab reaches the user folders in app search", "'Folders'" in spoken and "'Downloads'" in spoken, spoken)
spoken = hear("Tab", "'Power'") + hear("Return", "'Sleep'") + "".join(hear("Down", word) for word in
                                                                    ("Hibernate", "Hybrid sleep", "Log out", "Restart", "Shut down", "Change boot option"))
check("Linda reads the Power menu", all(word in spoken for word in ("Sleep", "Hibernate", "Hybrid sleep", "Log out", "Restart", "Shut down", "Change boot option")), spoken)
run(f"{U} xdotool key Escape sleep 1 key shift+Tab sleep 1 key Return")
folder = wait_for(active, "Downloads", 15)
check("Enter opens the Downloads folder", "Downloads" in folder, folder)
run(f"{U} xdotool key alt+F4; sleep 1")
# SeaDrive links from Caja's context menu, with a stand-in for the account, library and server.
SEA = base64.b64encode(b"""
import http.server, json, pathlib, sqlite3, urllib.parse
home = pathlib.Path.home()
(home / ".seadrive/data").mkdir(parents=True)
(home / "SeaDrive/My Libraries/Docs/Sub").mkdir(parents=True)
(home / "SeaDrive/My Libraries/Docs/Sub/plum & pear.txt").write_text("x")
url = "http://127.0.0.1:8099"
db = sqlite3.connect(home / ".seadrive/accounts.db")
db.execute("CREATE TABLE Accounts (url, username, token)")
db.execute("INSERT INTO Accounts VALUES (?, 'u', 'secret')", (url,))
db.commit()
db = sqlite3.connect(home / ".seadrive/data/repo.db")
db.execute("CREATE TABLE AccountRepos (server, username, repo_id, name, display_name, mtime)")
db.execute("INSERT INTO AccountRepos VALUES (?, 'u', 'repo-1', 'Docs', 'My Libraries/Docs', 0)", (url,))
db.commit()
links = []
class Server(http.server.BaseHTTPRequestHandler):
    def answer(self, form):
        form = {k: v[0] for k, v in urllib.parse.parse_qs(form).items()}
        good = self.headers["Authorization"] == "Token secret" and form == {"repo_id": "repo-1", "path": "/Sub/plum & pear.txt"}
        if good and self.command == "POST":
            links.append({"link": f"{url}/f/made-{len(links) + 1}/", "is_expired": False})
        body = json.dumps((links[-1] if self.command == "POST" else links) if good else {"error_msg": "bad request"}).encode()
        self.send_response(200 if good else 400)
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        self.answer(urllib.parse.urlsplit(self.path).query)
    def do_POST(self):
        self.answer(self.rfile.read(int(self.headers["Content-Length"])).decode())
http.server.HTTPServer(("127.0.0.1", 8099), Server).serve_forever()
""").decode()
run(f"echo {SEA} | base64 -d >/tmp/sea.py; ({U} HOME=/home/liveuser setsid python3 /tmp/sea.py >/tmp/sea.log 2>&1 </dev/null &)")
wait_for("ss -ltn", ":8099", 20)
run(f"({U} HOME=/home/liveuser setsid caja --select '/home/liveuser/SeaDrive/My Libraries/Docs/Sub/plum & pear.txt' >/dev/null 2>&1 </dev/null &)")
wait_for(active, "Sub", 15)


def copy_link(where: str, label: str, link: str) -> None:
    """Choose a context menu item in Caja by what Linda says, and compare the clipboard."""
    spoken = hear("shift+F10", "menu", 5)
    for _ in range(30):
        if label in spoken:
            break
        spoken += hear("Down", "menuItem|subMenu|unavailable", 3)
    told = hear("Return", "link copied", 10)
    copied = run(f"timeout 5 {U} xclip -selection clipboard -o")
    check(f"{where}: {label} works from Caja and Linda says so", label in spoken and copied.strip() == link and "link copied" in told,
          f"{copied}\n{told}\n{spoken}" + run("cat /tmp/sea.log"))


copy_link("SeaDrive", "Copy share link", "http://127.0.0.1:8099/f/made-1/")
copy_link("SeaDrive", "Copy download link", "http://127.0.0.1:8099/f/made-1/?dl=1")
run(f"{U} xdotool key alt+F4; pkill -f /tmp/sea.py; rm -rf /home/liveuser/SeaDrive /home/liveuser/.seadrive; sleep 1")

# Google Drive: rclone's real mount over a local folder, and a stand-in for the one command that needs an account.
run(f"""{U} HOME=/home/liveuser sh -c 'mkdir -p ~/.config/rclone /tmp/gd; echo x >"/tmp/gd/plum & pear.txt"
printf "[googledrive]\\ntype = alias\\nremote = /tmp/gd\\n" >~/.config/rclone/rclone.conf'
cat >/usr/local/bin/rclone <<'E'
#!/bin/sh
[ "$1 $2" = "link googledrive:plum & pear.txt" ] && echo "https://drive.google.com/open?id=ID-1" || {{ echo "unexpected: $*" >&2; exit 1; }}
E
chmod 755 /usr/local/bin/rclone""")
mounted = run(f"{U} systemctl --user start serrebios-googledrive.service; findmnt -no FSTYPE /home/liveuser/GoogleDrive; {U} ls /home/liveuser/GoogleDrive")
check("Google Drive mounts at ~/GoogleDrive", "fuse.rclone" in mounted and "plum & pear.txt" in mounted, mounted)
run(f"({U} HOME=/home/liveuser setsid caja --select '/home/liveuser/GoogleDrive/plum & pear.txt' >/dev/null 2>&1 </dev/null &)")
wait_for(active, "GoogleDrive", 15)
copy_link("Google Drive", "Copy share link", "https://drive.google.com/open?id=ID-1")
copy_link("Google Drive", "Copy download link", "https://drive.google.com/uc?export=download&id=ID-1")
run(f"{U} xdotool key alt+F4; {U} systemctl --user stop serrebios-googledrive.service; rm -rf /usr/local/bin/rclone /home/liveuser/GoogleDrive "
    "/home/liveuser/.config/rclone /tmp/gd; sleep 1")

told = "".join(hear(key, word) for key, word in (("XF86AudioLowerVolume", "Volume 65%'"), ("XF86AudioMute", "muted"), ("XF86AudioMute", "65%'"),
                                                 ("XF86AudioRaiseVolume", "Volume 70%")))
check("Linda says the volume after its keys", all(word in told for word in ("'Volume 65%'", "'Volume 65%, muted'", "'Volume 70%'")), told)

# No radio here, so this covers the launcher entry and the message without an adapter.
run(f"{U} xdotool key Super_L")
wait_for(active, "Applications", 12)
run(f"{U} xdotool type --delay 80 wifi")
spoken = hear("Return", "Wi-Fi adapter", 15)
check("App search opens WiFi Settings and Linda reads its status", "WiFi Settings" in spoken and "No Wi-Fi adapter found" in spoken, spoken)
run(f"{U} xdotool key alt+F4; sleep 1")

# No camera either. Moving a real shutter needs a person and a laptop.
run(f"{U} xdotool key Super_L")
wait_for(active, "Applications", 12)
run(f"{U} xdotool type --delay 80 'camera shutter'")
spoken = hear("Return", "reports its shutter", 15)
check("App search opens Check camera shutter and Linda says the result", "No camera here reports its shutter" in spoken, spoken)

fenrir = run(f"{U} fenrir -write-config /tmp/fenrir-live.toml; grep -E '^(module|rate) ' /tmp/fenrir-live.toml; "
             # SELinux stops the speech service when this root shell starts it, so let the user's own manager do it.
             f"{U} systemd-run --user --quiet --pipe --wait spd-say -O")
check("Fenrir uses ReLoq C at Linda's speed", "module = 'reloq'" in fenrir and "rate = 22" in fenrir and "\nreloq" in fenrir.replace("\r", ""), fenrir)

# The container itself needs a download of about 400 MB, so this stops at the live session's message.
debian = run(f"rpm -q podman distrobox; grep liveuser /etc/subuid; readlink /usr/local/bin/apt-get; {U} apt-get update; "
             f"{U} gio mime application/vnd.debian.binary-package | head -1")
check("apt-get and .deb files use the Debian container", debian.count("not installed") == 0 and "liveuser:" in debian
      and "Install SerrebiOS and restart before using Debian programs." in debian and "debian-install-package.desktop" in debian, debian)

# Keep the speech test independent of mirrors and today's available updates.
settings = run(f"{U} flatpak override --system --show; rpm -q xdg-desktop-portal-gtk at-spi2-core")
check("Flatpak accessibility for Linda and Orca", all(value in settings for value in (
    "GTK_A11Y=atspi", "ACCESSIBILITY_ENABLED=1", "QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1",
    "unset-environment=NO_AT_BRIDGE", "xdg-desktop-portal-gtk-", "at-spi2-core-")), settings)
bitwarden = run("flatpak --system info --show-ref com.bitwarden.desktop; "
                "flatpak --system info --show-origin com.bitwarden.desktop")
check("Bitwarden is installed from Flathub stable",
      "app/com.bitwarden.desktop/x86_64/stable" in bitwarden and "flathub" in bitwarden, bitwarden)
store = run("rpm -q dnfdragora dnfdragora-updater; "
            "grep '^Name=' /usr/local/share/applications/serrebios-{store,updates}.desktop")
check("App Store and Software Updates replace Dragora", store.count("not installed") == 2
      and "Name=App Store" in store and "Name=Software Updates" in store, store)
run("mkdir -p /tmp/store-test; printf '%s\\n' '#!/bin/sh' "
    "'echo \"apricot.x86_64|1|Fruit browser\"' 'echo \"plum.noarch|2|Fruit editor\"' "
    "'echo \"speech-dispatcher.x86_64|3|Speech service\"' "
    ">/tmp/store-test/dnf5; printf '%b\\n' '#!/bin/sh' "
    "'if [ \"$1\" = list ]; then echo \"org.example.Fruit\\tx86_64\\tstable\\tFruit reader\\t1\\tuser\"; exit; fi' "
    "'echo \"app/org.example.Fruit/x86_64/stable\\tFruit reader\"' "
    ">/tmp/store-test/flatpak; chmod 755 /tmp/store-test/{dnf5,flatpak}; "
    f"({U} PATH=/tmp/store-test:/usr/local/bin:/usr/bin setsid serrebios-store "
    ">/tmp/store.log 2>&1 </dev/null &)")
wait_for(f"{U} xdotool getactivewindow getwindowname", "App Store", 20)
run(f"{U} xdotool type fruit")
for key, button in (("Return", "Install selected"), ("alt+c", "Update all")):
    spoken = run(f"start=$(stat -c%s {LOG}); {U} xdotool key {key} sleep 3 key Down sleep 2 key Tab sleep 2; "
                 f"tail -c +$((start+1)) {LOG} | grep -i speak | tail -15")
    check(f"Linda reads packages and {button}", "Fruit editor" in spoken and button in spoken,
          spoken + run("cat /tmp/store.log"))
spoken = run(f"start=$(stat -c%s {LOG}); {U} xdotool key alt+y sleep 1 key alt+c sleep 3; "
             f"tail -c +$((start+1)) {LOG} | grep -i speak | tail -12")
check("Linda reads Flatpak updates", "Fruit reader" in spoken, spoken + run("cat /tmp/store.log"))
spoken = run(f"start=$(stat -c%s {LOG}); {U} xdotool key alt+b sleep 1 key alt+y sleep 1 key alt+l sleep 3; "
             f"tail -c +$((start+1)) {LOG} | grep -i speak | tail -15")
check("Linda reads the Accessibility category listing", "Speech service" in spoken, spoken + run("cat /tmp/store.log"))
spoken = run(f"start=$(stat -c%s {LOG}); {U} xdotool key alt+d sleep 4; "
             f"{U} xdotool type --delay 150 pluma; sleep 1; {U} xdotool key Return sleep 2; "
             f"tail -c +$((start+1)) {LOG} | grep -i speak")
check("Linda reads installed apps", "pluma" in spoken.lower() and "Installed apps" in spoken,
      spoken + run("cat /tmp/store.log"))
spoken = hear("alt+v", "1 of [0-9]", 90) + hear("End", "Working") + hear("Tab", "Install and update drivers")
check("Linda reads the Drivers tab", "driver" in spoken and "Working." in spoken and "Install and update drivers" in spoken,
      spoken + run("cat /tmp/store.log"))
run(f"{U} xdotool key alt+F4; sleep 1")

# Exercise the actual Marco grabs and Linda's browse-mode commands in a local table.
desk = run(f"{U} xdotool set_desktop 0 sleep 1 key ctrl+super+Right sleep 1 get_desktop "
           "key ctrl+super+Left sleep 1 get_desktop")
check("workspace switching works in both directions", desk.split() == ["1", "0"], desk)
run("echo '<title>Cell test</title><p>Start</p><table border=1><tr><td>Apricot</td><td>Birch</td></tr>"
    "<tr><td>Cedar</td><td>Dogwood</td></tr></table>' >/tmp/cells.html; "
    f"{U} mkdir -p /tmp/cell-profile; "
    f"({U} setsid firefox --no-remote --profile /tmp/cell-profile file:///tmp/cells.html "
    ">/tmp/cell-firefox.log 2>&1 </dev/null &)")
wait_for(f"{U} xdotool search --onlyvisible --class firefox", r"\d+", 60)
run(f"{U} xdotool search --onlyvisible --class firefox windowactivate --sync")
title = wait_for(f"{U} xdotool getactivewindow getwindowname", "Cell test", 30)
check("Firefox table has focus", "Cell test" in title, title)
# Stop automatic reading before jumping to the first cell.
run(f"{U} xdotool sleep 3 key Escape key ctrl sleep 1 key ctrl+Home sleep 1 key t sleep 2 key ctrl+alt+Home sleep 1")
for direction, cell in (("Right", "Birch"), ("Down", "Dogwood"), ("Left", "Cedar"), ("Up", "Apricot")):
    spoken = run(f"start=$(stat -c%s {LOG}); {U} xdotool key ctrl+alt+{direction}; sleep 2; "
                 f"tail -c +$((start+1)) {LOG} | grep -i speak | tail -10")
    check(f"Linda reads {cell} on Ctrl+Alt+{direction}", cell in spoken, spoken)
run(f"{U} xdotool key ctrl+w; sleep 3")

run(f"{U} xhost +si:localuser:root; (PKEXEC_UID=1000 DISPLAY=:0 setsid liveinst >/tmp/liveinst.log 2>&1 < /dev/null &)")
out = wait_for("pgrep -a -f 'firefox.*anaconda|anaconda-webui|slitherer' | head -3", "firefox", 240)
check("installer opens in Firefox", "firefox" in out and "slitherer" not in out, out + run("tail -20 /tmp/liveinst.log"))
time.sleep(30)
spoken = run(f"grep -i -E 'speak' {LOG} | tail -40", 30)
check("Linda speaks the installer", bool(re.search(r"(?i)anaconda|install|serrebios|welcome|language", spoken)), spoken)

disk = run("sync; lsblk -no NAME,LABEL,MOUNTPOINTS /dev/nvme0n1")
check("The live session and the open installer leave the internal disk unchanged",
      "Windows" in disk and "/" not in disk and disk_hash() == untouched, disk)
ntfs = run("rpm -q ntfs-3g ntfsprogs; ls /etc/polkit-1/rules.d/")
check("NTFS support present", "ntfs-3g-" in ntfs and "50-mount-internal-drives.rules" in ntfs, ntfs)
drv = run("KV=$(uname -r); find /usr/lib/modules/$KV -name 'nvidia.ko*' | head -1; "
          "modinfo -p snd_hda_intel | grep -o '^patch:'; grep -h PATCH_LOADER /usr/lib/modules/$KV/config; "
          "ls /usr/lib/firmware/serrebios-hda.fw; rpm -q alsa-firmware akmod-nvidia xorg-x11-drv-nvidia >/dev/null && echo pkgs-ok; "
          "systemctl is-active gpu-fallback-nouveau; systemctl is-enabled live-sound-report.timer akmods")
check("all drivers present", all(x in drv for x in ("nvidia.ko", "patch:", "PATCH_LOADER=y", "hda.fw", "pkgs-ok")), drv)
check("Driver services enabled and automatic NTFS reports disabled", "disabled" in drv and drv.count("enabled") == 1 and "\nactive" in drv, drv)
repos = run("dnf5 repo list --enabled")
check("RPM Fusion Free and Nonfree enabled with their source packages",
      all(re.search(rf"(?m)^rpmfusion-{kind}{part}{source}\s", repos) for kind in ("free", "nonfree")
          for part in ("", "-updates", "-tainted") for source in ("", "-source")), repos)
ae9 = run("modinfo -F vermagic snd-hda-codec-creative-ae9; uname -r; cat /usr/lib/udev/rules.d/00-ae9-override.rules; "
          "command -v ae9-get-firmware innoextract")
check("Sound Blaster AE-9 driver matches the kernel and claims the card",
      ae9.count(run("uname -r").strip()) == 2 and "driver_override" in ae9 and "bin/innoextract" in ae9
      and "bin/ae9-get-firmware" in ae9, ae9)
# Hardware of three real PCs with the kernel module for each device: Alienware Area-51 R7,
# then Lenovo IdeaPad 82X7, then ASUS ROG Strix GL10CS.
PC = {"pci:v000010DEd00001F08sv00001028sd00003758bc03sc00i00": "nvidia", "pci:v000010DEd000010F9sv00001028sd00003758bc04sc03i00": "snd_hda_intel",
      "pci:v000010DEd00001ADBsv00001028sd00003758bc0Csc80i00": "i2c_nvidia_gpu", "pci:v00001022d00001457sv00001028sd00000901bc04sc03i00": "snd_hda_intel",
      "pci:v00001102d00000010sv00001102sd00000071bc04sc03i00": "snd_hda_codec_creative_ae9", "pci:v0000168Cd0000003Esv00001028sd00000310bc02sc80i00": "ath10k_pci",
      "pci:v00001969d0000E0B1sv00001028sd00000901bc02sc00i00": "alx", "pci:v0000144Dd0000A808sv0000144Dsd0000A801bc01sc08i02": "nvme",
      "pci:v00001022d000043B6sv00001028sd00000901bc01sc06i01": "ahci", "pci:v00001022d000043BAsv00001028sd00000901bc0Csc03i30": "xhci_pci",
      "usb:v1235p8210d0100dc00dsc00dp00ic01isc01ip20in00": "snd_usb_audio",
      "pci:v00008086d0000A7A1sv000017AAsd00003C96bc03sc00i00": "i915", "pci:v00008086d000051F1sv00008086sd00000274bc02sc80i00": "iwlwifi",
      "pci:v00008086d000051CAsv000017AAsd00003858bc04sc01i00": "snd_sof_pci_intel_tgl", "hdaudio:v10EC0257r00100001a01": "snd_hda_codec_alc269",
      "pci:v000010ECd0000522Asv000017AAsd000038B7bcFFsc00i00": "rtsx_pci", "pci:v00008086d000051E8sv000017AAsd00003845bc0Csc80i00": "intel_lpss_pci",
      "pci:v00001344d00005425sv00001344sd00002100bc01sc08i02": "nvme", "acpi:PNP0C50:": "i2c_hid_acpi", "acpi:VPC2004:": "ideapad_laptop",
      "usb:v13D3p54B1d2209dcEFdsc02dp01ic0Eisc01ip00in00": "uvcvideo", "usb:v8087p0026d0002dcE0dsc01dp01icE0isc01ip01in00": "btusb",
      "pci:v000010DEd00002182sv00001043sd000086ABbc03sc00i00": "nvidia", "pci:v000010ECd00008168sv00001043sd0000205Fbc02sc00i00": "r8169",
      "pci:v00008086d0000A370sv00008086sd00000034bc02sc80i00": "iwlwifi", "pci:v00008086d0000A348sv00001043sd00002180bc04sc03i00": "snd_hda_intel",
      "hdaudio:v10EC0887r00100000a01": "snd_hda_codec_alc882", "pci:v00008086d00002822sv00001043sd000013C1bc01sc04i00": "ahci",
      "usb:v8087p0AAAd0002dcE0dsc01dp01icE0isc01ip01in00": "btusb"}
missing = [alias for alias, module in PC.items() if module not in run(f"modprobe -R '{alias}'").split()]
firmware = run("cd /usr/lib/firmware && ls ath10k/QCA6174/hw3.0/board-2.bin* iwlwifi-so-a0-hr-b0-89* iwlwifi-9000-pu-b0-jf-b0-* "
               "intel/ibt-19-0-4.sfi* intel/ibt-17-16-1.sfi* intel/sof/sof-rpl.ri* i915/adlp_dmc.bin* rtl_nic/rtl8168h-2.fw* 2>&1; modinfo -n btusb uvcvideo ucsi_ccg alienware_wmi xpad tun ovpn; "
               "rpm -q thermald tailscale printer-driver-brlaser sane-airscan fwupd NetworkManager-{openvpn,l2tp,pptp,sstp,strongswan}-gnome")
check("The three reference PCs' hardware has drivers", not missing and "cannot access" not in firmware
      and "ERROR" not in firmware and "not installed" not in firmware, f"{missing}\n{firmware}")
found = run("serrebios-drivers match pci:v000010DEd00001F08sv0sd0bc03sc00i00; serrebios-drivers match pci:v000010DEd00001B81sv0sd0bc03sc00i00; "
            "serrebios-drivers match pci:v000014E4d00004331sv0sd0bc02sc80i00; serrebios-drivers match pci:v0000168Cd0000003Esv0sd0bc02sc80i00; "
            "serrebios-drivers match usb:v27C6p550Ad0100")
check("Driver detection picks the right package", found.split() == [
    "xorg-x11-drv-nvidia", "xorg-x11-drv-nvidia-580xx", "broadcom-wl", "none", "libfprint-tod-goodix"], found)
hardware = run(f"{U} serrebios-drivers list", 180)
print(hardware)
check("The driver list shows this VM's hardware and the update check", "Working." in hardware and "driver e1000e" in hardware
      and re.search("up to date|updates available", hardware) and "Traceback" not in hardware, hardware)
auto = run("systemctl start driver-install.service; systemctl show -p ConditionResult driver-install.service")
check("Automatic driver installation stays off in the live session", "ConditionResult=no" in auto, auto)
bl = run("grep -c nouveau /etc/kernel/cmdline; ls /etc/modprobe.d/")
check("nouveau left to the fallback", bl.strip().startswith("0") and "serrebios-nvidia.conf" in bl, bl)
hdmi = run(f"{U} wpctl status | grep -i -c hdmi; ls /etc/wireplumber/wireplumber.conf.d/")
check("HDMI-last rule installed", "hdmi-last" in hdmi, hdmi)
evv = run(f"{U} spd-say -O; ls /usr/local/share/openevv/ /opt/audiogame-manager/audiogame-manager.sh; command -v audiogame-manager yad winetricks")
check("OpenEVV and audiogame-manager present", all(x in evv for x in ("\nopenevv", "Setup.exe", "manager.sh", "bin/yad", "bin/winetricks")), evv)
rq = run(f"{U} spd-say -o reloq -w 'ReLoq speech test' && "
         f"{U} test -r /home/liveuser/.config/linda/addons/reloqC/synthDrivers/reloqC/libreloq_eci.so && echo reloq-ok")
check("ReLoq C available to Speech Dispatcher and Linda", "\nreloq" in evv and "reloq-ok" in rq, evv + rq)
timers = run("for t in linda-update fauxdacious-update openevv-update serrebi-apps-update zoom-update driver-install dnf5-automatic "
             "source-app-update@fenrir source-app-update@fastroute; do echo $t $(systemctl is-enabled $t.timer); done")
check("update timers enabled", timers.count(" enabled") == 9, timers)
sock = run("systemctl is-active nix-daemon.socket && test -S /nix/var/nix/daemon-socket/socket && echo nix-ok")
check("Nix daemon socket available", "nix-ok" in sock, sock)

# Exercise menu entries as liveuser, including Fenrir's terminal-only mode.
for app in ("teamtalk", "fastedit", "fastsmrw", "fastplay", "fastroute", "fenrir"):
    run(f"{U} gio launch /usr/local/share/applications/{app}.desktop >/tmp/{app}.log 2>&1; sleep 5")
    # The process name can come from either the symlink or the underlying binary.
    launch = run(f'for p in /proc/[0-9]*/exe; do case "$(readlink "$p")" in /opt/{app}/*) '
                 'echo "started $(readlink "$p")"; pid=${p#/proc/}; kill "${pid%/exe}";; esac; done')
    check(f"{app} launches", f"started /opt/{app}/" in launch, launch + run(f"tail -8 /tmp/{app}.log"))

# Telegram draws its own controls, so check that a screen reader can find them by name.
tree = base64.b64encode(b"""
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi
desktop = Atspi.get_desktop(0)
todo = [desktop.get_child_at_index(i) for i in range(desktop.get_child_count())]
todo = [app for app in todo if app and "telegram" in (app.get_name() or "").lower()]
while todo:
    node = todo.pop()
    print("node:", node.get_role_name(), "|", node.get_name())
    todo += filter(None, (node.get_child_at_index(i) for i in range(node.get_child_count())))
""").decode()
run(f"{U} gtk-launch $(basename $(rpm -ql telegram-desktop | grep 'applications/.*desktop$')) >/tmp/telegram.log 2>&1; sleep 10")
telegram = run(f"echo {tree} | base64 -d | {U} python3 -")
check("Telegram opens with named buttons for the screen reader",
      bool(re.search(r"node: (push )?button \| \S", telegram)), telegram + run("tail -8 /tmp/telegram.log"))
run("pkill -i telegram")

# The login screen: drop live autologin and restart LightDM so slick-greeter shows.
run("pkill -f anaconda; sed -i 's/^autologin-user=.*/#autologin-user=/' /etc/lightdm/lightdm.conf; systemctl restart lightdm", 60)
out = wait_for("pgrep -a -u lightdm orca", "orca", 120)
check("Orca speaks at the login screen", "orca" in out, out + run("pgrep -a -u lightdm"))

finish()
