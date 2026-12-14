#!/bin/sh
# Start test-vm.py detached against the newest ISO; results go to /root/serrebios/vm-test.log.
HERE=$(cd "$(dirname "$0")" && pwd)
pkill -f test-vm.py; pkill qemu-system; sleep 2
for d in /tmp/serrebios-vm-*; do
	[ -d "$d" ] || continue
	umount "$d/iso" 2>/dev/null
	mountpoint -q "$d/iso" || rm -rf "$d"  # never walk into a still-mounted ISO
done
sed -i 's/\r$//' "$HERE/test-vm.py" "$HERE/vmsh.py"
iso=$(ls -t /root/serrebios/out/*.iso | head -1)
setsid nohup python3 -u "$HERE/test-vm.py" "$iso" >/root/serrebios/vm-test.log 2>&1 </dev/null &
sleep 5
cat /root/serrebios/vm-test.log
