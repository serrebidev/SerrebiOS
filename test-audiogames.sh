#!/bin/bash
# OpenEVV and audiogame-manager in a plain Fedora 45 container: install the
# packaged OpenEVV, let audiogame-manager make its Wine prefix, then speak
# with OpenEVV from a 32-bit SAPI program.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
# Relabel only a disposable copy for SELinux, leaving the checkout untouched.
inputs=$(mktemp -d)
trap 'rm -rf "$inputs"' EXIT
cp -r "$HERE/overlay" "$HERE/packages-runtime.txt" "$inputs/"
docker run --rm -v "$inputs:/proj:ro,Z" fedora:45 bash -c '
set -euo pipefail
sed -n "/^# audiogame-manager/,/^speech-dispatcher-utils/p" /proj/packages-runtime.txt | tr -d "\r" | grep -v "^#" |
	xargs dnf -q -y install wine speech-dispatcher git python3 file procps-ng iproute xorg-x11-server-Xvfb >/dev/null 2>&1
install -m644 /proj/overlay/etc/yum.repos.d/serrebios.repo /etc/yum.repos.d/
install -m644 /proj/overlay/etc/pki/rpm-gpg/RPM-GPG-KEY-SerrebiOS /etc/pki/rpm-gpg/
dnf -q -y install serrebios-openevv
test -x /usr/lib64/speech-dispatcher-modules/sd_openevv
test -s /usr/local/share/openevv/OpenEVV-SAPI5-Setup.exe
cp -r /proj/overlay/usr/local/bin/{openevv-wine-setup,audiogame-manager} /usr/local/bin/
cp /proj/overlay/etc/speech-dispatcher/clients/openevv.conf /etc/speech-dispatcher/clients/
sed -i "s/\r\$//" /usr/local/bin/*; chmod 755 /usr/local/bin/*
git clone -q --depth 1 https://git.stormux.org/storm/audiogame-manager /opt/audiogame-manager
useradd -m u
cat >/tmp/t.vbs <<"V"
Set v = CreateObject("SAPI.SpVoice")
WScript.Echo "default " & v.Voice.GetDescription()
Set f = CreateObject("SAPI.SpFileStream")
f.Open "c:\out.wav", 3, False
Set v.AudioOutputStream = f
v.Speak "Hello from open E V V"
f.Close
V
cat >/tmp/t.sh <<"T"
export DISPLAY=:9 WINEDEBUG=-all USER=u XDG_RUNTIME_DIR=/tmp/rt; mkdir -m700 /tmp/rt; cd
Xvfb :9 >/dev/null 2>&1 &
(while sleep 2; do pkill -f "title=Audiogame Manager News" || :; done) &  # nobody is here to answer "news is available"
yad=$!
spd-say -O
audiogame-manager -c | grep -v "is installed"
export WINEPREFIX=$HOME/.local/wine64
wine "c:\\windows\\syswow64\\cscript.exe" //nologo "z:\\tmp\\t.vbs" | tee /tmp/out.txt
grep -q "default OpenEVV US English" /tmp/out.txt
grep -A1 "^\[Voice.enus.1\]" "$WINEPREFIX/drive_c/users/u/AppData/Roaming/OpenEVV/settings.ini" | grep "Volume=100"
sox "$WINEPREFIX/drive_c/out.wav" -n stat 2>&1 | awk "/Maximum amp/ { print; heard = (\$3 > 0.05) } END { exit !heard }"
kill $yad
T
runuser -u u -- timeout 900 bash -e /tmp/t.sh && echo AUDIOGAMES-OK
' 2>&1 | grep --line-buffered -v MESA
