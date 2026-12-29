#!/bin/bash
# Simulate an automatic update while the desktop is starting.
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$(dirname "$0")"
sed -e "s|/var/lib/serrebios|$work|g" -e "s|/home/|$work/home/|g" \
    -e "s|/run/user|$work/run|g" -e 's/-S /-f /g' overlay/usr/local/bin/serrebios-update-notified >"$work/check"
cd "$work"
export PATH="$work:$PATH"
printf '#!/bin/sh\ncat history\n' >dnf5
printf '#!/bin/sh\necho "1 1000 %s seat0"\n' "$(id -un)" >loginctl
printf '#!/bin/sh\ntest -f ready && echo sent >>messages\n' >runuser
chmod +x dnf5 loginctl runuser
echo '[{"id":5,"command_line":"dnf5 automatic --timer","status":"Ok","end_time":12345}]' >history
sh check
test ! -e last-update-notified
mkdir -p "run/$(id -u)"
touch "run/$(id -u)/bus"
sh check
test ! -e last-update-notified
touch ready
sh check
sh check
test "$(cat last-update-notified)" = 5
test "$(cat messages)" = sent
