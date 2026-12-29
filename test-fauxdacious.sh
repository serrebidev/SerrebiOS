#!/bin/sh
# Check the packaged Fauxdacious in a plain Fedora 45 container: the
# serrebios-fauxdacious RPM from SerrebiOS-Repo-DNF, not a source build.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
# Relabel only a disposable copy for SELinux, leaving the checkout untouched.
inputs=$(mktemp -d)
trap 'rm -rf "$inputs"' EXIT
cp -r "$HERE/overlay" "$HERE/packages-runtime.txt" "$inputs/"
docker run --rm -v "$inputs:/proj:ro,Z" fedora:45 bash -c '
set -euo pipefail
dnf -q -y install https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-45.noarch.rpm >/dev/null
install -m644 /proj/overlay/etc/yum.repos.d/serrebios.repo /etc/yum.repos.d/
install -m644 /proj/overlay/etc/pki/rpm-gpg/RPM-GPG-KEY-SerrebiOS /etc/pki/rpm-gpg/
install -m644 /proj/overlay/etc/ld.so.conf.d/fauxdacious.conf /etc/ld.so.conf.d/
dnf -q -y install serrebios-fauxdacious
ldconfig
test -x /opt/fauxdacious/bin/fauxdacious
test -x /usr/local/bin/fauxdacious
ls /opt/fauxdacious/lib*/fauxdacious/*/ | head -80
echo FAUX-DONE
'
