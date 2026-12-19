#======================================
# SerrebiOS: Linda, Wine, Fauxdacious, the serrebi apps, automatic updates
#--------------------------------------
if [[ "$kiwi_profiles" == *"MATE"* ]]; then
	set -euo pipefail
	# Linda: import the closure build.sh made with Nix, root it, put it on PATH.
	nix-store --import </var/tmp/linda.closure >/dev/null
	ln -sfn "$(cat /var/tmp/linda.path)" /nix/var/nix/gcroots/linda
	rm -f /var/tmp/linda.closure /var/tmp/linda.path
	ln -sfn /nix/var/nix/gcroots/linda/bin/linda /usr/local/bin/linda
	# Keep build inputs of live roots, so a daily Linda update only compiles what changed.
	printf 'keep-outputs = true\nkeep-derivations = true\n' >>/etc/nix/nix.conf
	# systemd must be able to create the Nix socket under /nix with SELinux enforcing.
	semanage fcontext -a -t var_lib_t '/nix(/var(/nix)?)?'
	semanage fcontext -a -t var_run_t '/nix/var/nix/daemon-socket(/.*)?'
	mkdir -p /nix/var/nix/daemon-socket

	bash /var/tmp/serrebios-branding.sh
	evolution_rpms=/var/tmp/serrebios-evolution-rpms
	dnf -y --repofrompath="evolution-edge,file://$evolution_rpms" --setopt=evolution-edge.gpgcheck=0 \
		upgrade 'evolution*'
	for package in evolution evolution-data-server evolution-ews; do
		version=$(rpm -q --qf '%{VERSION}' "$package")
		printf '3.63\n%s\n' "$version" | sort -VC
	done
	rm -rf -- "$evolution_rpms"
	# Map a Super tap on release so Super chords still reach Marco and Linda.
	(
		work=$(mktemp -d)
		trap 'rm -rf "$work"' EXIT
		cd "$work"
		curl -fsSL https://deb.debian.org/debian/pool/main/x/xcape/xcape_1.2.orig.tar.gz -o xcape.tar.gz
		echo 'a27ed884fd94f03058af65a39edfe3af3f2f8fbb76ba9920002a76be07fb2821  xcape.tar.gz' | sha256sum -c -
		tar xf xcape.tar.gz
		make -C xcape-1.2
		install -s -m755 xcape-1.2/xcape /usr/local/bin/xcape
		install -Dm644 xcape-1.2/LICENSE /usr/local/share/licenses/xcape/LICENSE
	)
	# Use Flatpak's filtered AT-SPI bus for both readers, including D-Bus activated apps.
	flatpak override --system --env=ACCESSIBILITY_ENABLED=1 --env=GNOME_ACCESSIBILITY=1 \
		--env=QT_ACCESSIBILITY=1 --env=QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1 \
		--env=GTK_A11Y=atspi --unset-env=NO_AT_BRIDGE
	flatpak --system remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
	flatpak --system install --noninteractive flathub com.bitwarden.desktop//stable
	rm -f /var/tmp/serrebios-branding.sh
	useradd --system --no-create-home --shell /usr/sbin/nologin reader-build
	/usr/local/bin/source-app-update fenrir
	/usr/local/bin/source-app-update fastroute
	ln -sfn /opt/fenrir/fenrir /usr/local/bin/fenrir
	fenrir --check-config
	ln -sfn /opt/fastroute/FastRoute /usr/local/bin/fastroute
	ln -sfn /opt/fastroute/frplay /usr/local/bin/frplay
	/usr/local/bin/fauxdacious-update
	/usr/local/bin/serrebi-apps-update
	ln -sfn /opt/reloq-c/sd_reloq /usr/lib64/speech-dispatcher-modules/sd_reloq
	install -m644 /opt/reloq-c/reloq.conf /etc/speech-dispatcher/modules/reloq.conf
	ln -sfn /opt/reloq-c /usr/local/share/reloq-c
	mkdir -p /etc/skel/.config/linda/addons
	ln -sfn /opt/reloq-c/reloqC /etc/skel/.config/linda/addons/reloqC
	/usr/local/bin/openevv-update
	# The updaters clone missing sources on demand. Keep their installed files and revision stamps.
	rm -rf /var/cache/fauxdacious-src /var/cache/openevv-src
	git clone -q --depth 1 https://git.stormux.org/storm/audiogame-manager /opt/audiogame-manager
	for command in apt apt-get apt-cache apt-mark; do ln -sfn debian /usr/local/bin/$command; done
	ln -sfn /opt/fauxdacious/bin/fauxdacious /usr/local/bin/fauxdacious
	ln -sfn /opt/fauxdacious/share/applications/fauxdacious.desktop /usr/local/share/applications/fauxdacious.desktop

	# NVIDIA's and the Sound Blaster AE-9's drivers, built now for the image's kernel (akmods
	# would only build them at boot, into a live image that cannot keep them). Later kernels
	# get theirs from akmods.service.
	kv=$(rpm -q --qf '%{VERSION}-%{RELEASE}.%{ARCH}\n' kernel-core | sort -V | tail -1)
	akmods --force --kernels "$kv"
	[ -n "$(find "/usr/lib/modules/$kv" -name 'nvidia.ko*')" ] || { echo "nvidia module not built for $kv" >&2; exit 1; }
	[ -n "$(find "/usr/lib/modules/$kv" -name 'snd-hda-codec-creative-ae9.ko*')" ] || { echo "AE-9 module not built for $kv" >&2; exit 1; }
	# The NVIDIA package blacklists nouveau on the kernel command line (for kernels installed
	# later), which would stop gpu-fallback-nouveau from loading it; the modprobe.d blacklist
	# in the overlay does the same job and still lets the fallback in.
	for f in /etc/kernel/cmdline /etc/default/grub; do
		[ -f "$f" ] && sed -i -E 's/ ?(rd\.driver\.blacklist|modprobe\.blacklist)=[^ "]*//g' "$f"
	done
	if grep -s -E 'blacklist=[^ ]*nouveau' /etc/kernel/cmdline /etc/default/grub; then exit 1; fi

	systemctl enable nix-daemon.socket dnf5-automatic.timer linda-update.timer \
		source-app-update@fenrir.timer source-app-update@fastroute.timer \
		fauxdacious-update.timer openevv-update.timer serrebi-apps-update.timer zoom-update.timer driver-install.timer serrebios-timezone.service gpu-fallback-nouveau.service \
		akmods.service
	set +euo pipefail
fi
