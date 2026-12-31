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
import json
import mmap
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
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
shutil.copy("/usr/share/edk2/ovmf/OVMF_VARS_4M.secboot.qcow2", f"{WORK}/vars.qcow2")

# An internal NVMe disk with a Windows partition. Nothing may write to it before someone installs.
DISK = f"{WORK}/windows.img"
subprocess.run(f"""truncate -s {'64G' if INSTALL else '1G'} {DISK} && truncate -s 1022M {WORK}/ntfs.img && mkntfs -q -F -Q -L Windows {WORK}/ntfs.img
printf 'label: gpt\nstart=2048, size=2093056, type=EBD0A0A2-B9E5-4433-87C0-68B6B72699C7\n' | sfdisk -q {DISK}
dd if={WORK}/ntfs.img of={DISK} bs=1M seek=1 conv=notrunc,sparse status=none && rm {WORK}/ntfs.img""", shell=True, check=True)


def disk_hash() -> str:
    with open(DISK, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


untouched = None if INSTALL else disk_hash()

# A second disk of the same model and size, with data. Only its serial number and label tell them apart.
if INSTALL:
    DATA = f"{WORK}/data.img"
    subprocess.run(f"""truncate -s 64G {DATA} && truncate -s 1022M {WORK}/ntfs.img && mkntfs -q -F -Q -L 'My Data' {WORK}/ntfs.img
printf 'label: gpt\nstart=2048, size=2093056, type=EBD0A0A2-B9E5-4433-87C0-68B6B72699C7\n' | sfdisk -q {DATA}
dd if={WORK}/ntfs.img of={DATA} bs=1M seek=1 conv=notrunc,sparse status=none && rm {WORK}/ntfs.img""", shell=True, check=True)

QEMU = [
    "qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-m", "4096", "-smp", "4", "-machine", "q35,smm=on",
    "-global", "driver=cfi.pflash01,property=secure,value=on", "-global", "ICH9-LPC.disable_s3=1",
    "-drive", "if=pflash,format=qcow2,unit=0,readonly=on,file=/usr/share/edk2/ovmf/OVMF_CODE_4M.secboot.qcow2",
    "-drive", f"if=pflash,format=qcow2,unit=1,file={WORK}/vars.qcow2",
    "-drive", f"if=none,id=win,format=raw,cache=unsafe,file={DISK}", "-device", "nvme,drive=win,serial=windows",
    "-display", "none", "-vga", "virtio",
    # The sound card plays into a WAV file, so the test hears what the session plays.
    "-audiodev", f"wav,id=snd,path={WORK}/audio.wav", "-device", "intel-hda", "-device", "hda-duplex,audiodev=snd",
    "-serial", f"file:{WORK}/console.log",
    "-serial", f"unix:{SOCK},server=on,wait=off",
]
if INSTALL:
    QEMU += ["-drive", f"if=none,id=data,format=raw,cache=unsafe,file={DATA}", "-device", "nvme,drive=data,serial=datadisk"]
USB = ["-drive", f"if=none,id=usb,format=qcow2,file={WORK}/usb.qcow2",
       "-device", "qemu-xhci", "-device", "usb-storage,drive=usb,removable=on",
       # A braille display, plugged in once something connects to its socket.
       "-chardev", f"socket,id=brl,path={WORK}/braille.sock,server=on,wait=off", "-device", "usb-braille,chardev=brl"]
cells_shown = []  # what the braille display has shown


def braille_display() -> None:
    """Be a Baum Vario 40: answer BRLTTY's questions and keep the cells it sends."""
    global plug
    plug = socket.socket(socket.AF_UNIX)
    plug.connect(f"{WORK}/braille.sock")
    answers = {0x84: b"\x84Baum Vario 40   ", 0x05: b"\x05\x03", 0x8A: b"\x8a00000000", 0x01: b"\x01\x28"}
    command, body, escaped = 0, b"", False
    while data := plug.recv(4096):
        for byte in data:
            if byte == 0x1B and not escaped:
                escaped = True
                continue
            if escaped and byte != 0x1B:
                command, body = byte, b""
                if command in answers and not (command == 1 and cells_shown):
                    plug.sendall(b"\x1b" + answers[command])
            else:
                body += bytes([byte])
                if command == 1 and len(body) == 40:
                    cells_shown.append(body)
            escaped = False


def in_braille(text: str, since: int, timeout: float) -> bool:
    """Whether the display has shown these lowercase letters since then, with or without a cursor (dots 7 and 8)."""
    dots = "1 12 14 145 15 124 1245 125 24 245 13 123 134 1345 135 1234 12345 1235 234 2345 136 1236 2456 1346 13456 1356".split()
    cells = bytes(sum(1 << int(dot) - 1 for dot in dots[ord(letter) - 97]) for letter in text)
    end = time.time() + timeout
    while time.time() < end:
        if any(cells in bytes(cell & 63 for cell in line) for line in cells_shown[since:]):
            return True
        time.sleep(.2)
    return False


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
        time.sleep(1)
    return out


results = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "\n" + detail[-1500:]))
    if not ok and "--stop" in sys.argv:  # leave the VM as it was at the first failure
        finish()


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

sb = run("mokutil --sb-state; cat /sys/kernel/security/lockdown; modprobe nouveau 2>&1 && echo nouveau-ok; "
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
                text = f"{node.get_role_name()} | {(node.get_name() or '').strip()}"
                if node.get_role_name() == "entry":
                    text += " = " + Atspi.Text.get_text(node, 0, -1)
                yield node, text, state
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
    # The installer's own driver step runs between these two. They add an NVIDIA GTX 1660 Ti to the
    # hardware list. With Secure Boot on, as here, its driver must be refused, so report it off after that.
    before = base64.b64encode(rb'''%post
cp /usr/bin/udevadm /root/udevadm.real
cat >/root/udevadm <<'SH'
#!/bin/sh
/root/udevadm.real "$@" || exit
case "$*" in *--export-db*) printf '\nP: /devices/test\nE: DEVPATH=/devices/test\nE: SUBSYSTEM=pci\nE: DRIVER=nouveau\nE: PCI_CLASS=30000\nE: PCI_ID=10DE:2182\nE: ID_MODEL_FROM_DATABASE=GTX 1660 Ti test\nE: MODALIAS=pci:v000010DEd00002182sv00001043sd000086ABbc03sc00i00\n\n' ;; esac
SH
printf '#!/bin/sh\necho SecureBoot disabled\n' >/root/mokutil
chmod 755 /root/udevadm /root/mokutil
mount --bind /root/udevadm /usr/bin/udevadm
/usr/local/bin/serrebios-drivers install --auto >/root/secure-boot.log 2>&1
rpm -q akmod-nvidia >>/root/secure-boot.log
mount --bind /root/mokutil /usr/bin/mokutil
%end
''').decode()
    after = base64.b64encode(rb'''%post
umount /usr/bin/udevadm /usr/bin/mokutil
pgrep -x akmods >/root/akmods-left.log
%end
''').decode()
    run(f"cd /usr/share/anaconda; (echo {before} | base64 -d; cat interactive-defaults.ks; echo {after} | base64 -d) >/tmp/all.ks; "
        "cat /tmp/all.ks >interactive-defaults.ks; cd /")
    run(f"{U} xdotool key Escape; {U} xhost +si:localuser:root; "
        "(PKEXEC_UID=1000 DISPLAY=:0 setsid liveinst >/tmp/liveinst.log 2>&1 < /dev/null &)")
    steps = [ui("press", r"^button \| Next$", 300), ui("find", r"^heading \| Date and time"),
             ui("press", r"^button \| Next$"), ui("find", r"^heading \| .*No disks selected"),
             # With two disks the installer chooses none.
             ui("press", r"^button \| Change destination"),
             ui("find", r"^check box \| .*Serial number: datadisk.*My.Data"),
             ui("press", r"^check box \| .*Serial number: windows.*Partitions: Windows"), ui("press", r"^button \| Select$"),
             ui("find", r"^heading \| How would you like"),
             ui("press", r"^radio button \| Use entire disk"), ui("press", r"^button \| Next$"),
             ui("find", r"^check box \| Encrypt my data"), ui("press", r"^button \| Next$"),
             ui("focus", r"^entry \| Full name")]
    # Keys can get lost while the page updates itself.
    for _ in range(3):
        fill("Test User")
        if ui("find", "Full name = Test User$", 10):
            break
        ui("focus", r"^entry \| Full name")
    for _ in range(3):
        steps.append(ui("focus", r"^password text"))
        fill(PASSPHRASE)
        run(f"{U} xdotool key Tab sleep .5 key Tab")
        fill(PASSPHRASE)
        if ui("find", "Passphrases must match : success", 10):
            break
    steps += [ui("press", r"^button \| Next$"), ui("find", r"Test User \(")]
    check("The installer reaches its review page with named controls", all(steps), str(steps))
    # With a second disk that looks like Windows too, the page only warns.
    check("The review warns about Windows", ui("find", "Windows will be deleted|may prevent Windows from booting"))
    before = run("blkid /dev/nvme0n1p1")
    check("The disk still holds Windows on the review page", 'LABEL="Windows"' in before, before)
    ui("press", r"^check box \| I understand")
    ui("press", r"^button \| Erase data and install")
    asked = [ui("find", r"^heading \| Everything will be erased on"), ui("find", r"^heading \| Will stay untouched"),
             ui("find", r"^button \| Yes, erase and install")]
    page = run(f"{U} python3 /tmp/ui.py find NOTHING 1").split("Everything will be erased on")[-1]
    erased, _, kept = page.partition("Will stay untouched")
    check("The last question names the disk to erase and the disk to keep", all(asked) and "Serial number: windows" in erased
          and "datadisk" not in erased and "Serial number: datadisk" in kept and "My_Data" in kept, page)
    check("Nothing is written before the last answer", 'LABEL="Windows"' in run("blkid /dev/nvme0n1p1"))
    data_before = run("sync; sha256sum /dev/nvme1n1p1", 120)
    pressed = ui("press", r"^button \| Yes, erase and install")
    done = pressed and ui("find", r"Successfully installed|Installation failed", 3000) and ui("find", "Successfully installed", 5)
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
    subprocess.run(["truncate", "-s", "64M", f"{WORK}/stick.img"], check=True)
    STICK = ["-drive", f"if=none,id=stick,format=raw,file={WORK}/stick.img", "-device", "usb-storage,drive=stick,removable=on,serial=stick"]
    qemu, s = start("-device", "qemu-xhci", *STICK)
    shell_ready()
    system = run("findmnt -no SOURCE,FSTYPE /; mokutil --sb-state; getent passwd 1000; id liveuser; cat /etc/os-release; cat /proc/cmdline")
    check("The installed system starts from the disk with Secure Boot on", "/dev/nvme0n1p3" in system and "btrfs" in system
          and "SecureBoot enabled" in system and ":Test User:" in system and 'PRETTY_NAME="SerrebiOS 45 (MATE)"' in system
          and "rd.live.image" not in system, system)
    check("The live user is gone", "no such user" in system, system)
    refused = run("cat /root/secure-boot.log")
    check("The installer does not add NVIDIA's driver under Secure Boot", "Secure Boot blocks these drivers, so they were not installed: "
          "xorg-x11-drv-nvidia" in refused and "akmod-nvidia is not installed" in refused, refused)
    nvidia = run("rpm -q xorg-x11-drv-nvidia akmod-nvidia libva-nvidia-driver; modinfo -F vermagic nvidia; cat /proc/cmdline; "
                 "echo left $(wc -l </root/akmods-left.log); find /usr/lib/modules/$(uname -r)/extra -context '*unlabeled*' | head -3")
    print(nvidia)
    check("The installer detected the NVIDIA card and built its driver for the kernel", "not installed" not in nvidia
          and run("uname -r").strip() + " SMP" in nvidia and "rd.driver.blacklist=nouveau,nova_core" in nvidia
          and "left 0" in nvidia and "unlabeled" not in nvidia, nvidia)
    back = run("modprobe nvidia 2>&1; systemctl start nvidia-fallback; systemctl is-active nvidia-fallback; lsmod | grep -c ^nouveau")
    check("nouveau takes over when Secure Boot blocks NVIDIA's driver", "rejected" in back and "\nactive" in back
          and back.split()[-1] == "1", back)
    ssd = run("basename $(readlink -f /sys/block/nvme0n1/device/device/driver); cat /sys/block/nvme0n1/queue/scheduler; "
              "grep -c 'nvme0q[1-9]' /proc/interrupts; lsblk -no NAME,TYPE /dev/nvme0n1")
    print(ssd)
    check("The disk uses the kernel's NVMe driver with one queue per CPU", ssd.split()[:1] == ["nvme"]
          and re.search(r"(?m)^[4-9]\s*$", ssd) and "crypt" not in ssd, ssd)
    out = wait_for("pgrep -a -u lightdm orca", "orca", 180)
    check("Orca speaks at the login screen", "orca" in out, out + run("pgrep -a -u lightdm"))
    for _ in range(4):  # The login screen drops what is typed while it starts.
        run("DISPLAY=:0 XAUTHORITY=$(ls /run/lightdm/root/:0 /var/run/lightdm/root/:0 2>/dev/null | head -1) "
            f"xdotool sleep 5 type --delay 80 '{PASSPHRASE}'; "
            "DISPLAY=:0 XAUTHORITY=/run/lightdm/root/:0 xdotool key Return")
        if re.search(r"(?m)^ *\S+ +1000 .*seat0", wait_for("loginctl list-sessions --no-legend", r"(?m)^ *\S+ +1000 .*seat0", 20)):
            break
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
    found = run(f"{zone}; systemctl is-enabled serrebios-timezone; ls /var/lib/serrebios | grep timezone")
    check("The installer detected the time zone online", "/" in place and found.split() == [place, "enabled", "timezone-checked"], place + found)
    # As after an offline installation: New York, and nothing detected.
    run(f"sed -i '/Geoloc: using timezone/d' /var/log/anaconda/anaconda.log; timedatectl set-timezone America/New_York; rm /var/lib/serrebios/timezone-checked; "
        "nmcli networking off; systemctl restart serrebios-timezone; sleep 3")
    offline = run(f"{zone}; ls /var/lib/serrebios | grep timezone")
    run("nmcli networking on")
    online = wait_for(f"{zone}; ls /var/lib/serrebios | grep timezone", "timezone-checked", 120)
    check("The time zone is set once an offline installation goes online", offline.split() == ["America/New_York"]
          and online.split() == [place, "timezone-checked"], f"{place}\n{offline}\n{online}" + run("systemctl status serrebios-timezone"))
    rescue = run("ls /boot; cat /etc/machine-id")
    check("The installed system has a rescue system of its own", rescue.count("rescue-" + rescue.split()[-1]) == 2, rescue)
    run("systemctl start --no-block bitwarden-install")
    wait_for("ls /var/lib/serrebios", "bitwarden-installed", 1200)
    bitwarden = run("flatpak --system info --show-ref com.bitwarden.desktop; flatpak --system info --show-origin com.bitwarden.desktop; "
                    "systemctl start bitwarden-install; systemctl show -p ConditionResult bitwarden-install")
    check("Bitwarden is downloaded from Flathub once", "app/com.bitwarden.desktop/x86_64/stable" in bitwarden and "flathub" in bitwarden
          and "ConditionResult=no" in bitwarden, bitwarden + run("journalctl -b --no-pager -u bitwarden-install | tail -15"))
    tor = run("home=$(getent passwd 1000 | cut -d: -f6); rpm -q --qf '%{NAME}\\n' torbrowser-launcher; test -x $home/.local/share/torbrowser/tbb/x86_64/tor-browser/Browser/firefox && echo bundle-ready; "
              "grep -E 'force_disabled|security_slider' $home/.local/share/torbrowser/tbb/x86_64/tor-browser/Browser/TorBrowser/Data/Browser/profile.default/user.js; "
              "systemctl is-enabled tor.service; systemctl is-active tor.service")
    check("Tor Browser is ready with its screen reader setup and nothing Tor runs at startup",
          "torbrowser-launcher" in tor and "bundle-ready" in tor and "force_disabled" in tor and "security_slider" in tor
          and "disabled" in tor and "inactive" in tor, tor)
    sleeping = run("d=$(basename $(readlink /dev/disk/by-id/usb-*stick*0:0)); p=/sys/block/$d/device; echo $d; "
                   "for i in $(seq 25); do sleep 2; [ $(cat $p/power/runtime_status) = suspended ] && break; done; cat $p/power/runtime_status; "
                   "u=$(readlink -f $p); until [ -e $u/idVendor ]; do u=${u%/*}; done; for i in $(seq 5); do sleep 1; [ $(cat $u/power/runtime_status) = suspended ] && break; done; "
                   "cat $u/power/runtime_status; dd if=/dev/$d of=/dev/null bs=1M count=8 iflag=direct 2>&1 | tail -1; cat $p/power/runtime_status", 90)
    check("An idle USB stick sleeps and wakes up to read", sleeping.count("suspended") == 2 and "copied" in sleeping and sleeping.split()[-1] == "active", sleeping)
    data = run("sha256sum /dev/nvme1n1p1", 120)
    check("The other disk of the same model is unchanged", bool(data.strip()) and data.split()[0] == data_before.split()[0], data_before + data)
    disk = run("PKEXEC_UID=1000 serrebios-disks --add $(blkid -s UUID -o value /dev/nvme1n1p1); findmnt --verify | tail -3")
    print(disk)
    s.sendall(b"\nsystemctl reboot\n")
    time.sleep(20)
    shell_ready()
    kept = wait_for("findmnt -rno FSTYPE,OPTIONS '/media/My Data'", "fuse", 120) + run("runuser -u $(id -nu 1000) -- touch '/media/My Data/new' && echo writable")
    check("Data Disks connects the second disk at every start", "/media/My Data" in disk and "fuse" in kept and "writable" in kept, disk + kept)
    finish()

env = run("tr '\\0' '\\n' </proc/$(pgrep -u liveuser -x mate-session | head -1)/environ | grep -E 'ACCESSIBILITY|QT_|GTK_MODULES'")
check("accessibility variables in the session", "ACCESSIBILITY_ENABLED=1" in env and "QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1" in env, env)
gs = run(f"{U} gsettings get org.mate.interface accessibility; {U} gsettings get org.gnome.desktop.interface toolkit-accessibility")
check("accessibility gsettings on", gs.count("true") >= 2, gs)
keys = run(f"{U} gsettings list-recursively org.mate.Marco.global-keybindings | grep switch-to-workspace-")
check("Ctrl+Super+Arrow switches workspaces", all(
    f"switch-to-workspace-{d.lower()} '<Control><Super>{d}'" in keys
    for d in ("Left", "Right", "Up", "Down")), keys)
apps = run(f"{U} fenrir --check-config && for app in fenrir fastedit fastgh fastsmrw fastplay fastroute frplay; do "
           'exe=$(command -v "$app") && test -x "$exe" && ! ldd "$exe" | grep "not found" || break; '
           'echo "ready $app"; done')
check("Fenrir and Fast apps installed with runtime libraries", apps.count("ready ") == 7, apps)
radio = run("exe=$(readlink -f $(command -v blindradio)) && ! ldd $exe | grep 'not found' && "
            "test -s /usr/local/share/applications/blindradio.desktop && echo radio-ok")
check("BlindRadio installed with runtime libraries", "radio-ok" in radio, radio)
chrome = run("test -s /usr/local/share/applications/google-chrome.desktop && "
             "test $(grep -c '^Exec=.*--force-renderer-accessibility' /usr/local/share/applications/google-chrome.desktop) -eq 3 && echo chrome-ok")
check("Google Chrome menu entry forces its accessibility tree on", "chrome-ok" in chrome, chrome)
keyd = run("keyd check /etc/keyd/serrebios.conf; systemctl is-enabled keyd; systemctl show keyd -p ActiveState -p ConditionResult")
check("Fn key map is valid and stays off on other computers", "No errors" in keyd and "enabled" in keyd
      and "ActiveState=inactive" in keyd and "ConditionResult=no" in keyd, keyd)
trim = run("rpm -q marco mate-desktop vlc >/dev/null && test -x /usr/local/bin/serrebitorrent && "
           "! rpm -q --quiet compiz && ! rpm -q --quiet parole && ! rpm -q --quiet transmission-gtk && echo trim-ok")
check("Marco, VLC and SerrebiTorrent kept without duplicate apps", "trim-ok" in trim, trim)
slim = run("rpm -q serrebios-desktop pluma evolution evolution-ews seadrive-gui seadrive-daemon dropbox onedrive rclone python3-caja && "
           "test -x /usr/local/bin/serrebios-cloud && test -x /usr/local/bin/serrebios-rclone && "
           "test -f /etc/yum.repos.d/serrebios.repo && test -s /etc/pki/rpm-gpg/RPM-GPG-KEY-SerrebiOS && "
           "test ! -e /etc/systemd/user/serrebios-googledrive.service && "
           "test -f /usr/local/share/applications/googledrive.desktop && test -x /usr/local/bin/serrebi-rclone-gdrive-setup && "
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
fast = run(f"{U} gsettings get org.mate.Marco.general compositing-fast-alt-tab; {U} gsettings get org.mate.interface gtk-enable-animations; "
           f"{U} gsettings get org.gnome.desktop.interface enable-animations")
check("Alt+Tab waits for no pictures and no animations", re.findall(r"(?m)^(true|false)\r?$", fast) == ["true", "false", "false"], fast)
effects = ("org.mate.Marco.general compositing-manager", "org.mate.interface enable-animations", "org.mate.interface cursor-blink",
           "org.gnome.desktop.interface cursor-blink", "org.mate.panel enable-animations",
           "org.mate.panel highlight-launchers-on-mouseover", "org.mate.background background-fade")
fast = run("; ".join(f"{U} gsettings get {key}" for key in effects))
check("no visual effects", re.findall(r"(?m)^(true|false)\r?$", fast) == ["false"] * len(effects), fast)
power = run(f"{U} gsettings get org.mate.power-manager action-critical-battery")
check("an empty battery shuts down", "'shutdown'" in power, power)
evolution = run(f"{U} gsettings get org.gnome.evolution.shell skip-warning-dialog")
check("Evolution skips the development notice", bool(re.search(r"(?m)^true\r?$", evolution)), evolution)
accounts = run("rpm -q serrebios-gvfs-google gvfs-goa; ldd /usr/libexec/gvfsd-google | grep 'not found'; cat /usr/share/gvfs/mounts/google.mount; "
               "grep -ao auth/drive /usr/lib64/libgoa-backend-1.0.so.2")
check("Online Accounts offers Google Drive to Caja", "not installed" not in accounts and "not found" not in accounts
      and "Type=google-drive" in accounts and "auth/drive" in accounts, accounts)
cloud = run(f"{U} systemctl --user is-enabled onedrive.service; "
            "pgrep -u liveuser -ax 'onedrive|dropbox|seadrive-gui|seadrive|rclone|pcloud.bin' || echo idle")
check("Cloud clients wait for user setup", "disabled" in cloud and "idle" in cloud, cloud)

# Restart Linda with speech logging, then open the installer.
LOG = "/home/liveuser/.local/state/linda/nvda.log"


def log_speech() -> str:
    run("pkill -u liveuser -f nix/store.*bin/linda; sleep 3")
    # A direct launch inherits the debug shell's initrc_t context. BRLTTY cannot inspect that process.
    run(f"{U} systemd-run --user --collect --setenv=DISPLAY=:0 /usr/local/bin/linda --debug-logging")
    # Only a log with --debug-logging has her words, so the log of the Linda before this one does not count.
    return wait_for(f"grep -q 'Speaking .' {LOG} && grep -c 'NVDA initialized' {LOG}", r"(?m)^[1-9]", 120)


out = log_speech()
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

# Exercise the Fabric jar's actual Prism library without a Minecraft account.
prism = base64.b64encode(b"""
import ctypes as c, tempfile, zipfile
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile('/usr/share/serrebi-united-minecraft/united-minecraft-fabric.jar') as jar:
        lib = c.CDLL(jar.extract('prism/linux-x86_64/libprism.so', tmp))
    lib.prism_init.restype = lib.prism_registry_create_best.restype = c.c_void_p
    lib.prism_backend_name.restype = c.c_char_p
    ctx = c.c_void_p(lib.prism_init(None))
    assert ctx.value
    backend = c.c_void_p(lib.prism_registry_create_best(ctx))
    assert backend.value and lib.prism_backend_name(backend) == b'Orca'
    send = lib.prism_backend_output if lib.prism_backend_get_features(backend) & 32 else lib.prism_backend_speak
    assert send(backend, b'United Minecraft speech test', True) == 0
    lib.prism_backend_free(backend)
    lib.prism_shutdown(ctx)
""").decode()
probe = run(f"rpm -q serrebi-united-minecraft java-25-openjdk && test -x /usr/local/bin/serrebi-united-minecraft-setup && "
            "test -s /usr/share/serrebi-united-minecraft/fabric-api.jar && "
            "test -s /usr/share/serrebi-united-minecraft/united-minecraft-neoforge.jar && "
            f"echo {prism} | base64 -d | {U} python3 && echo prism-ok")
spoken = wait_for(f"grep 'Speaking .*United Minecraft' {LOG} | tail -1", "United Minecraft", 10)
check("United Minecraft speaks through Linda", "prism-ok" in probe and "United Minecraft" in spoken, probe + spoken)
tools = run("for cmd in claude codex agy muse muse-cli; do test -x /usr/local/bin/$cmd && "
            "test -s /usr/local/share/applications/serrebios-$cmd.desktop && echo ready-$cmd; done; "
            "test -x /usr/local/bin/minecraft-launcher && test -x /usr/local/bin/pcloud && test -x /usr/local/bin/serrebi-hearthstone-stage && "
            "test -x /usr/local/bin/serrebi-hearthstone-access && echo games-ready")
check("AI tools and game setup launchers installed", tools.count("ready-") == 5 and "games-ready" in tools, tools)

run(f"{U} xdotool key Super_L")
launcher = wait_for(f"{U} xdotool getactivewindow getwindowname", "Applications", 60)
if "Applications" in launcher:
    run(f"{U} xdotool type pluma; {U} xdotool key Return")
    launcher = wait_for(f"{U} xdotool getactivewindow getwindowname", "Pluma", 60)
check("Windows key search launches Pluma with Enter", "Pluma" in launcher, launcher)
old = run("pgrep -u liveuser -x xcape").split()
run("pkill -KILL -u liveuser -x xcape")
new = wait_for("pgrep -u liveuser -x xcape", r"\d", 20).split()
run(f"{U} xdotool keydown Super_L sleep 1.5 keyup Super_L")
launcher = wait_for(f"{U} xdotool getactivewindow getwindowname", "Applications", 60)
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
for key, title in (("c", "Cast this computer"), ("w", "Cast a window")):
    run(f"{U} xdotool {chord.format(key)}")
    shown = wait_for(active, title, 30)
    run(f"{U} xdotool key Escape")
    check(f"Windows+{key.upper()} opens casting", title in shown, shown + wait_for(active, "Pluma", 15))
    wait_for("pgrep -x caster || echo closed", "closed", 20)  # a closing Caster still takes the next request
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
          f"{spoken}\n" + run("cat /tmp/sea.log") + f"\n{copied}\n{told}")


copy_link("SeaDrive", "Copy share link", "http://127.0.0.1:8099/f/made-1/")
copy_link("SeaDrive", "Copy download link", "http://127.0.0.1:8099/f/made-1/?dl=1")
run(f"{U} xdotool key alt+F4; pkill -f /tmp/sea.py; rm -rf /home/liveuser/SeaDrive /home/liveuser/.seadrive; sleep 1")

# Use an isolated local alias so the manager needs no network or credentials.
run(f"""{U} sh -c 'mkdir -p /tmp/rclone-test/files; echo ok >"/tmp/rclone-test/files/plum & pear.txt"
printf "[My Cloud]\\ntype = alias\\nremote = /tmp/rclone-test/files\\n" >/tmp/rclone-test/config'
({U} HOME=/home/liveuser RCLONE_CONFIG=/tmp/rclone-test/config setsid serrebios-rclone >/tmp/manager.log 2>&1 </dev/null &)""")
wait_for(active, "Rclone Manager", 15)
run(f"sleep 2; {U} xdotool key alt+o")
mount = "'/home/liveuser/Cloud/My Cloud'"
mounted = wait_for(f"findmnt -no FSTYPE -M {mount} && {U} ls {mount}", "pear.txt", 20)
check("Rclone Manager opens a remote with spaces", "fuse.rclone" in mounted and "plum & pear.txt" in mounted, mounted)
# Use separate xdotool calls so GTK receives keyboard input via the focused window.
# The mount appears before Caja opens. Close its window before sending shortcuts to the manager.
if "My Cloud" in wait_for(active, "My Cloud", 15):
    run(f"{U} xdotool key ctrl+w")
run(f"{U} xdotool search --name '^Rclone Manager$' windowactivate --sync; {U} xdotool key alt+d")
closed = wait_for(f"{U} mountpoint -q {mount} || echo disconnected", "disconnected", 15)
check("Rclone Manager disconnects", "disconnected" in closed, closed + run("cat /tmp/manager.log"))

# Two accounts that connect at login, each with its own folder in Caja's side pane.
run(f"""{U} sh -c 'mkdir -p /home/liveuser/.config/rclone; for n in "Work mail" School; do
printf "[%s]\\ntype = alias\\nremote = /tmp/rclone-test/files\\n" "$n"; done >/home/liveuser/.config/rclone/rclone.conf'
{U} xdotool search --name '^Rclone Manager$' windowactivate --sync; {U} xdotool key Escape; sleep 2
({U} HOME=/home/liveuser setsid serrebios-rclone >/tmp/manager.log 2>&1 </dev/null &)""")
wait_for(active, "Rclone Manager", 15)
run(f"sleep 3; {U} xdotool key alt+l; sleep 5; {U} xdotool search --name '^Rclone Manager$' windowactivate --sync; {U} xdotool key alt+c Down sleep 1 key alt+l; sleep 5")
units = "'serrebi-rclone@School.service' 'serrebi-rclone@Work\\x20mail.service'"
# As at the next login: nothing runs, and the target brings back what is enabled.
login = run(f"{U} systemctl --user is-enabled {units}; {U} systemctl --user stop {units}; findmnt -t fuse.rclone; echo STOPPED; "
            f"{U} systemctl --user start default.target; sleep 5; findmnt -rno TARGET -t fuse.rclone; {U} gio mount -l | grep -a Mount; "
            f"{U} ls '/home/liveuser/Cloud/Work mail' /home/liveuser/Cloud/School")
back = login.split("STOPPED")[-1]
check("Two cloud accounts connect at login and show in Caja", login.count("enabled") == 2 and "/home/liveuser/Cloud" not in login.split("STOPPED")[0]
      and "Work mail -> file" in back and "School -> file" in back and back.count("pear.txt") == 2, login + run("cat /tmp/manager.log"))
run(f"{U} systemctl --user disable --now {units}; {U} xdotool search --name '^Rclone Manager$' windowactivate --sync; {U} xdotool key Escape; "
    f"rm -rf /home/liveuser/.config/rclone; sleep 2; ({U} HOME=/home/liveuser RCLONE_CONFIG=/tmp/rclone-test/config setsid serrebios-rclone >/tmp/manager.log 2>&1 </dev/null &)")
wait_for(active, "Rclone Manager", 15)

# A new account, from the keyboard alone, on a WebDAV server in the VM.
run(f"""({U} rclone serve webdav /tmp/rclone-test/files --addr 127.0.0.1:8123 --user u --pass secret >/tmp/webdav.log 2>&1 </dev/null &)
{U} xdotool search --name '^Rclone Manager$' windowactivate --sync; {U} xdotool key alt+a""")
# Disconnect refreshes the list asynchronously. Alt+A is ignored until the buttons are enabled again.
if "Add a cloud account" not in wait_for(active, "Add a cloud account", 5):
    run(f"{U} xdotool search --name '^Rclone Manager$' windowactivate --sync; {U} xdotool key alt+a")
if "Add a cloud account" in wait_for(active, "Add a cloud account", 15):
    run(f"{U} sh -c 'xdotool key w Tab; xdotool type Disk; xdotool key Return'")
    if "WebDAV" in wait_for(active, "WebDAV", 15):
        run(f"{U} sh -c 'xdotool type http://127.0.0.1:8123; xdotool key Tab Tab; xdotool type u; xdotool key Tab; xdotool type secret; xdotool key Return'")
added = wait_for(f"findmnt -no FSTYPE -M /home/liveuser/Cloud/Disk && {U} ls /home/liveuser/Cloud/Disk", "pear.txt", 30)
check("Rclone Manager adds an account without the terminal", "plum & pear.txt" in added,
      added + run(f"{active}; cat /tmp/manager.log /tmp/webdav.log"))
if "plum & pear.txt" in added and "Disk" in wait_for(active, "Disk", 15):
    run(f"{U} xdotool key ctrl+w")
run(f"{U} fusermount3 -uz /home/liveuser/Cloud/Disk; {U} xdotool search --name '^Rclone Manager$' windowactivate --sync; {U} xdotool key Escape; "
    "pkill -f 'rclone serve'; rm -rf /tmp/rclone-test")

# OneDrive and Dropbox: Microsoft's servers and Dropbox's daemon have stand-ins. Dropbox's own client talks to the latter.
CLOUD = base64.b64encode(b"""
import http.server, json, os, pathlib, socket, ssl, subprocess, threading, urllib.parse
home = pathlib.Path("/home/liveuser")
class Server(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        print(self.headers["Host"], self.path, body, flush=True)
        if self.headers["Host"] == "login.microsoftonline.com":
            good = urllib.parse.parse_qs(body)["refresh_token"] == ["kept"]
            answer = {"access_token": "fresh"} if good else {"error_description": "bad sign-in"}
        else:
            good = (self.path == "/v1.0/me/drive/root:/Sub/plum%20%26%20pear.txt:/createLink" and self.headers["Authorization"] == "Bearer fresh"
                    and json.loads(body) == {"type": "view", "scope": "anonymous"})
            answer = {"link": {"webUrl": "https://1drv.ms/t/c/1/made"}} if good else {"error": {"message": "bad request"}}
        self.send_response(200 if good else 400)
        self.end_headers()
        self.wfile.write(json.dumps(answer).encode())
def dropbox():
    path = home / ".dropbox/command_socket"
    path.parent.mkdir()
    (home / ".dropbox/dropbox.pid").write_text(str(os.getpid()))
    server = socket.socket(socket.AF_UNIX)
    server.bind(str(path))
    path.chmod(0o777)
    server.listen()
    while True:
        talk = server.accept()[0].makefile("rw")
        asked = []
        while not asked or asked[-1] != "done":
            asked.append(talk.readline().strip("\\n"))
        print(asked, flush=True)
        good = asked == ["get_shared_link", "path\\t/home/liveuser/Dropbox/Sub/plum & pear.txt", "done"]
        talk.write("ok\\nlink\\thttps://www.dropbox.com/scl/fi/1/plum.txt?rlkey=key&dl=0\\ndone\\n" if good else "no\\nbad request\\ndone\\n")
        talk.close()
threading.Thread(target=dropbox, daemon=True).start()
server = http.server.HTTPServer(("127.0.0.1", 443), Server)
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain("/tmp/cloud.pem")
server.socket = context.wrap_socket(server.socket, server_side=True)
server.serve_forever()
""").decode()
run("openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj /CN=stand-in -addext subjectAltName=DNS:login.microsoftonline.com,DNS:graph.microsoft.com "
    "-keyout /tmp/cloud.key -out /tmp/cloud.crt 2>/dev/null; cat /tmp/cloud.key /tmp/cloud.crt >/tmp/cloud.pem; "
    "cp /tmp/cloud.crt /etc/pki/ca-trust/source/anchors/; update-ca-trust; "
    "echo '127.0.0.1 login.microsoftonline.com graph.microsoft.com' >>/etc/hosts; "
    f"{U} sh -c 'cd /home/liveuser; mkdir -p .config/onedrive OneDrive/Sub Dropbox/Sub; echo kept >.config/onedrive/refresh_token; "
    "echo x | tee \"OneDrive/Sub/plum & pear.txt\" >\"Dropbox/Sub/plum & pear.txt\"'; "
    f"echo {CLOUD} | base64 -d >/tmp/dropbox-onedrive.py; (setsid python3 /tmp/dropbox-onedrive.py >/tmp/sea.log 2>&1 </dev/null &)")
wait_for("ss -ltn", ":443", 20)
for folder, share, download in (
        ("OneDrive", "https://1drv.ms/t/c/1/made", "https://1drv.ms/t/c/1/made?download=1"),
        ("Dropbox", "https://www.dropbox.com/scl/fi/1/plum.txt?rlkey=key&dl=0", "https://www.dropbox.com/scl/fi/1/plum.txt?rlkey=key&dl=1")):
    run(f"({U} HOME=/home/liveuser setsid caja --select '/home/liveuser/{folder}/Sub/plum & pear.txt' >/dev/null 2>&1 </dev/null &)")
    wait_for(active, "Sub", 15)
    copy_link(folder, "Copy share link", share)
    copy_link(folder, "Copy download link", download)
    run(f"{U} xdotool key alt+F4; sleep 1")
run("pkill -f /tmp/dropbox-onedrive.py; sed -i /microsoftonline/d /etc/hosts; rm -f /etc/pki/ca-trust/source/anchors/cloud.crt; update-ca-trust; "
    "rm -rf /home/liveuser/{.config/onedrive,.dropbox,OneDrive,Dropbox}")

# NextDNS answers by itself, says which profile it used, and gives way to the network's own DNS where it cannot be reached.
PROFILE = "fp318acb183133b264"  # what NextDNS calls 8d5368 there
DNS = "curl -sL -m 20 https://test.nextdns.io; echo; getent ahostsv4 doubleclick.net | head -1; getent ahostsv4 fedoraproject.org | head -1"
nextdns = run(DNS, 60)
check("NextDNS is the DNS, encrypted and with the SerrebiOS profile", '"DOT"' in nextdns and PROFILE in nextdns and "0.0.0.0" in nextdns
      and nextdns.count("STREAM") == 2, nextdns + run("resolvectl status --no-pager; cat /run/systemd/resolved.conf.d/* 2>&1"))
NET = ("nmcli connection up \"$(nmcli -g NAME connection show --active | grep -v lo | head -1)\" >/dev/null; "
       "for i in $(seq 30); do [ %s -e /run/systemd/resolved.conf.d/50-nextdns.conf ] && break; sleep 1; done; ")
run("nft add table inet t; nft 'add chain inet t o { type filter hook output priority 0; }'; nft add rule inet t o tcp dport 853 drop")
# The network's own DNS is that of the computer running this test, which can be NextDNS too: ask how the answer came, not who gave it.
blocked = run(NET % "" + "sleep 1; getent ahostsv4 fedoraproject.org | head -1; resolvectl query --cache=no fedoraproject.org", 120)
check("Where NextDNS is out of reach, the network's own DNS answers", "STREAM" in blocked and "encrypted transport: no" in blocked,
      blocked + run("resolvectl status --no-pager; ls -l /run/systemd/resolved.conf.d; ausearch -m avc -ts recent | tail -5"))
back = run("nft delete table inet t; " + NET % "!" + DNS, 120)
check("NextDNS returns with the next connection", '"DOT"' in back and PROFILE in back and "0.0.0.0" in back, back)

denied = run("ausearch -m avc -ts boot 2>/dev/null | grep denied | grep hostname")
check("SELinux blocks nothing about the computer's name", "denied" not in denied, denied)
hardware = run("rpm -q bolt intel-opencl serrebios-vantage fwupd thermald && ls /etc/OpenCL/vendors && vantage --version")
check("Laptop drivers and settings are in the image", "not installed" not in hardware and "intel" in hardware.split("fwupd")[-1] and "vantage 1" in hardware, hardware)

# Equalizer: opened from app search, read by Linda, changed while it runs, and off again.
run(f"{U} xdotool key Super_L")
wait_for(active, "Applications", 12)
run(f"{U} xdotool type --delay 80 'equalizer'")
spoken = hear("Return", "Equalizer on", 5) + hear("alt+e", "checked", 6)
check("App search opens Equalizer and Linda reads it", "'Equalizer'" in spoken and "Equalizer on" in spoken, spoken)
spoken = hear("alt+f", "hertz") + hear("Down", "63 hertz") + hear("Right", "[+]1 decibels")
time.sleep(1)
# Its filters run inside the sound device, so ask the devices for them.
EQ = (f"{U} systemctl --user is-active serrebios-equalizer; for n in $({U} pw-cli ls Node | grep -oP '^\\s*id \\K[0-9]+'); do "
      f"{U} pw-cli enum-params $n Props; done | grep -c level0:Gain; {U} cat /home/liveuser/.config/serrebios-equalizer/devices.json")
used = run(EQ)
check("Equalizer changes a filter with the arrow keys", "+1 decibels" in spoken and bool(re.match(r"\s*active\s+[1-9]", used)) and "Fc 63 Hz Gain 1 dB" in used, spoken + used)
spoken = hear("alt+e", "not checked")
off = run("sleep 1; " + EQ)
check("Equalizer turns off again", bool(re.match(r"\s*inactive\s", off)), spoken + off)
run(f"{U} xdotool key Escape; sleep 1; rm -rf /home/liveuser/.config/serrebios-equalizer; command -v headsetcontrol")

# DNS Configuration: the listed services, servers of your own, and the way back.
run(f"{U} xdotool key Super_L")
wait_for(active, "Applications", 12)
run(f"{U} xdotool type --delay 80 'dns conf'")
spoken = hear("Return", "in use", 15)
check("App search opens DNS Configuration and Linda reads the service in use", "NextDNS" in spoken and "in use" in spoken, spoken)
spoken = hear("Down", "Cloudflare") + hear("Return", "is now your DNS", 40)
used = run("resolvectl dns | head -1; resolvectl query --cache=no fedoraproject.org")
check("DNS Configuration switches to Cloudflare, encrypted", "Cloudflare is now your DNS" in spoken and "1.1.1.1#cloudflare-dns.com" in used
      and "45.90" not in used and "encrypted transport: yes" in used, spoken + used)
run(f"{U} xdotool key Return; sleep 1; {U} xdotool key Escape; sleep 1")
for servers, encrypted in (("9.9.9.9#dns.quad9.net", "yes"), ("8.8.8.8#dns.google", "yes"), ("208.67.222.222#dns.opendns.com", "yes"), ("1.0.0.1", "no")):
    used = run(f"serrebios-dns set '{servers}'; resolvectl dns | head -1; resolvectl query --cache=no fedoraproject.org", 90)
    check(f"DNS server {servers} answers", servers in used and f"encrypted transport: {encrypted}" in used, used)
refused = run("serrebios-dns set '1.1.1.1 8.8.8.8#dns.google'; serrebios-dns set $'1.1.1.1#a.b\\nDNSSEC=no'; serrebios-dns set example.com; resolvectl dns | head -1")
check("DNS Configuration refuses what is not a server address", refused.count("Not a DNS server address") == 3 and "1.0.0.1" in refused, refused)
back = run("serrebios-dns set default; " + DNS, 90)
check("NextDNS returns when chosen again", '"DOT"' in back and PROFILE in back and "0.0.0.0" in back, back)

# The volume and camera announcements go through spd-say, not through Linda
# (serrebios-key-announce), so Linda's log never has them. Capture spd-say's
# words instead, as the installer-speech check below does, and put the real
# spd-say back before the Fenrir check needs it.
run(f"printf '#!/bin/sh\\necho \"$*\" >>/tmp/said\\n' >/tmp/spd-say; chmod 755 /tmp/spd-say; >/tmp/said; chmod 666 /tmp/said; "
    "mount --bind /tmp/spd-say /usr/bin/spd-say")


def said(keys: str, word: str) -> str:
    return run(f">/tmp/said; {U} xdotool key {keys}; "
               f"for i in $(seq 40); do grep -q '{word}' /tmp/said && break; sleep .25; done; cat /tmp/said")


told = "".join(said(key, word) for key, word in (("XF86AudioLowerVolume", "Volume 65%"), ("XF86AudioMute", "muted"), ("XF86AudioMute", "Volume 65%"),
                                                 ("XF86AudioRaiseVolume", "Volume 70%")))
check("The volume keys are announced", all(word in told for word in ("Volume 65%", "Volume 65%, muted", "Volume 70%")), told)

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
spoken = run(f">/tmp/said; {U} xdotool key Return; "
             "for i in $(seq 60); do grep -q 'reports its shutter' /tmp/said && break; sleep .25; done; cat /tmp/said")
check("App search opens Check camera shutter and it says the result", "No camera here reports its shutter" in spoken, spoken)
run("umount /usr/bin/spd-say")

fenrir = run(f"{U} fenrir -write-config /tmp/fenrir-live.toml; grep -E '^(module|rate) ' /tmp/fenrir-live.toml; "
             # SELinux stops the speech service when this root shell starts it, so let the user's own manager do it.
             f"{U} systemd-run --user --quiet --pipe --wait spd-say -O")
check("Speech Dispatcher offers eSpeak NG", "espeak-ng" in fenrir.splitlines(), fenrir)
check("Fenrir uses ReLoq C at Linda's speed", "module = 'reloq'" in fenrir and "rate = 22" in fenrir and "\nreloq" in fenrir.replace("\r", ""), fenrir)

console = run("systemctl is-enabled fenrir.service; chvt 3; sleep 7; pgrep -f '^/opt/fenrir/fenri[r]' && echo reads; "
              "grep -c 'Start of playback on ALSA' /run/fenrir/speech-dispatcher.log; chvt 7; sleep 4; "
              "pgrep -f '^/opt/fenrir/fenri[r]' || echo desktop-again; ausearch -m avc -ts recent 2>/dev/null | grep -aE 'kmscon|sd_reloq'")
check("Fenrir speaks at the login prompt of a text console and leaves the desktop alone",
      all(part in console for part in ("enabled", "reads", "desktop-again")) and bool(re.search(r"(?m)^[1-9]\d*\s*$", console.split("reads")[-1]))
      and "denied" not in console, console)

# The container itself needs a download of about 400 MB, so this stops at the live session's message.
debian = run(f"rpm -q podman distrobox; grep liveuser /etc/subuid; readlink /usr/local/bin/apt-get; {U} apt-get update; "
             f"{U} gio mime application/vnd.debian.binary-package | head -1")
check("apt-get and .deb files use the Debian container", debian.count("not installed") == 0 and "liveuser:" in debian
      and "Install SerrebiOS and restart before using Debian programs." in debian and "debian-install-package.desktop" in debian, debian)

# The Ubuntu and Arch containers need downloads of their own, so this stops at the
# live session's not-set-up messages, like the Debian check above. Arch is on by
# default, so its first use goes to the same set-up step as Ubuntu's.
containers = run(f"readlink /usr/local/bin/ubuntu-install /usr/local/bin/arch-install /usr/local/bin/aur-install; "
                 f"{U} ubuntu; {U} archlinux; systemctl --global is-enabled serrebios-distrobox-update.timer")
flat = containers.replace("\r", "")
check("Ubuntu and Arch are ready to set up, and container updates are on",
      "ubuntu\narchlinux\narchlinux" in flat
      and "Install SerrebiOS and restart before using Ubuntu programs." in flat
      and "Install SerrebiOS and restart before turning on Arch programs." in flat
      and "\nenabled" in flat, containers)

# Snap programs need the store for their first download, so this stops at
# readiness: the package, the socket that starts snapd on demand, and /snap.
snap = run("rpm -q snapd; systemctl is-enabled snapd.socket; readlink /snap")
check("Snap programs are ready and on",
      "snapd-" in snap and "\nenabled" in snap.replace("\r", "")
      and "/var/lib/snapd/snap" in snap, snap)

# Beta sources: the Flathub Beta system remote, and Mozilla's repository
# limited to the Firefox channel packages (plain firefox stays Fedora's).
optional = run("dnf5 repo list --all | grep -E '^(code|tailscale-stable) '")
check("The repositories of VS Code and Tailscale are there and off", optional.count("disabled") == 2, optional)
beta = run("flatpak --system remotes; cat /etc/yum.repos.d/mozilla.repo; ls /etc/pki/rpm-gpg/")
check("Beta sources are set up: Flathub Beta and the Mozilla channel repository",
      "flathub-beta" in beta and "packages.mozilla.org/rpm/firefox" in beta
      and "includepkgs=firefox-beta" in beta and "RPM-GPG-KEY-mozilla-release" in beta, beta)

linda = run("rpm -q getlinda-linda; cat /usr/share/serrebios-linda/path; readlink /nix/var/nix/gcroots/linda; readlink -f /usr/local/bin/linda").split()
check("Linda is the one from her package", len(linda) == 4 and linda[1] == linda[2] and linda[3].startswith(linda[1] + "/"), str(linda))
kept = run(f"{U} gsettings get org.mate.control-center.keybinding:/org/mate/desktop/keybindings/serrebios-linda/ action; "
           "cd /sys/fs/cgroup/user.slice; cat memory.min user-1000.slice/memory.min user-1000.slice/user@1000.service/memory.min "
           "user-1000.slice/user@1000.service/session.slice/memory.min")
check("Ctrl+Alt+N starts Linda with her priority, and her memory is kept at every level",
      "serrebios-linda-priority" in kept and len(re.findall(r"(?m)^536870912\r?$", kept)) == 4, kept)
# MATE does not start graphical-session.target, which Fedora's own portal unit needs.
portal = run(f"{U} busctl --user get-property org.freedesktop.portal.Desktop /org/freedesktop/portal/desktop org.freedesktop.portal.FileChooser version; "
             f"{U} gio mime application/epub+zip | head -1; {U} gio mime application/x-msi | head -1")
check("Flatpak apps can open links and files, and books and MSI files have an app", bool(re.search(r"^u \d", portal, re.M))
      and "trypsynth-paperback.desktop" in portal and "wine.desktop" in portal, portal)
# Keep the speech test independent of mirrors and today's available updates.
settings = run(f"{U} flatpak override --system --show; rpm -q xdg-desktop-portal-gtk at-spi2-core")
check("Flatpak accessibility for Linda and Orca", all(value in settings for value in (
    "GTK_A11Y=atspi", "ACCESSIBILITY_ENABLED=1", "QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1",
    "unset-environment=NO_AT_BRIDGE", "xdg-desktop-portal-gtk-", "at-spi2-core-")), settings)
later = run("systemctl start bitwarden-install zoom-update; systemctl show -p ConditionResult bitwarden-install zoom-update; "
            "systemctl is-enabled bitwarden-install.timer zoom-update.timer; flatpak --system remotes; flatpak --system list")
check("Bitwarden and Zoom wait for an installed system", later.count("ConditionResult=no") == 2 and later.count("enabled") == 2
      and "flathub" in later and "com.bitwarden" not in later, later)
small = run("ls /boot/*-rescue-* /usr/lib64/libQt6*.a; ls /usr/lib/firmware/qcom; "
            "readelf -SW /opt/blindpilot/_internal/wx/_core*.so | grep -c symtab; echo end")
check("The image leaves out build remains", small.split()[-4:] == ["sdx35", "sdx61", "0", "end"] and small.count("No such file") == 2, small)
languages = run("for lang in en zh_CN hi es ar fr bn pt id ur ru de uk ca@valencia sr@latin; do "
                "test -d /usr/share/locale/$lang || echo missing-$lang; done; "
                "test -d /usr/share/help/C && test -d /usr/share/help/ru && echo help-ok")
check("Global and European translations and fallback help present", "missing-" not in languages and "help-ok" in languages, languages)
store = run("rpm -q dnfdragora dnfdragora-updater; "
            "grep '^Name=' /usr/local/share/applications/serrebios-{store,updates}.desktop")
check("App Store and Software Updates replace Dragora", store.count("not installed") == 2
      and "Name=App Store" in store and "Name=Software Updates" in store, store)
offer = json.dumps({"upgrades": [{"name": name, "arch": arch, "evr": evr} for name, arch, evr in (
    ("apricot", "x86_64", "1"), ("plum", "noarch", "2"), ("speech-dispatcher", "x86_64", "3"), ("serrebi-blindback", "x86_64", "1"))]})
offer = f"case \"$*\" in *check-upgrade*) echo '{offer}'; exit;; esac"
run("mkdir -p /tmp/store-test; printf '%s\\n' '#!/bin/sh' "
    f"{shlex.quote(offer)} "
    "'echo \"apricot.x86_64|1|Fruit browser\"' 'echo \"plum.noarch|2|Fruit editor\"' "
    "'echo \"speech-dispatcher.x86_64|3|Speech service\"' "
    "'echo \"serrebi-blindback.x86_64|1|Folder backup\"' "
    ">/tmp/store-test/dnf5; printf '%b\\n' '#!/bin/sh' "
    "'if [ \"$1\" = list ]; then echo \"org.example.Fruit\\tx86_64\\tstable\\tFruit reader\\t1\\tuser\"; exit; fi' "
    "'echo \"app/org.example.Fruit/x86_64/stable\\tFruit reader\"' "
    ">/tmp/store-test/flatpak; chmod 755 /tmp/store-test/{dnf5,flatpak}; "
    f"({U} PATH=/tmp/store-test:/usr/local/bin:/usr/bin setsid serrebios-store "
    ">/tmp/store.log 2>&1 </dev/null &)")
wait_for(f"{U} xdotool getactivewindow getwindowname", "App Store", 20)
# App Store opens on its tabs. Leave on only the two sources that are replaced above, so nothing else can add results.
hear("alt+e alt+k alt+a alt+u alt+o alt+f", "Find software")
run(f"{U} xdotool type --delay 80 fruit")
spoken = hear("Return", "1 of 4", 30) + hear("Down", "2 of 4") + hear("Down", "3 of 4") + hear("Down", "4 of 4") + hear("Tab", "Install selected")
check("Linda reads packages and Install selected", "Fruit editor" in spoken and "Install selected" in spoken,
      spoken + run("cat /tmp/store.log"))
hear("alt+f", "Find software")
spoken = hear("alt+c", "'Updates', 'tab'")
check("Linda reads the section that a shortcut opens from the search box", "'Updates', 'tab'" in spoken, spoken)
time.sleep(3)
spoken = hear("alt+c", "1 of 4", 30) + hear("Down", "2 of") + hear("Down", "3 of") + hear("Tab", "Update all")
check("Linda reads packages and Update all", "Fruit editor" in spoken and "Update all" in spoken, spoken + run("cat /tmp/store.log"))
hear("alt+y", "not checked")
time.sleep(3)
spoken = hear("alt+c", "1 of", 30)
check("Linda reads Flatpak updates", "Fruit reader" in spoken, spoken + run("cat /tmp/store.log"))
hear("alt+b", "Browse")
hear("alt+y", "checked")
hear("alt+g Down", "Accessibility")  # It starts on Recently added, which has none of the packages above.
spoken = hear("alt+l", "Speech service", 30)
check("Linda reads the Accessibility category listing", "Speech service" in spoken, spoken + run("cat /tmp/store.log"))
hear("alt+g Down", "Serrebi apps")
spoken = hear("alt+l", "Results", 30) + hear("Down", "Fruit|service|backup") + hear("Down", "Fruit|service|backup") + hear("Down", "Fruit|service|backup")
check("Serrebi apps are discoverable", "Folder backup" in spoken, spoken + run("cat /tmp/store.log"))
hear("alt+d", "'Installed', 'tab'")
time.sleep(5)  # The list of installed apps fills itself. Its search field takes no keys until then.
hear("alt+n", "App name")
run(f"{U} xdotool type --delay 150 pluma")
spoken = hear("Return", "Pluma, ", 15)
check("Linda reads installed apps", "1 installed app" in spoken and "Pluma, " in spoken, spoken + run("cat /tmp/store.log"))
hear("alt+v", "'Drivers', 'tab'")
time.sleep(15)  # The list fills itself first. Then the shortcut checks again and goes to the list.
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

# Count only what she says once the installer starts.
run(f"S=$(stat -c%s {LOG}); {U} xhost +si:localuser:root; (PKEXEC_UID=1000 DISPLAY=:0 setsid liveinst >/tmp/liveinst.log 2>&1 < /dev/null &)")
out = wait_for("pgrep -a -f 'firefox.*anaconda|anaconda-webui|slitherer' | head -3", "firefox", 240)
check("installer opens in Firefox", "firefox" in out and "slitherer" not in out, out + run("tail -20 /tmp/liveinst.log"))
spoken = wait_for(f"tail -c +$((S+1)) {LOG} | grep -a 'Speaking ' | tail -40", r"(?i)anaconda|installation|welcome|language", 120)
check("Linda speaks the installer", bool(re.search(r"(?i)anaconda|installation|welcome|language", spoken)), spoken)
# The page says "Initializing..." first. Go on with Tab until three different controls were read.
spoken, controls, end = "", set(), time.time() + 150
while len(controls) < 3 and time.time() < end:
    spoken += run(f"s=$(stat -c%s {LOG}); {U} xdotool key Tab; sleep 2; tail -c +$((s+1)) {LOG} | grep -a 'Speaking ' | tail -4")
    controls = set(re.findall(r"'([^']+)'(?:, '[^']+')*?, '(?:button|combo box|link|edit|list|radio button|check box)'", spoken))
check("Linda reads the installer's controls with Tab", len(controls) >= 3, spoken)

disk = run("sync; lsblk -no NAME,LABEL,MOUNTPOINTS /dev/nvme0n1")
check("The live session and the open installer leave the internal disk unchanged",
      "Windows" in disk and "/" not in disk and disk_hash() == untouched, disk)
ntfs = run("rpm -q ntfs-3g ntfsprogs; ls /etc/polkit-1/rules.d/")
check("NTFS support present", "ntfs-3g-" in ntfs and "50-mount-internal-drives.rules" in ntfs, ntfs)
drv = run("KV=$(uname -r); find /usr/lib/modules/$KV -name 'nvidia.ko*'; "
          "modinfo -p snd_hda_intel | grep -o '^patch:'; grep -h PATCH_LOADER /usr/lib/modules/$KV/config; "
          "ls /usr/lib/firmware/serrebios-hda.fw; rpm -q alsa-firmware akmods >/dev/null && echo pkgs-ok; "
          "rpm -qa '*nvidia*'; systemctl is-enabled live-sound-report.timer akmods")
check("all drivers present", all(x in drv for x in ("patch:", "PATCH_LOADER=y", "hda.fw", "pkgs-ok")), drv)
check("Driver services enabled and automatic NTFS reports disabled", "disabled" in drv and drv.count("enabled") == 1, drv)
check("NVIDIA's driver is not in the image, only the firmware nouveau needs",
      "nvidia.ko" not in drv and re.findall(r"(?m)^\S*nvidia\S*", drv) == re.findall(r"(?m)^nvidia-gpu-firmware-\S+", drv) != [], drv)
repos = run("dnf5 repo list --enabled")
check("Fedora updates come from the mirrors and the main server",
      all(re.search(rf"(?m)^{name}\s", repos) for name in ("updates", "updates-main")), repos)
check("RPM Fusion Free and Nonfree enabled with their source packages",
      all(re.search(rf"(?m)^rpmfusion-{kind}{part}{source}\s", repos) for kind in ("free", "nonfree")
          for part in ("", "-updates", "-tainted") for source in ("", "-source")), repos)
ae9 = run("modinfo -F vermagic snd-hda-codec-creative-ae9; uname -r; cat /usr/lib/udev/rules.d/00-ae9-override.rules; "
          "command -v ae9-get-firmware innoextract")
check("Sound Blaster AE-9 driver matches the kernel and claims the card",
      ae9.count(run("uname -r").strip()) == 2 and "driver_override" in ae9 and "bin/innoextract" in ae9
      and "bin/ae9-get-firmware" in ae9, ae9)
# Hardware of four real PCs with the kernel module for each device: Alienware Area-51 R7,
# then Lenovo IdeaPad 82X7, then ASUS ROG Strix GL10CS, then Dell Precision 3480 (Dave's).
PC = {"pci:v000010DEd00001F08sv00001028sd00003758bc03sc00i00": "nouveau", "pci:v000010DEd000010F9sv00001028sd00003758bc04sc03i00": "snd_hda_intel",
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
      "pci:v000010DEd00002182sv00001043sd000086ABbc03sc00i00": "nouveau", "pci:v000010ECd00008168sv00001043sd0000205Fbc02sc00i00": "r8169",
      "pci:v00008086d0000A370sv00008086sd00000034bc02sc80i00": "iwlwifi", "pci:v00008086d0000A348sv00001043sd00002180bc04sc03i00": "snd_hda_intel",
      "hdaudio:v10EC0887r00100000a01": "snd_hda_codec_alc882", "pci:v00008086d00002822sv00001043sd000013C1bc01sc04i00": "ahci",
      "usb:v8087p0AAAd0002dcE0dsc01dp01icE0isc01ip01in00": "btusb",
      "pci:v00008086d0000A7A0sv00001028sd00000000bc03sc00i00": "i915", "pci:v000010DEd000025BBsv00001028sd00000000bc03sc00i00": "nouveau",
      "pci:v00008086d000051F0sv00001028sd00000000bc02sc80i00": "iwlwifi", "pci:v00008086d00000DC5sv00001028sd00000000bc02sc00i00": "e1000e",
      "pci:v00008086d000051C8sv00001028sd00000000bc04sc01i00": "snd_sof_pci_intel_tgl", "usb:v8087p0033d0002dcE0dsc01dp01icE0isc01ip01in00": "btusb"}
missing = [alias for alias, module in PC.items() if module not in run(f"modprobe -R '{alias}'").split()]
firmware = run("cd /usr/lib/firmware && ls ath10k/QCA6174/hw3.0/board-2.bin* iwlwifi-so-a0-hr-b0-89* iwlwifi-9000-pu-b0-jf-b0-* iwlwifi-so-a0-gf-a0-* "
               "intel/ibt-19-0-4.sfi* intel/ibt-17-16-1.sfi* intel/ibt-0040-0041.sfi* intel/sof/sof-rpl.ri* i915/adlp_dmc.bin* rtl_nic/rtl8168h-2.fw* 2>&1; modinfo -n btusb uvcvideo ucsi_ccg alienware_wmi xpad tun ovpn; "
               "rpm -q thermald tailscale printer-driver-brlaser splix ptouch-driver sane-airscan fwupd intel-media-driver NetworkManager-{openvpn,l2tp,pptp,sstp,strongswan}-gnome")
check("The four reference PCs' hardware has drivers", not missing and "cannot access" not in firmware
      and "ERROR" not in firmware and "not installed" not in firmware, f"{missing}\n{firmware}")
found = run("serrebios-drivers match pci:v000010DEd00001F08sv0sd0bc03sc00i00; serrebios-drivers match pci:v000010DEd00001B81sv0sd0bc03sc00i00; "
            "serrebios-drivers match pci:v000014E4d00004331sv0sd0bc02sc80i00; serrebios-drivers match pci:v0000168Cd0000003Esv0sd0bc02sc80i00; "
            "serrebios-drivers match usb:v27C6p550Ad0100; serrebios-drivers match usb:v045Ep02FE; serrebios-drivers match usb:v17E9p6006; "
            "serrebios-drivers match usb:v045Ep0B12; serrebios-drivers match pci:v000010DEd000025BBsv0sd0bc03sc00i00")
check("Driver detection picks the right package", found.split() == [
    "xorg-x11-drv-nvidia", "xorg-x11-drv-nvidia-580xx", "broadcom-wl", "none", "libfprint-tod-goodix", "akmod-xone", "displaylink", "none", "xorg-x11-drv-nvidia"], found)
hardware = run(f"{U} serrebios-drivers list", 180)
print(hardware)
check("The driver list shows this VM's hardware and the update check", "Working." in hardware and "driver e1000e" in hardware
      and re.search("up to date|updates available|Waiting for matching", hardware) and "Traceback" not in hardware, hardware)
auto = run("systemctl start driver-install.service; systemctl show -p ConditionResult driver-install.service")
check("Automatic driver installation stays off in the live session", "ConditionResult=no" in auto, auto)
bl = run("grep -rhE 'blacklist.*nouveau' /etc/kernel/cmdline /etc/modprobe.d /usr/lib/modprobe.d /proc/cmdline; echo end")
check("Nothing blocks nouveau", bl.strip() == "end", bl)
space = run("df --output=size -k / | tail -1; awk '/MemTotal/ {print $2}' /proc/meminfo; systemctl show -p Result --value serrebios-live-space")
check("The live session can write to half of the memory", int(space.split()[0]) > int(space.split()[1]) * .45 and "success" in space, space)
swap = run("sysctl -n vm.swappiness vm.page-cluster; cat /sys/block/zram0/disksize; awk '/MemTotal/ {print $2 * 1024}' /proc/meminfo; "
           "cat /sys/block/zram0/comp_algorithm; swapon --show --noheadings")
parts = swap.split()
check("Swap is full-size lz4 compressed RAM with low-latency settings", parts[:2] == ["100", "0"]
      and abs(int(parts[2]) - int(float(parts[3]))) < 512 * 1024**2 and "[lz4]" in swap and "zram0" in swap, swap)
sock = run(f"{U} systemctl --user is-enabled speech-dispatcher.socket")
check("Speech Dispatcher socket activation is on", sock.strip() == "enabled", sock)
nonfree = run("dnf5 -q repoquery --qf '%{name} %{repoid}' intel-media-driver; dnf5 repolist --enabled")
check("RPM Fusion Nonfree is available so its packages can be found", "rpmfusion-nonfree" in nonfree and "intel-media-driver" in nonfree, nonfree)
repos = run("dnf5 repolist --enabled; ls /etc/pki/rpm-gpg/RPM-GPG-KEY-docker-ce /etc/yum.repos.d/docker-ce.repo /etc/yum.repos.d/microsoft-edge.repo /etc/yum.repos.d/vscode.repo /etc/yum.repos.d/tailscale.repo")
check("Popular repositories are in, and no testing repository is on",
      all(name in repos for name in ("docker-ce.repo", "microsoft-edge.repo", "vscode.repo", "tailscale.repo", "docker-ce-stable", "microsoft-edge", "RPM-GPG-KEY-docker-ce")) and "cannot access" not in repos
      and "testing" not in repos.lower().split("repo id")[1], repos)
rhv = run(f"{U} spd-say -O; {U} spd-say -o rhvoice -L; rpm -q speech-dispatcher-rhvoice rhvoice-voice-slt; ls /etc/yum.repos.d/axelek-rhvoice.repo")
check("RHVoice is installed with the slt voice and its repository", "\nrhvoice" in rhv and "slt" in rhv.lower()
      and "not installed" not in rhv and "axelek-rhvoice.repo" in rhv, rhv)
note = run(f"{U} systemctl --user is-enabled serrebios-notification-history.service; {U} notify-send 'Test notification' 'Checking the history'; "
           f"for i in $(seq 20); do {U} serrebios-notification-history --list | grep -q 'Test notification' && break; sleep 1; done; {U} serrebios-notification-history --list", 90)
check("Notification history keeps notifications", "enabled" in note and "Test notification" in note and "Checking the history" in note, note)
run(f"({U} setsid serrebios-notification-history >/tmp/history.log 2>&1 </dev/null &)")
opened = wait_for(active, "Notification History", 15)
run(f"sleep 1; {U} xdotool key Delete; sleep 1; {U} xdotool key Escape")
left = run(f"{U} serrebios-notification-history --list; cat /tmp/history.log")
check("Notification History is a window that deletes a notification", "Notification History" in opened and "Test notification" not in left
      and "Traceback" not in left, opened + left)
hdmi = run(f"{U} wpctl status | grep -i -c hdmi; ls /etc/wireplumber/wireplumber.conf.d/")
check("HDMI-last rule installed", "hdmi-last" in hdmi, hdmi)
evv = run(f"{U} spd-say -O; ls /usr/local/share/openevv/ /opt/audiogame-manager/audiogame-manager.sh; command -v audiogame-manager yad winetricks")
check("OpenEVV and audiogame-manager present", all(x in evv for x in ("\nopenevv", "Setup.exe", "manager.sh", "bin/yad", "bin/winetricks")), evv)
games = run("! rpm -q --quiet steam && ! rpm -q --quiet lutris && ! rpm -q --quiet blender && ! rpm -q --quiet godot && "
            "! rpm -q --quiet serrebi-hearthstone-deps && test -x /usr/local/bin/serrebios-first-use && "
            "for f in steam net.lutris.Lutris blender org.godotengine.Godot; do grep -qx Terminal=false /usr/local/share/applications/$f.desktop || echo missing-$f; done; echo games-ok")
one = run("grep -lx 'Name=TeamTalk 5' /usr/share/applications/*.desktop /usr/local/share/applications/*.desktop | wc -l; echo counted")
check("TeamTalk is in the menu once", re.search(r"^1\s*$", one, re.M) is not None, one)
check("Steam, Lutris, Blender and Godot wait for their first start", "games-ok" in games and "missing-" not in games, games)
rq = run(f"{U} spd-say -o reloq -w 'ReLoq speech test' && "
         f"{U} test -r /home/liveuser/.config/linda/addons/reloqC/synthDrivers/reloqC/libreloq_eci.so && echo reloq-ok")
check("ReLoq C available to Speech Dispatcher and Linda", "\nreloq" in evv and "reloq-ok" in rq, evv + rq)
timers = run("for t in linda-update zoom-update driver-install dnf5-automatic "
             "bitwarden-install discord-install edge-install signal-install teams-install "
             "source-app-update@sona-bt-pair; do systemctl is-enabled --quiet $t.timer || echo missing-$t; "
             "done; systemctl is-enabled --quiet serrebi-apps-update.timer || echo legacy-off; "
             "for t in fauxdacious-update openevv-update source-app-update@fenrir source-app-update@fastroute source-app-update@whisper; "
             "do systemctl is-enabled --quiet $t.timer && echo old-$t; done; echo timers-done")
check("update and install timers enabled, source-build timers gone", "missing-" not in timers and "legacy-off" in timers
      and "old-" not in timers and "timers-done" in timers, timers)
# As after waking from sleep: the first try comes before the network, and a later one works.
retry = run("mkdir -p /run/systemd/system/linda-update.service.d; printf '[Unit]\\nConditionKernelCommandLine=\\n[Service]\\nRestartSec=3\\nExecStart=\\n"
            "ExecStart=/usr/bin/test -e /run/online\\n' >/run/systemd/system/linda-update.service.d/test.conf; systemctl daemon-reload; rm -f /run/online; "
            "systemctl start --no-block linda-update; sleep 2; systemctl show -p SubState --value linda-update; touch /run/online; sleep 12; "
            "systemctl show -p Result -p ActiveState -p NRestarts linda-update; rm -r /run/systemd/system/linda-update.service.d; systemctl daemon-reload")
check("An update that fails while offline runs again by itself", "auto-restart" in retry and "Result=success" in retry
      and "ActiveState=inactive" in retry, retry)
sock = run("systemctl is-active nix-daemon.socket && test -S /nix/var/nix/daemon-socket/socket && echo nix-ok")
check("Nix daemon socket available", "nix-ok" in sock, sock)

# Exercise menu entries as liveuser, including Fenrir's terminal-only mode.
for app, desktop in {
    "teamtalk": "/usr/share/applications/serrebi-teamtalk.desktop",
    **{app: f"/usr/share/applications/mason-{app}.desktop" for app in ("fastedit", "fastgh", "fastsmrw", "fastplay")},
    "fastroute": "/usr/local/share/applications/fastroute.desktop",
    "fenrir": "/usr/local/share/applications/fenrir.desktop",
}.items():
    started = run(f"{U} gio launch {desktop} >/tmp/{app}.log 2>&1 && echo launched; sleep 5")
    # The process name can come from either the symlink or the underlying binary.
    launch = run(f'for p in /proc/[0-9]*/exe; do case "$(readlink "$p")" in /opt/{app}/*) '
                 'echo "started $(readlink "$p")"; pid=${p#/proc/}; kill "${pid%/exe}";; esac; done')
    check(f"{app} launches", "launched" in started and f"started /opt/{app}/" in launch, started + launch + run(f"tail -8 /tmp/{app}.log"))

# Sona Telegram is the Telegram client in the image. Telegram Desktop is not, by request.
check("Telegram Desktop is not in the image", "not installed" in run("rpm -q telegram-desktop"), run("rpm -q telegram-desktop"))

# The installer runs since the tests above. Tell its listener about a failure as the installer does.
run(f"printf '#!/bin/sh\\necho \"$*\" >>/tmp/said\\n' >/tmp/spd-say; chmod 755 /tmp/spd-say; >/tmp/said; chmod 666 /tmp/said; "
    "mount --bind /tmp/spd-say /usr/bin/spd-say")
failure = base64.b64encode(rb"""
import sys
from gi.repository import Gio, GLib
bus = Gio.DBusConnection.new_for_address_sync(open("/run/anaconda/bus.address").read().strip(), Gio.DBusConnectionFlags(9), None, None)
bus.emit_signal(None, "/org/fedoraproject/Anaconda/Boss", "org.freedesktop.DBus.Properties", "PropertiesChanged",
                GLib.Variant("(sa{sv}as)", ("org.fedoraproject.Anaconda.Boss", {"PendingErrorMessage": GLib.Variant("s", "No space left"),
                                                                              "PendingErrorType": GLib.Variant("s", "error")}, [])))
bus.flush_sync()
""").decode()
told = run(f"systemctl is-active serrebios-install-speech.service; echo {failure} | base64 -d | python3 -; sleep 4; cat /tmp/said; "
           "journalctl -b --no-pager -u serrebios-install-speech | tail -5")
check("A failed installation is spoken", "The installation failed. No space left" in told.split("\n--")[0] and "Traceback" not in told, told)

# Programs from Sona and from their own authors.
SONA = ("sona-bt-pair")
there = run(f"for app in {SONA}; do test -s /opt/$app/.revision && systemctl is-enabled -q source-app-update@$app.timer && "
            "! find /opt/$app -type f \\( -name '*.so*' -o -perm -111 \\) -exec ldd {} + 2>/dev/null | grep 'not found' && echo ready $app; done", 120)
check("The added programs are installed, complete and updated daily", there.count("ready ") == len(SONA.split()), there)
packaged = run("rpm -q serrebios-fenrir serrebios-fastroute serrebios-whisper serrebios-fauxdacious serrebios-openevv serrebios-ocrdesktop serrebios-antimicrox serrebios-umu-launcher serrebios-forza-motorsport serrebios-steam-access serrebios-civ5-access serrebios-sfv-access serrebios-game-access serrebios-browser-games serrebios-prism-bridge serrebios-shadow-rine serrebios-mtg-arena serrebios-osara >/dev/null && test \"$(readlink -f $(command -v steam))\" = /usr/local/bin/steam && umu-run --version && test -s /usr/share/forza-motorsport-linux/downloads && test -s /usr/libexec/serrebios-forza/forza-launch.exe && test -s /usr/libexec/serrebios-forza/forza-speech.dll && "
               "( for n in mk9 budokai1 budokai3 sc2 sc3; do test -x /usr/bin/$n-access && test -s /usr/share/applications/$n-access.desktop || exit 1; done ) && "
               "( for n in 1 2 3 4 5 6 7 8 10 12 -resonance; do test -x /usr/bin/ff$n-access && test -s /usr/share/applications/ff$n-access.desktop || exit 1; done ) && test -x /usr/bin/steam-melonloader && test -s /usr/libexec/serrebios-prism/linda-sapi.dll && test -s /usr/libexec/serrebios-prism/ZDSRAPI.dll && test -x /opt/fenrir/fenrir && test -x /opt/fastroute/FastRoute && test -x /opt/whisper/lib/whisper-cli && "
               "test -x /opt/fauxdacious/bin/fauxdacious && test -x /usr/lib64/speech-dispatcher-modules/sd_openevv && "
               "! rpm -q --quiet golang && ! rpm -q --quiet cmake && echo packaged-ok")  # gcc stays: akmods needs it for new kernels
check("Fenrir, FastRoute, Whisper, Fauxdacious, OpenEVV, umu-launcher, Forza Motorsport, Steam access, Civilization V Access, Street Fighter V Access, the 23 games of game-access, the browser games, Shadow Rine, MTG Arena and OSARA are packages, with no build toolchain", "packaged-ok" in packaged, packaged)
sona = run("rpm -q chase-sona-tools chase-sona-media-center chase-sona-mud chase-postroom chase-sona-telegram >/dev/null && "
           "test -x /usr/local/bin/sona-media-center && test -x /usr/local/bin/sona-mud && test -x /usr/bin/postroom && test -x /usr/bin/sona-telegram && "
           "test -s /opt/sona-tools/lib/dictate-worker.py && "
           "for t in sona-tools postroom sona-media-center sona-mud; do systemctl is-enabled -q source-app-update@$t.timer && echo timer-on-$t; done; echo sona-ok")
check("The Sona programs are DNF packages, with no source update timers", "sona-ok" in sona and "timer-on-" not in sona, sona)
cast = run("rpm -q serrebi-caster serrebi-scrcpy uxplay android-tools && firewall-cmd --list-services; "
           f"{U} gsettings get org.mate.control-center.keybinding:/org/mate/desktop/keybindings/serrebios-cast-window/ action; "
           "pgrep -u liveuser -af 'sona-bt-pair$' && echo agent-runs")
check("Casting and phone screens have their programs, keys and firewall opening, and the Bluetooth agent runs",
      "not installed" not in cast and "serrebios-cast" in cast and "caster --cast-window" in cast and "agent-runs" in cast, cast)
GROUPED = base64.b64encode(b"""
import fnmatch, subprocess
text = open("/usr/local/bin/serrebios-store").read()
start = text.index("DEVELOPERS = {")
space = {}
exec(text[start:text.index("\\n}\\n", text.index("CATEGORIES = {")) + 3], space)
makers = [name for names, _ in space["DEVELOPERS"].values() for name in names]
topics = [name for group, both in space["CATEGORIES"].items() if group not in space["DEVELOPERS"] for names in both for name in names]
ours = subprocess.run(["dnf5", "-q", "--repo=serrebios", "repoquery", "--qf", "%{name}\\n"], capture_output=True, text=True).stdout.split()
prefixes = ("serrebi-", "serrebios-", "mason-", "orinks-", "trypsynth-", "brynify-", "getlinda-", "chase-", "onj-", "ashu-", "nick-", "matalvernaz-")
helpers = {"serrebios-desktop", "serrebios-gvfs-google", "serrebi-hearthstone-deps", "getlinda-linda-keyd"}
wrong = [name for name in {*ours} - helpers if name.startswith(prefixes)
         and (topics.count(name) != 1 or sum(fnmatch.fnmatch(name, x) for x in makers) != 1)]
print("GROUPED", len(ours) > 50, sorted({name for name in topics if topics.count(name) > 1 or "*" in name}), sorted(wrong))
""").decode()
grouped = run(f"echo {GROUPED} | base64 -d >/tmp/grouped.py; python3 /tmp/grouped.py", 90)
check("Every app has one topic in App Store, and ours one developer", "GROUPED True [] []" in grouped, grouped)
nogames = run("test ! -e /usr/local/bin/serrebios-game && test ! -d /opt/space-battles && echo no-sona-games")
check("No Sona games are included", "no-sona-games" in nogames, nogames)
menu = run("cd /usr/local/share/applications; for f in *.desktop; do command -v $(sed -n 's/^Exec=//p' $f | head -1 | cut -d' ' -f1) >/dev/null "
           "|| echo missing $f; done; " + f"{U} gio mime x-scheme-handler/mailto | head -1")
check("Every menu entry starts an installed program, and Evolution stays the mail program", "missing" not in menu
      and "Evolution" in menu, menu)
windows = []
for command, title in (("sona-media-center", "Media Center"),
                       ("sona-mud", "MUD"), ("postroom", "Postroom"), ("sona-bt-pair --window", "Bluetooth")):
    name = command.split()[0]
    # A process group of its own, so that everything the program starts ends with it.
    run(f"({U} HOME=/home/liveuser setsid sh -c 'echo $$ >/tmp/{name}.pid; exec {command}' >/tmp/{name}.log 2>&1 </dev/null &)")
    seen = wait_for(f"{U} xdotool search --onlyvisible --name '{title}' getwindowname 2>&1", title, 40)
    if title not in seen:
        windows.append(name + "\n" + run(f"tail -5 /tmp/{name}.log"))
    # A game that is still loading can ignore the request to end, and would keep the keyboard.
    run(f"g=$(cat /tmp/{name}.pid); kill -- -$g; for i in $(seq 25); do kill -0 -- -$g 2>/dev/null || break; sleep .2; done; kill -KILL -- -$g 2>/dev/null")
check("Every added program opens its window", not windows, "\n".join(windows))
ready = run("command -v linux-game-manager; ls /opt/linux-game-manager/.install/Papa* /dev/ntsync; modinfo -F vermagic wl; lsmod | grep -c '^wl '; "
            "systemctl list-units --all 'serrebios-broadcom*' --no-legend | wc -l")
check("Linux Game Manager, ntsync and an idle Broadcom driver are ready", ready.count("/usr/local/bin/") == 1 and ready.count("Papa Sangre") == 2
      and "/dev/ntsync" in ready and "SMP" in ready and ready.split()[-2:] == ["0", "0"], ready)

# The Windows shortcuts, each by the window it leaves active.
KEYS = base64.b64encode(rb"""
w() { i=$(xdotool getactivewindow 2>/dev/null) && echo "$(xdotool getwindowname $i) [$(xprop -id $i WM_CLASS | cut -d'"' -f4)]" || echo none; } 2>/dev/null
until_is() { for i in $(seq 75); do [[ $(w) == $1 ]] && { sleep .3; return; }; sleep .2; done; return 1; }  # It is active a moment before it gets the keyboard.
t() { xdotool key --delay 40 $1; until_is "$2" || { echo "BAD $1 gave $(w), not $2"; exit; }; }
is() { xprop -id $(xdotool search --onlyvisible --class pluma | tail -1) _NET_WM_STATE WM_STATE | grep -q "$2" || echo "BAD $1: $(w) is not $2"; }
setsid pluma >/dev/null 2>&1 & until_is "*Pluma*" || echo BAD pluma; setsid mate-calc >/dev/null 2>&1 & until_is "Calculator*" || echo BAD calculator
C="Calculator*"; D="Desktop*"
t super+e "Computer*"; t alt+F4 "$C"; t super+r "Run App*"; t Escape "$C"; t super+f "Search*"; t alt+F4 "$C"; t super+s "Search*"; t alt+F4 "$C"
t super+i "Control*"; t alt+F4 "$C"; t super+u "Assistive*"; t alt+F4 "$C"; t super+Pause "System*"; t alt+F4 "$C"; t ctrl+shift+Escape "System*"; t alt+F4 "$C"
t ctrl+Escape "Applications*"; t ctrl+Escape "$C"; t ctrl+alt+t "*Terminal*"; t alt+F4 "$C"; t ctrl+alt+Tab "Windows*"; t Return "*Pluma*"; t alt+Tab "$C"
t ctrl+alt+Delete "Security*"; t Escape "$C"; t super+d "$D"; t super+d "$C"; t super+m "$D"; t alt+F4 "*\[Mate-session]"; t Escape "$D"; t shift+super+m "$C"
t super+1 "*\[Caja]"; one=$(xdotool getactivewindow); xdotool key --delay 40 shift+super+1
for i in $(seq 75); do two=$(xdotool getactivewindow 2>/dev/null); [ "${two:-$one}" != $one ] && break; sleep .2; done; until_is "*\[Caja]"; [ "$two" != $one ] || echo BAD shift+super+1
xdotool key --delay 40 alt+F4; for i in $(seq 75); do [ "$(xdotool getactivewindow 2>/dev/null)" = $one ] && break; sleep .2; done; sleep .3; t alt+F4 "$C"
t alt+Tab "*Pluma*"; for k in Up:MAXIMIZED_HORZ Down:Normal Left:MAXIMIZED_VERT Right:MAXIMIZED_VERT Down:Normal; do xdotool key super+${k%:*}; sleep 1; is super+${k%:*} ${k#*:}; done
t super+m "$D"; t shift+super+m "*Pluma*"; p=$(xdotool getactivewindow); t super+Down "$C"; xdotool windowactivate $p; until_is "*Pluma*" || echo BAD pluma is not back; t alt+Tab "$C"; xdotool key Print; sleep 2; timeout 3 xclip -selection clipboard -t TARGETS -o | grep -q image/png || echo BAD Print
xdotool key super+l; for i in $(seq 50); do mate-screensaver-command -q | grep -q "is active" && break; sleep .2; done; mate-screensaver-command -q | grep "is active" || echo BAD lock
mate-screensaver-command -d; sleep 2; echo "keys done $(w)"
""").decode()
pressed = run(f"echo {KEYS} | base64 -d >/tmp/keys.sh; {U} HOME=/home/liveuser bash /tmp/keys.sh 2>&1", 300)
check("The Windows shortcuts work", "BAD" not in pressed and "keys done" in pressed, pressed)
panel = hear("super+t", "button", 8) + "\n--\n" + hear("shift+super+t", "button", 8) + "\n--\n" + hear("super+b", "icon|frame", 8)
check("Windows+T and Windows+B move to the panel and Linda reads it", panel.count("button") > 1
      and re.search("SELinux|network|Bluetooth|icon", panel.split("--")[-1]) is not None, panel)

# The add-on store, and a braille display that is plugged in now.
store = run("grep -hE 'Add-on store mirror|File .*addonStoreMirror' /home/liveuser/.local/state/linda/*.log | sort | uniq -c")
check("Linda uses the Serrebi Add-on Store", "nvda.serrebiradio.com" in store and "File " not in store, store)
state = run("systemctl show -p NRestarts -p ActiveState brltty; ausearch -m avc -ts boot 2>/dev/null | grep -Ec 'scontext=[^ ]*brltty_t.*tcontext=[^ ]*:(unconfined_t|initrc_t):'; "
            "ls -l /proc/$(pgrep -x brltty | head -1)/fd | grep -c pidfd")
check("BRLTTY stays up and frugal without a display", "NRestarts=0" in state and "ActiveState=active" in state
      and state.split()[-2] == "0" and int(state.split()[-1]) < 50, state)
run("echo 'braille-parameters bm:variokeys=yes' >>/etc/brltty.conf; systemctl restart brltty")
threading.Thread(target=braille_display, daemon=True).start()
found = wait_for(f"grep 'display driver .brltty' {LOG}", "40 cells", 40)
since = len(cells_shown)
run(f"{U} xdotool key alt+F1")
check("Linda shows the panel menu on a braille display", "40 cells" in found and in_braille("pplications", since, 20),
      str(cells_shown[-5:]) + run("systemctl status brltty --no-pager; journalctl -b -u brltty --no-pager | tail -20"))
run(f"stat -c%s {LOG} >/tmp/braille-from")
plug.sendall(b"\x1b\x24\x20")  # Display6, the down arrow with variokeys
time.sleep(0.3)
plug.sendall(b"\x1b\x24\x00")
down = wait_for(f"tail -c +$(cat /tmp/braille-from) {LOG} | grep Speaking", "'Accessories', 'subMenu'", 30)
check("The arrow keys of a braille display reach the desktop", "'Accessories', 'subMenu'" in down, down)
run(f"{U} xdotool key Escape Escape; sleep 1")
run("pkill -u liveuser pluma; pkill -u liveuser mate-calc")

# Bring speech back. spd-say writes its words to /tmp/said here.
PID = "pgrep -u liveuser -f 'share/linda/linda.py' | head -1"
first = run(PID).strip()
run(f"{U} xdotool key ctrl+alt+n; sleep 10")
again = wait_for(PID, r"\d", 30).strip()
check("Ctrl+Alt+N starts Linda again", first != again and again.isdigit(), f"{first} {again}")
spoken = run(f">/tmp/said; {U} xdotool key ctrl+alt+s; sleep 5; cat /tmp/said")
check("Ctrl+Alt+S announces the sound output", "ound output" in spoken, spoken)
# Stop the accessibility service, as a crash would.
rules = run(f"serrebios-session-guard --test && echo rules-ok; >/tmp/said; echo first $({PID}); pkill -KILL -u liveuser -f at-spi2/accessibility.conf; "
            f"for i in $(seq 40); do grep -q accessibility /tmp/said && break; sleep 1; done; sleep 10; cat /tmp/said; echo last $({PID})", 90)
pids = re.findall(r"(?:first|last) (\d+)", rules)
check("A stopped accessibility service comes back with the screen reader", "rules-ok" in rules and len(pids) == 2 and pids[0] != pids[1]
      and "accessibility service had stopped" in rules, run("pgrep -u liveuser -af 'a11y|at-spi|serrebios-session-guard' | cut -c1-100; "
                                                             "journalctl -b --no-pager -o short -t serrebios-session-guard | tail -5") + rules)
# A battery that this virtual machine does not have, on the bus where programs look for it.
battery = base64.b64encode(rb"""
from gi.repository import Gio, GLib
xml = '<node><interface name="org.freedesktop.UPower.Device">' + "".join(
    f'<property name="{name}" type="{kind}" access="read"/>' for name, kind in (("IsPresent", "b"), ("Percentage", "d"), ("State", "u"))) + "</interface></node>"
level = [50.0]
def get(_bus, _sender, _path, _interface, name):
    return {"IsPresent": GLib.Variant("b", True), "Percentage": GLib.Variant("d", level[0]), "State": GLib.Variant("u", 2)}[name]
def drop(value):
    level[0] = value
    bus.emit_signal(None, path, "org.freedesktop.DBus.Properties", "PropertiesChanged",
                    GLib.Variant("(sa{sv}as)", ("org.freedesktop.UPower.Device", {"Percentage": GLib.Variant("d", value)}, [])))
bus = Gio.bus_get_sync(Gio.BusType.SYSTEM)
path = "/org/freedesktop/UPower/devices/DisplayDevice"
bus.register_object(path, Gio.DBusNodeInfo.new_for_xml(xml).interfaces[0], None, get, None)
Gio.bus_own_name_on_connection(bus, "org.freedesktop.UPower", Gio.BusNameOwnerFlags.NONE, None, None)
for seconds, value in ((4, 10.0), (6, 9.0), (8, 3.0)):
    GLib.timeout_add_seconds(seconds, drop, value)
loop = GLib.MainLoop()
GLib.timeout_add_seconds(11, loop.quit)
loop.run()
""").decode()
low = run(f">/tmp/said; systemctl mask --now --runtime upower; echo {battery} | base64 -d | python3 -; systemctl unmask --runtime upower; "
          "systemctl start upower; cat /tmp/said", 60)
check("The battery level is spoken once at 10 and once at 3 percent", low.count("Battery 10 percent") == 1 and "Battery 9" not in low
      and low.count("Battery 3 percent") == 1, low)
# Dictation: a spoken sentence stands in for the microphone. The first press downloads the speech model.
recorder = base64.b64encode(rb"""#!/bin/sh
for file; do :; done
cp /tmp/fox.wav "$file"
trap exit INT TERM
while :; do sleep .1; done
""").decode()
run("espeak-ng -s 140 -w /tmp/raw.wav 'The quick brown fox jumps over the lazy dog.'; ffmpeg -loglevel error -y -i /tmp/raw.wav -ar 16000 -ac 1 /tmp/fox.wav; "
    f"chmod 644 /tmp/fox.wav; echo {recorder} | base64 -d >/tmp/pw-record; chmod 755 /tmp/pw-record; mount --bind /tmp/pw-record /usr/bin/pw-record; "
    f">/tmp/said; ({U} setsid pluma >/dev/null 2>&1 </dev/null &); sleep 6; {U} xdotool key alt+shift+d")
model = wait_for("cat /tmp/said", "Dictation is ready", 300)
typed = run(f"{U} xdotool key alt+shift+d sleep 6 key alt+shift+d; for i in $(seq 120); do grep -q Typed /tmp/said && break; sleep 1; done; cat /tmp/said; "
            f"{U} xdotool key ctrl+a key ctrl+c sleep 1; timeout 5 {U} xclip -selection clipboard -o", 180)
check("Alt+Shift+D types spoken words and reads them back", typed.lower().count("quick brown fox") >= 2, model + typed)
run("umount /usr/bin/pw-record /usr/bin/spd-say; pkill -u liveuser pluma")

# The login screen: drop live autologin and restart LightDM so slick-greeter shows.
run("pkill -f anaconda; sed -i 's/^autologin-user=.*/#autologin-user=/' /etc/lightdm/lightdm.conf; systemctl restart lightdm", 60)
out = wait_for("pgrep -a -u lightdm orca", "orca", 120)
check("Orca speaks at the login screen", "orca" in out, out + run("pgrep -a -u lightdm"))
since = len(cells_shown)
for _ in range(30):  # Orca needs a while to start. BRLTTY's own message, shown until then, has no button in it.
    run("DISPLAY=:0 XAUTHORITY=$(ls /run/lightdm/root/:0 /var/run/lightdm/root/:0 2>/dev/null | head -1) xdotool key Tab")
    if in_braille("button", since, 2):
        break
check("The login screen is on the braille display too", in_braille("button", since, 1), str(cells_shown[-5:]) + run("journalctl -b -u brltty --no-pager | tail"))

finish()
