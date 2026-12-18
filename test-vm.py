#!/usr/bin/python3
"""Boot the ISO in QEMU/KVM and check, from a root shell on the serial port, that Linda
speaks in the live session and in the installer, the accessibility switches reached the
session, and the login screen starts Orca.

Run as root on a Linux host with KVM:  python3 test-vm.py /path/to.iso
"""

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
WORK = tempfile.mkdtemp(prefix="serrebios-vm-")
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

qemu = subprocess.Popen([
    "qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-m", "4096", "-smp", "4", "-machine", "q35,smm=on",
    "-global", "driver=cfi.pflash01,property=secure,value=on", "-global", "ICH9-LPC.disable_s3=1",
    "-drive", "if=pflash,format=raw,unit=0,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.secboot.fd",
    "-drive", f"if=pflash,format=raw,unit=1,file={WORK}/vars.fd",
    "-drive", f"if=none,id=usb,format=qcow2,file={WORK}/usb.qcow2",
    "-device", "qemu-xhci", "-device", "usb-storage,drive=usb,removable=on",
    "-display", "none", "-vga", "virtio",
    # The sound card plays into a WAV file, so the test hears what the session plays.
    "-audiodev", f"wav,id=snd,path={WORK}/audio.wav", "-device", "intel-hda", "-device", "hda-output,audiodev=snd",
    "-serial", f"file:{WORK}/console.log",
    "-serial", f"unix:{SOCK},server=on,wait=off",
])
time.sleep(3)
s = socket.socket(socket.AF_UNIX)
s.connect(SOCK)
s.settimeout(1)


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


print("waiting for the debug shell")
wait_for("echo shell-ready", "shell-ready", 300)
run("stty -echo; export TERM=dumb SYSTEMD_PAGER= PAGER=cat")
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
trim = run("rpm -q marco mate-desktop vlc >/dev/null && test -x /usr/local/bin/serrebitorrent && "
           "! rpm -q --quiet compiz && ! rpm -q --quiet parole && ! rpm -q --quiet transmission-gtk && echo trim-ok")
check("Marco, VLC and SerrebiTorrent kept without duplicate apps", "trim-ok" in trim, trim)
slim = run("rpm -q pluma evolution evolution-ews seadrive-gui seadrive-daemon dropbox onedrive python3-caja && "
           "test -x /usr/local/bin/serrebios-cloud && "
           "test -f /usr/share/caja-python/extensions/serrebios_cloud.py && "
           "test ! -d /var/cache/fauxdacious-src && test ! -d /var/cache/openevv-src && "
           "! rpm -q --quiet libreoffice-core && ! rpm -q --quiet thunderbird && echo slim-ok")
check("Pluma, Evolution and cloud clients installed without office suite or build caches", "slim-ok" in slim, slim)
cloud = run(f"{U} systemctl --user is-enabled onedrive.service; "
            "pgrep -u liveuser -ax 'onedrive|dropbox|seadrive-gui|seadrive' || echo idle")
check("Cloud clients wait for user setup", "disabled" in cloud and "idle" in cloud, cloud)

# Restart Linda with speech logging, then open the installer.
run("pkill -u liveuser -f nix/store.*bin/linda; sleep 3")
run(f"({U} setsid /usr/local/bin/linda --debug-logging >/dev/null 2>&1 < /dev/null &)")
LOG = "/home/liveuser/.local/state/linda/nvda.log"
out = wait_for(f"grep -c -i 'speak' {LOG}", r"(?m)^[1-9]", 120)
check("Linda speaks after restart", bool(re.search(r"^[1-9]", out.strip(), re.M)), run(f"tail -30 {LOG}"))
voice = run(f"grep 'Loaded synthDriver' {LOG} | tail -1")
check("Linda loads ReLoq C by default", "Loaded synthDriver reloqC" in voice, voice)
volume = run(f"{U} wpctl get-volume @DEFAULT_AUDIO_SINK@")
check("Fresh audio output starts at 70 percent", "Volume: 0.70" in volume and "MUTED" not in volume, volume)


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
                                                                    ("Hibernate", "Hybrid sleep", "Log out", "Restart", "Shut down"))
check("Linda reads the Power menu", all(word in spoken for word in ("Sleep", "Hibernate", "Hybrid sleep", "Log out", "Restart", "Shut down")), spoken)
run(f"{U} xdotool key Escape sleep 1 key shift+Tab sleep 1 key Return")
folder = wait_for(active, "Downloads", 15)
check("Enter opens the Downloads folder", "Downloads" in folder, folder)
run(f"{U} xdotool key alt+F4; sleep 1")
# No radio here, so this covers the launcher entry and the message without an adapter.
run(f"{U} xdotool key Super_L")
wait_for(active, "Applications", 12)
run(f"{U} xdotool type --delay 80 wifi")
spoken = hear("Return", "Wi-Fi adapter", 15)
check("App search opens WiFi Settings and Linda reads its status", "WiFi Settings" in spoken and "No Wi-Fi adapter found" in spoken, spoken)
run(f"{U} xdotool key alt+F4; sleep 1")

# Keep the speech test independent of mirrors and today's available updates.
settings = run(f"{U} flatpak override --system --show; rpm -q xdg-desktop-portal-gtk at-spi2-core")
check("Flatpak accessibility for Linda and Orca", all(value in settings for value in (
    "GTK_A11Y=atspi", "ACCESSIBILITY_ENABLED=1", "QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1",
    "unset-environment=NO_AT_BRIDGE", "xdg-desktop-portal-gtk-", "at-spi2-core-")), settings)
store = run("rpm -q dnfdragora dnfdragora-updater; "
            "grep '^Name=' /usr/local/share/applications/serrebios-{store,updates}.desktop")
check("App Store and Software Updates replace Dragora", store.count("not installed") == 2
      and "Name=App Store" in store and "Name=Software Updates" in store, store)
run("mkdir -p /tmp/store-test; printf '%s\\n' '#!/bin/sh' "
    "'echo \"apricot.x86_64|1|Fruit browser\"' 'echo \"plum.noarch|2|Fruit editor\"' "
    "'echo \"speech-dispatcher.x86_64|3|Speech service\"' "
    ">/tmp/store-test/dnf5; printf '%b\\n' '#!/bin/sh' "
    "'if [ \"$1\" = list ]; then echo \"org.example.Fruit\\tx86_64\\tstable\\tFruit reader\\t1\"; exit; fi' "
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

ntfs = run("rpm -q ntfs-3g ntfsprogs; ls /etc/polkit-1/rules.d/")
check("NTFS support present", "ntfs-3g-" in ntfs and "50-mount-internal-drives.rules" in ntfs, ntfs)
drv = run("KV=$(uname -r); find /usr/lib/modules/$KV -name 'nvidia.ko*' | head -1; "
          "modinfo -p snd_hda_intel | grep -o '^patch:'; grep -h PATCH_LOADER /usr/lib/modules/$KV/config; "
          "ls /usr/lib/firmware/serrebios-hda.fw; rpm -q alsa-firmware akmod-nvidia xorg-x11-drv-nvidia >/dev/null && echo pkgs-ok; "
          "systemctl is-active gpu-fallback-nouveau; systemctl is-enabled live-sound-report.timer akmods")
check("all drivers present", all(x in drv for x in ("nvidia.ko", "patch:", "PATCH_LOADER=y", "hda.fw", "pkgs-ok")), drv)
check("Driver services enabled and automatic NTFS reports disabled", "disabled" in drv and drv.count("enabled") == 1 and "\nactive" in drv, drv)
bl = run("grep -c nouveau /etc/kernel/cmdline; ls /etc/modprobe.d/")
check("nouveau left to the fallback", bl.strip().startswith("0") and "serrebios-nvidia.conf" in bl, bl)
hdmi = run(f"{U} wpctl status | grep -i -c hdmi; ls /etc/wireplumber/wireplumber.conf.d/")
check("HDMI-last rule installed", "hdmi-last" in hdmi, hdmi)
evv = run(f"{U} spd-say -O; ls /usr/local/share/openevv/ /opt/audiogame-manager/audiogame-manager.sh; command -v audiogame-manager yad winetricks")
check("OpenEVV and audiogame-manager present", all(x in evv for x in ("\nopenevv", "Setup.exe", "manager.sh", "bin/yad", "bin/winetricks")), evv)
rq = run(f"{U} spd-say -o reloq -w 'ReLoq speech test' && "
         f"{U} test -r /home/liveuser/.config/linda/addons/reloqC/synthDrivers/reloqC/libreloq_eci.so && echo reloq-ok")
check("ReLoq C available to Speech Dispatcher and Linda", "\nreloq" in evv and "reloq-ok" in rq, evv + rq)
timers = run("for t in linda-update fauxdacious-update openevv-update serrebi-apps-update dnf5-automatic "
             "source-app-update@fenrir source-app-update@fastroute; do echo $t $(systemctl is-enabled $t.timer); done")
check("update timers enabled", timers.count(" enabled") == 7, timers)
sock = run("systemctl is-active nix-daemon.socket && test -S /nix/var/nix/daemon-socket/socket && echo nix-ok")
check("Nix daemon socket available", "nix-ok" in sock, sock)

# Exercise menu entries as liveuser, including Fenrir's terminal-only mode.
for app in ("teamtalk", "fastedit", "fastsmrw", "fastplay", "fastroute", "fenrir"):
    run(f"{U} gio launch /usr/local/share/applications/{app}.desktop >/tmp/{app}.log 2>&1; sleep 5")
    # The process name can come from either the symlink or the underlying binary.
    launch = run(f'for p in /proc/[0-9]*/exe; do case "$(readlink "$p")" in /opt/{app}/*) '
                 'echo "started $(readlink "$p")"; pid=${p#/proc/}; kill "${pid%/exe}";; esac; done')
    check(f"{app} launches", f"started /opt/{app}/" in launch, launch + run(f"tail -8 /tmp/{app}.log"))

# The login screen: drop live autologin and restart LightDM so slick-greeter shows.
run("pkill -f anaconda; sed -i 's/^autologin-user=.*/#autologin-user=/' /etc/lightdm/lightdm.conf; systemctl restart lightdm", 60)
out = wait_for("pgrep -a -u lightdm orca", "orca", 120)
check("Orca speaks at the login screen", "orca" in out, out + run("pgrep -a -u lightdm"))

print(f"{sum(results)}/{len(results)} passed")
if not all(results):  # keep the VM for a look: vmsh.py SOCKET 'command'
    s.close()
    print(f"VM left running, shell: {SOCK}")
    sys.exit(1)
qemu.kill()
subprocess.run(["umount", MNT])
sys.exit(0 if all(results) else 1)
