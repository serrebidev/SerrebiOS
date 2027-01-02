#!/bin/sh
# Build the SerrebiOS MATE + Linda live ISO. Run as root on a Linux host with Docker:
#   sh build.sh            -> ISO in $WORK/out
# Stages: 1) Linda built with Nix and exported as a closure, 2) Fedora's own kiwi
# description for the MATE spin, plus this project's packages, files and hook,
# built by kiwi in a privileged Fedora container.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-/root/serrebios}
RELEASE=45
IMAGE_RELEASE=${IMAGE_RELEASE:-$(date +%Y%m%d)}
printf '%s\n' "$IMAGE_RELEASE" | grep -Eq '^[0-9]{8}([.][0-9]+)?$' || exit 2
mkdir -p "$WORK/keys" "$WORK/out" "$WORK/cache/kiwi"
started=$(date +%s)

echo "== Fedora kiwi descriptions (f$RELEASE)"
if [ -d "$WORK/kiwi-desc/.git" ]; then
	git -C "$WORK/kiwi-desc" fetch -q --depth 1 origin "f$RELEASE"
	git -C "$WORK/kiwi-desc" reset -q --hard FETCH_HEAD
	git -C "$WORK/kiwi-desc" clean -q -fdx
else
	git clone -q --depth 1 -b "f$RELEASE" https://forge.fedoraproject.org/releng/fedora-kiwi-descriptions.git "$WORK/kiwi-desc"
fi
DESC=$WORK/kiwi-desc

mkdir -p "$DESC/root/var/tmp"
echo "== Project files"
# Copy with fixed modes: files written on Windows carry no usable permissions or may have CRLF.
cp -r "$HERE/overlay/." "$DESC/root/"
find "$HERE/overlay" -type f | sed "s#^$HERE/overlay##" | while read -r f; do
	sed -i 's/\r$//' "$DESC/root$f"
	case "$f" in
	/usr/local/bin/* | /etc/X11/xinit/xinitrc.d/* | /etc/NetworkManager/dispatcher.d/*) chmod 755 "$DESC/root$f" ;;
	*) chmod 644 "$DESC/root$f" ;;
	esac
done
# Only this project's directories: a blanket chmod turned /var/tmp (made above for the
# Linda closure) into 755, and nothing but root could use it in the image.
find "$HERE/overlay" -type d | sed "s#^$HERE/overlay##" | while read -r d; do chmod 755 "$DESC/root$d"; done
chmod 1777 "$DESC/root/var/tmp"
# Only the image needs this, so it is not part of the overlay, which installed systems get too.
module=$DESC/root/usr/lib/dracut/modules.d/95serrebios-live-media
mkdir -p "$module"
sed 's/\r$//' "$HERE/kiwi/dracut-live-media/module-setup.sh" >"$module/module-setup.sh"
chmod 755 "$DESC/root/usr/lib" "$DESC/root/usr/lib/dracut" "$DESC/root/usr/lib/dracut/modules.d" "$module" "$module/module-setup.sh"
echo "== Evolution development RPMs"
evolution_rpms=$DESC/root/var/tmp/serrebios-evolution-rpms
mkdir -p "$evolution_rpms"
bash "$HERE/kiwi/cache-evolution.sh" "$WORK" "$evolution_rpms" "fedora:$RELEASE"
curl -fsSL -o "$WORK/keys/brave-core.asc" https://brave-browser-rpm-release.s3.brave.com/brave-core.asc
curl -fsSL -o "$WORK/keys/google-chrome.asc" https://dl.google.com/linux/linux_signing_key.pub
curl -fsSL -o "$WORK/keys/sound-blaster-ae9.asc" https://download.copr.fedorainfracloud.org/results/3xhelix/SbAe9-Drv/pubkey.gpg
curl -fsSL -o "$WORK/keys/keyd.asc" https://download.copr.fedorainfracloud.org/results/alternateved/keyd/pubkey.gpg
curl -fsSL -o "$WORK/keys/rhvoice.asc" https://axelek.pl/asael/rhvoice/rhvoice.asc

# Offer office and email clients through Browse. Exclude switch ASIC firmware and developer manuals.
sed -i '/<namedCollection name="libreoffice"\/>/d' "$DESC/components/desktops/mate.xml"
pkgs() { sed 's/\r$//' "$@" | grep -v -E '^(#|$)' | sed 's#.*#\t\t<package name="&"/>#'; }
{
	echo '<image>'
	echo '	<packages type="image" profiles="MATE_Compiz-Live">'
	pkgs "$HERE/packages-runtime.txt"
	# RPM Fusion's full FFmpeg replaces Fedora's ffmpeg-free family, and its freeworld
	# Mesa video and Vulkan drivers replace Fedora's.
	for p in ffmpeg-free libavcodec-free libavdevice-free libavfilter-free libavformat-free \
		libavutil-free libswresample-free libswscale-free mesa-va-drivers mesa-vulkan-drivers; do
		printf '\t\t<ignore name="%s"/>\n' "$p"
	done
	# Marco handles workspace shortcuts. The stock Fedora backgrounds take part
	# in the solve and are swapped out afterwards: mate-desktop hard-requires
	# f40-backgrounds-mate and lightdm-gtk hard-requires desktop-backgrounds-compat,
	# and the SerrebiOS repository is not one of the solver's repositories, so the
	# stub cannot satisfy the solve. config-hook installs serrebios-backgrounds,
	# which provides all four names and conflicts with the real packages, so dnf
	# removes the wallpaper payloads and keeps lightdm and mate-desktop.
	for p in compiz compiz-manager compiz-plugins-experimental compiz-plugins-extra compiz-plugins-main \
		emerald emerald-themes fusion-icon ccsm simple-ccsm compizconfig-python libcompizconfig compiz-bcop \
		mate-backgrounds f38-backgrounds-base f38-backgrounds-mate f38-backgrounds-extras-base \
		f38-backgrounds-extras-mate caja-wallpaper transmission-gtk transmission-common parole \
		dnfdragora dnfdragora-updater thunderbird libreoffice-core nodejs22-docs python3-boto3 \
		mlxsw_spectrum-firmware mrvlprestera-firmware \
		blivet-gui gucharmap dconf-editor setroubleshoot setroubleshoot-plugins \
		abrt-gui abrt-desktop alsa-tools eom gnome-user-docs \
		breeze-icon-theme bluecurve-icon-theme; do
		printf '\t\t<ignore name="%s"/>\n' "$p"
	done
	echo '	</packages>'
	echo '</image>'
} >"$DESC/teams/serrebios.xml"
sed 's/\r$//' "$HERE/kiwi/repositories.xml" >"$DESC/repositories/serrebios.xml"
sed -i 's#\(\t<include from="this://./teams/mate.xml"/>\)#\1\n\t<include from="this://./teams/serrebios.xml"/>#' "$DESC/Fedora.kiwi"
sed -i 's#\(\t<include from="this://./repositories/core.xml"/>\)#\1\n\t<include from="this://./repositories/serrebios.xml"/>#' "$DESC/Fedora.kiwi"
grep -c serrebios "$DESC/Fedora.kiwi" | grep -qx 2
# KIWI derives the ISO label, application ID and bundle names from this field.
sed -i '/^<image /s/name="Fedora"/name="SerrebiOS"/' "$DESC/Fedora.kiwi"
grep -q '^<image .*name="SerrebiOS"' "$DESC/Fedora.kiwi"
sed -i 's/${title}/SerrebiOS/g; s/--class fedora/--class serrebios/g' "$DESC/grub-x86.cfg.iso-template"
sed 's/\r$//' "$HERE/kiwi/branding.sh" >"$DESC/root/var/tmp/serrebios-branding.sh"
# Boot "Start SerrebiOS" by default, not "Test this media": the test reads the whole stick for
# minutes with no sound, which without sight is a PC that does not boot.
# GRUB rejects function definitions nested inside an if. Run the video commands in place.
sed -i 's/^set default="1"$/set default="0"/; /^\s*function load_video {$/,/^\s*}$/ { /function load_video/d; /^\s*}$/d; }; /^load_video$/d' "$DESC/grub-x86.cfg.iso-template"
grep -qx 'set default="0"' "$DESC/grub-x86.cfg.iso-template"
# Fedora packs the live system in 1 MB LZMA blocks: reading one small file unpacks up to 1 MB,
# and Linda is over a thousand small files, so a virtual machine took minutes to start speaking.
# Zstd in 128 KB blocks reads them about ten times faster. Keep parallel packing enabled to avoid single-threaded deduplication.
live=$DESC/components/liveinstall.xml
sed -i 's/erofscompression="lzma,level=6"/erofscompression="zstd,level=9"/; s/-Efragments -C 1048576"/-Efragments -C 131072"/' "$live"
grep -q 'erofscompression="zstd,level=9"' "$live"
grep -q -- '-Efragments -C 131072"' "$live"
# kiwi 11.1.31 dropped this option, which Fedora's script still passes.
sed -i 's/ --color-output//' "$DESC/kiwi-build"
# Hook into Fedora's config.sh just before its final "exit 0".
last=$(grep -n '^exit 0$' "$DESC/config.sh" | tail -1 | cut -d: -f1)
sed -i "$((last - 1))r /dev/stdin" "$DESC/config.sh" <<EOF
$(sed 's/\r$//' "$HERE/kiwi/config-hook.sh")
EOF
tail -3 "$DESC/config.sh" | grep -q '^exit 0$'

echo "== kiwi after $(($(date +%s) - started)) seconds"
docker run --rm --privileged -e IMAGE_RELEASE="$IMAGE_RELEASE" -v /dev:/dev -v "$WORK:/work:z" \
	-v "$WORK/cache/kiwi:/var/cache/kiwi:z" fedora:$RELEASE bash -c '
set -euo pipefail
dnf -q -y install kiwi-cli kiwi-systemdeps distribution-gpg-keys >/dev/null
cd /work/kiwi-desc
# KIWI creates these as root, even when the host script runs as a Docker user.
rm -rf /work/out /work/out-build
./kiwi-build --kiwi-file=Fedora.kiwi --image-type=iso --image-profile=MATE_Compiz-Live \
	--kiwi-bundle-format="SerrebiOS-%v.%I.%A" --image-release="$IMAGE_RELEASE" --output-dir=/work/out
test -s "$(find /work/out -name "*.iso" -print -quit)"
rm -rf /work/out-build
'
test -s "$(find "$WORK/out" -name '*.iso' -print -quit)"
# The container wrote these as root; remove them as root too, or the build fails at the last step.
docker run --rm -v "$WORK:/work:z" fedora:$RELEASE rm -rf /work/kiwi-desc/root/var/tmp/serrebios-evolution-rpms
ls -la "$WORK/out"
echo "== Build completed in $(($(date +%s) - started)) seconds"
