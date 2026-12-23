#!/usr/bin/python3
"""Start the ISO, unchanged, from every kind of USB stick people make, and listen for speech.

test-vm.py replaces the boot menu and starts one raw UEFI stick. That is how images shipped that
stayed on the boot splash when the stick was made with Ventoy. Here nothing in the ISO is changed:
its own menu, its own splash, BIOS and UEFI. A stick passes once the sound card gets speech.

Run on a Linux host with KVM and Docker, about four minutes:  python3 test-media.py /path/to.iso
With --wide it starts raw sticks on many kinds of computer instead: old and AMD processors, other graphics
cards, no network, little memory, a slow USB port, a DVD, a USB sound card.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

ISO = os.path.abspath(sys.argv[1])
WIDE = "--wide" in sys.argv
WORK = tempfile.mkdtemp(prefix="serrebios-media-", dir="/var/tmp")
OVMF = "/usr/share/edk2/ovmf"
OLD, NEW = "1.1.17", "1.1.19"  # OLD: the last Ventoy that does not know where dracut 111 keeps its hooks

# Runs in a container, which has the tools and may use loop devices.
MAKE_STICKS = r"""
set -eu
dnf5 -qy install ntfs-3g ntfsprogs xorriso exfatprogs parted dosfstools curl tar gzip xz util-linux procps-ng hexdump which >/dev/null 2>&1
cd /work
for v in OLD NEW; do
	curl -fsSL -O https://github.com/ventoy/Ventoy/releases/download/v$v/ventoy-$v-linux.tar.gz
	curl -fsSL https://github.com/ventoy/Ventoy/releases/download/v$v/sha256.txt | grep "ventoy-$v-linux.tar.gz" | sha256sum -c -
	tar xf ventoy-$v-linux.tar.gz
done
megabytes=$(($(stat -c %s /image.iso) / 1048576))
for v in OLD NEW; do
	truncate -s $((megabytes + 600))M ventoy-$v.img
	loop=$(losetup -P -f --show ventoy-$v.img)
	(cd ventoy-$v && yes | bash Ventoy2Disk.sh -I $loop >/dev/null 2>&1) || true
	partprobe $loop || true; sleep 1
	mount -t exfat ${loop}p1 /mnt
	cp /image.iso /mnt/SerrebiOS.iso
	mkdir -p /mnt/ventoy
	echo '{"control":[{"VTOY_MENU_TIMEOUT":"3"},{"VTOY_SECONDARY_TIMEOUT":"2"}]}' >/mnt/ventoy/ventoy.json
	umount /mnt; losetup -d $loop
done
# Rufus's ISO mode: the ISO's files on NTFS, under the ISO's label.
label=$(xorriso -indev /image.iso -pvd_info 2>/dev/null | sed -n 's/^Volume Id *: //p')
truncate -s $((megabytes + 400))M ntfs.img
mkntfs -q -F -Q -L "$label" ntfs.img 2>/dev/null
ntfs-3g ntfs.img /mnt
xorriso -osirrox on -indev /image.iso -extract / /mnt >/dev/null 2>&1 || true
cp /mnt/boot/x86_64/loader/linux /mnt/boot/x86_64/loader/initrd /work/
grep -m1 -oE 'root=live.*' /mnt/boot/grub2/grub.cfg >/work/options
cmp <(stat -c %s /mnt/LiveOS/squashfs.img) <(xorriso -indev /image.iso -lsl /LiveOS/squashfs.img 2>/dev/null | awk '{print $5}')
umount /mnt
chown -R OWNER /work
"""


def boot(name: str, disk: str, uefi: bool, kernel: bool = False, limit: int = 150, *, cpu: str = "host",
         memory: int = 3500, cores: int = 2, graphics: tuple = ("-vga", "std"), network: str = "user",
         port: str = "xhci", sound: str = "hda") -> bool:
    """Start a stick and wait until about eight seconds of sound have been played."""
    folder = f"{WORK}/{name.replace(' ', '-')}"
    os.mkdir(folder)
    wav = f"{folder}/audio.wav"
    command = [
        "qemu-system-x86_64", "-enable-kvm", "-cpu", cpu, "-m", str(memory), "-smp", str(cores), "-machine", "q35",
        "-display", "none", *graphics, "-snapshot", "-nic", network, "-qmp", f"unix:{folder}/qmp,server=on,wait=off",
        "-audiodev", f"wav,id=snd,path={wav}", "-device", "qemu-xhci"]
    command += {"hda": ["-device", "intel-hda", "-device", "hda-duplex,audiodev=snd"],
                "usb": ["-device", "usb-audio,audiodev=snd"]}[sound]
    first = "" if kernel else ",bootindex=0"
    if port == "dvd":
        command += ["-drive", f"if=none,id=usb,media=cdrom,format=raw,readonly=on,file={disk}",
                    "-device", "ide-cd,drive=usb" + first]
    else:
        # 25 MB/s is a USB 2 port with an ordinary stick.
        slow = ",throttling.bps-read=25000000" if port == "usb2" else ""
        command += ["-drive", f"if=none,id=usb,format=raw,file={disk}{slow}", "-device", "usb-storage,drive=usb,removable=on" + first]
    if uefi:
        shutil.copy(f"{OVMF}/OVMF_VARS.fd", f"{folder}/vars.fd")
        command += ["-drive", f"if=pflash,format=raw,readonly=on,file={OVMF}/OVMF_CODE.fd",
                    "-drive", f"if=pflash,format=raw,file={folder}/vars.fd"]
    if kernel:
        # Rufus brings its own GRUB, which can read NTFS. Everything after GRUB is the image's.
        command += ["-kernel", f"{WORK}/linux", "-initrd", f"{WORK}/initrd",
                    "-append", "quiet rhgb " + open(f"{WORK}/options").read().strip()]
    started = time.time()
    with open(f"{folder}/qemu.log", "w") as log:
        vm = subprocess.Popen(command, stdout=log, stderr=log)
    try:
        while time.time() - started < limit and vm.poll() is None:
            if os.path.exists(wav) and os.path.getsize(wav) > 1_500_000:
                print(f"PASS {name}: speaks after {time.time() - started:.0f} seconds", flush=True)
                return True
            time.sleep(1)
        picture = f"{WORK}/{name.replace(' ', '-')}.png"
        if vm.poll() is None:
            with socket.socket(socket.AF_UNIX) as qmp:
                qmp.connect(f"{folder}/qmp")
                for request in ({"execute": "qmp_capabilities"},
                                {"execute": "screendump", "arguments": {"filename": picture, "format": "png"}}):
                    qmp.sendall(json.dumps(request).encode() + b"\n")
                    time.sleep(2)
        print(f"FAIL {name}: no speech after {limit} seconds, screen in {picture}, log in {folder}/qemu.log", flush=True)
        return False
    finally:
        vm.kill()
        vm.wait()


if WIDE:
    checks = [
        lambda: boot("Intel processor of 2008 on BIOS", ISO, False, limit=240, cpu="Penryn"),
        lambda: boot("Intel processor of 2013 on UEFI", ISO, True, limit=240, cpu="Haswell-noTSX"),
        lambda: boot("AMD processor on UEFI", ISO, True, limit=240, cpu="EPYC"),
        lambda: boot("no network on UEFI", ISO, True, limit=240, network="none"),
        lambda: boot("graphics without a driver on UEFI", ISO, True, limit=240, graphics=("-vga", "none", "-device", "ramfb")),
        lambda: boot("virtio graphics on UEFI", ISO, True, limit=240, graphics=("-vga", "virtio")),
        lambda: boot("old VGA graphics on BIOS", ISO, False, limit=240, graphics=("-vga", "cirrus")),
        lambda: boot("2 GB of memory on BIOS", ISO, False, limit=240, memory=2048),
        lambda: boot("one processor core on UEFI", ISO, True, limit=300, cores=1),
        lambda: boot("slow USB port on UEFI", ISO, True, limit=300, port="usb2"),
        lambda: boot("DVD on BIOS", ISO, False, limit=240, port="dvd"),
        lambda: boot("USB sound card on UEFI", ISO, True, limit=240, sound="usb"),
    ]
else:
    subprocess.run(["docker", "run", "--rm", "-i", "--privileged", "--security-opt", "label=disable", "-v", "/dev:/dev",
                    "-v", f"{WORK}:/work", "-v", f"{ISO}:/image.iso:ro", "fedora:45", "bash", "-s"],
                   input=MAKE_STICKS.replace("OLD", OLD).replace("NEW", NEW).replace("OWNER", f"{os.getuid()}:{os.getgid()}"), text=True, check=True)
    sticks = [
        ("raw stick on UEFI", ISO, True),
        ("raw stick on BIOS", ISO, False),
        (f"Ventoy {OLD} on UEFI", f"{WORK}/ventoy-{OLD}.img", True),
        (f"Ventoy {OLD} on BIOS", f"{WORK}/ventoy-{OLD}.img", False),
        (f"Ventoy {NEW} on UEFI", f"{WORK}/ventoy-{NEW}.img", True),
        ("NTFS stick", f"{WORK}/ntfs.img", False, True),
    ]
    checks = [lambda stick=stick: boot(*stick) for stick in sticks]
with ThreadPoolExecutor(3) as pool:  # three at a time fit in 16 GB of memory
    results = list(pool.map(lambda check: check(), checks))
print(f"{sum(results)}/{len(results)} passed")
if all(results):
    shutil.rmtree(WORK)
sys.exit(not all(results))
