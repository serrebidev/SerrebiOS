#!/bin/sh
# Run serrebi-apps-update twice in a plain Fedora 45 container: a fresh install, then a no-op.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
# Relabel only a disposable copy for SELinux, leaving the checkout untouched.
inputs=$(mktemp -d)
trap 'rm -rf "$inputs"' EXIT
cp -r "$HERE/overlay" "$HERE/packages-runtime.txt" "$inputs/"
docker run --rm -v "$inputs:/proj:ro,Z" fedora:45 bash -c '
set -euo pipefail
dnf -q -y install minisign python3 >/dev/null
install -m755 /proj/overlay/usr/local/bin/{serrebi-apps-update,teamtalk} /usr/local/bin/
serrebi-apps-update
test -x /opt/fastgh/FastGH
grep -q "^Name=FastGH$" /usr/local/share/applications/fastgh.desktop
echo "--- second run"
serrebi-apps-update
ls -la /usr/local/bin /usr/local/share/applications
cat /usr/local/share/applications/blindrss.desktop
for l in /usr/local/bin/*; do test -x "$(readlink -f "$l")" && echo "ok $l"; done
du -sh /opt/*
'
