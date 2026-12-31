#!/bin/bash
# Check serrebios-usb-sleep with pretend USB disks: bash test-usb-sleep.sh
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
echo "root=UUID=1" >"$work/cmdline"
# new NAME REMOVABLE SIZE INTERFACES
new() {
    local usb=$work/devices/usb1/$1 scsi=$work/devices/usb1/$1/1:1.0/host0/target/0:0:0:0
    mkdir -p "$usb/power" "$scsi/power" "$work/block/$1"
    echo 1234 >"$usb/idVendor"; echo " $4" >"$usb/bNumInterfaces"; echo on >"$usb/power/control"
    echo on >"$scsi/power/control"; echo -1 >"$scsi/power/autosuspend_delay_ms"
    ln -s "$scsi" "$work/block/$1/device"
    echo "$2" >"$work/block/$1/removable"; echo "$3" >"$work/block/$1/size"; echo -1 >"$work/block/$1/events_poll_msecs"
}
run() { SYS=$work CMDLINE=$work/cmdline bash "$(dirname "$0")/overlay/usr/local/bin/serrebios-usb-sleep" "$1"; }
is() { # NAME USB-CONTROL DELAY POLL
    local got
    got="$(cat "$work/devices/usb1/$1/power/control" "$work/block/$1/device/power/autosuspend_delay_ms" "$work/block/$1/events_poll_msecs" | paste -sd' ')"
    [[ $got == "$2 $3 $4" ]] || { echo "$1 is $got, not $2 $3 $4" >&2; exit 1; }
}
new teststick 1 1000 1; run teststick; is teststick auto 30000 120000
new testdisk 0 1000 1; run testdisk; is testdisk auto 300000 -1
new testreader 1 0 1; run testreader; is testreader on -1 -1
echo 1000 >"$work/block/testreader/size"; run testreader; is testreader auto 30000 120000 # A card went in,
echo 0 >"$work/block/testreader/size"; run testreader; is testreader auto 30000 -1 # and came out.
new testphone 1 1000 3; run testphone; is testphone on -1 -1
echo "root=live:CDLABEL=x rd.live.image quiet" >"$work/cmdline"
new testlive 1 1000 1; run testlive; is testlive on -1 -1
echo "serrebios-usb-sleep: all checks passed"
