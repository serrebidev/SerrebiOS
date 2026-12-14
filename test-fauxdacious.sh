#!/bin/sh
# Try the Fauxdacious build in a plain Fedora 45 container with RPM Fusion.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
docker rm -f faux-test >/dev/null 2>&1 || true
docker run -d --name faux-test -v "$HERE:/proj:ro" fedora:45 bash -c '
set -euo pipefail
dnf -q -y install \
  https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-45.noarch.rpm \
  https://mirrors.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-45.noarch.rpm
dnf -q -y swap ffmpeg-free ffmpeg --allowerasing || true
grep -v "^#" /proj/packages-fauxdacious-build.txt | xargs dnf -y install --setopt=install_weak_deps=False 2>&1 | tail -3
install -m755 /proj/overlay/usr/local/bin/fauxdacious-update /usr/local/bin/
cp /proj/overlay/etc/ld.so.conf.d/fauxdacious.conf /etc/ld.so.conf.d/
fauxdacious-update
ls /opt/fauxdacious/bin
ls /opt/fauxdacious/lib*/fauxdacious/*/ | head -80
echo FAUX-DONE
'
