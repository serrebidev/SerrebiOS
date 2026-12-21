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
		# The X server can report one release twice. The second one then opened the search, even after Windows+D.
		sed -i 's/if (key->used == False)/if (key->pressed \&\& key->used == False)/' xcape-1.2/xcape.c
		grep -q 'key->pressed && key->used == False' xcape-1.2/xcape.c
		make -C xcape-1.2
		install -s -m755 xcape-1.2/xcape /usr/local/bin/xcape
		install -Dm644 xcape-1.2/LICENSE /usr/local/share/licenses/xcape/LICENSE
	)
	# Use Flatpak's filtered AT-SPI bus for both readers, including D-Bus activated apps.
	flatpak override --system --env=ACCESSIBILITY_ENABLED=1 --env=GNOME_ACCESSIBILITY=1 \
		--env=QT_ACCESSIBILITY=1 --env=QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1 \
		--env=GTK_A11Y=atspi --unset-env=NO_AT_BRIDGE
	flatpak --system remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
	flatpak --system remote-add --if-not-exists flathub-beta https://dl.flathub.org/beta-repo/flathub-beta.flatpakrepo
	rm -f /var/tmp/serrebios-branding.sh
	useradd --system --no-create-home --shell /usr/sbin/nologin reader-build
	source_apps="fenrir fastroute whisper sona-tools postroom sona-media-center sona-mud sona-bt-pair"
	for app in $source_apps; do /usr/local/bin/source-app-update "$app"; done
	ln -sfn /opt/fenrir/fenrir /usr/local/bin/fenrir
	fenrir --check-config
	ln -sfn /opt/fastroute/FastRoute /usr/local/bin/fastroute
	ln -sfn /opt/fastroute/frplay /usr/local/bin/frplay
	/usr/local/bin/fauxdacious-update
	# The SerrebiOS-only transaction below cannot resolve Java from Fedora.
	dnf -y install serrebi-united-minecraft
	# Keep the original app selection. Other catalog entries are opt-in.
	dnf -y --repo=serrebios install serrebios-desktop serrebi-blindfb serrebi-blindpilot \
		serrebi-blindradio serrebi-blindrss serrebi-blinddl serrebi-accessible-iptv serrebi-serrebitorrent \
		serrebi-teamtalk serrebi-reloq-c
	ln -sfn /opt/reloq-c/sd_reloq /usr/lib64/speech-dispatcher-modules/sd_reloq
	install -m644 /opt/reloq-c/reloq.conf /etc/speech-dispatcher/modules/reloq.conf
	# Linda's voice is SerrebiOS's voice: speech that does not choose a module or a
	# speed gets ReLoq C at Linda's rate (22 is her speed on speech-dispatcher's
	# -100 to 100 scale). This one server also speaks for the Debian, Ubuntu and
	# Arch containers, whose speech clients all connect to it, so their speech
	# matches too. Programs that choose their own voice, as Linda and Fenrir do,
	# are unaffected.
	sed -i 's/^# *DefaultModule .*/DefaultModule reloq/; s/^# *DefaultRate .*/DefaultRate 22/' /etc/speech-dispatcher/speechd.conf
	grep -q '^DefaultModule' /etc/speech-dispatcher/speechd.conf || echo 'DefaultModule reloq' >>/etc/speech-dispatcher/speechd.conf
	grep -q '^DefaultRate' /etc/speech-dispatcher/speechd.conf || echo 'DefaultRate 22' >>/etc/speech-dispatcher/speechd.conf
	ln -sfn /opt/reloq-c /usr/local/share/reloq-c
	mkdir -p /etc/skel/.config/linda/addons
	ln -sfn /opt/reloq-c/reloqC /etc/skel/.config/linda/addons/reloqC
	# The Serrebi Add-on Store for Linda. Each user gets a copy, which Linda's Add-on Store keeps current.
	addon=$(curl -fsSL https://git.serrebiradio.com/api/v1/repos/serrebi/nvda-addon-mirror/releases/latest |
		python3 -c 'import json, sys; print(next(a["browser_download_url"] for a in json.load(sys.stdin)["assets"] if a["name"].endswith(".nvda-addon")))')
	curl -fsSL "$addon" -o /var/tmp/store.nvda-addon
	python3 -m zipfile -e /var/tmp/store.nvda-addon /etc/skel/.config/linda/addons/addonStoreMirror
	rm /var/tmp/store.nvda-addon
	# Tor Browser, ready for each new account: the signature-verified browser
	# and its screen reader profile wait in the skeleton directory. Nothing
	# Tor is enabled or started here; its tor runs only while it is open.
	/usr/local/bin/serrebios-torbrowser-setup /etc/skel
	/usr/local/bin/openevv-update
	# The updaters clone missing sources on demand. Keep their installed files and revision stamps.
	rm -rf /var/cache/fauxdacious-src /var/cache/openevv-src
	git clone -q --depth 1 https://git.stormux.org/storm/audiogame-manager /opt/audiogame-manager
	git clone -q --depth 1 https://git.stormux.org/storm/linux-game-manager /opt/linux-game-manager
	for command in apt apt-get apt-cache apt-mark; do ln -sfn debian /usr/local/bin/$command; done
	ln -sfn ubuntu /usr/local/bin/ubuntu-install
	for command in arch-install aur-install; do ln -sfn archlinux /usr/local/bin/$command; done
	systemctl --global enable serrebios-distrobox-update.timer
	systemctl --global enable serrebios-linda-speech-sync.service serrebios-linda-speech-sync.path
	# Snap programs: the socket starts snapd on demand, and classic snaps expect
	# /snap to point at snapd's directory. A desktop snap's own interface
	# connections give it the session's accessibility bus and speech socket, so
	# Linda and Orca read snap programs like other programs.
	ln -sfn /var/lib/snapd/snap /snap
	systemctl --global enable snapd.session-agent.socket
	ln -sfn /opt/fauxdacious/bin/fauxdacious /usr/local/bin/fauxdacious
	ln -sfn /opt/fauxdacious/share/applications/fauxdacious.desktop /usr/local/share/applications/fauxdacious.desktop

	# The drivers for the Sound Blaster AE-9 and for the Broadcom Wi-Fi in most older Intel Macs, built
	# now for the image's kernel (akmods would only build them at boot, into a live image that cannot
	# keep them). Later kernels get theirs from akmods.service. serrebios-drivers adds NVIDIA's driver
	# to PCs that need it.
	kv=$(rpm -q --qf '%{VERSION}-%{RELEASE}.%{ARCH}\n' kernel-core | sort -V | tail -1)
	akmods --force --kernels "$kv"
	for module in snd-hda-codec-creative-ae9 wl; do
		[ -n "$(find "/usr/lib/modules/$kv" -name "$module.ko*")" ] || { echo "$module not built for $kv" >&2; exit 1; }
	done

	# Leave out what nobody misses, for a smaller download: this build's rescue system (the installer
	# makes its own), Qualcomm firmware other than for modems in PCs, static Qt Multimedia libraries,
	# debug data and package caches. Strip only libraries: BlindPilot's and blindDL's programs carry
	# their Python code after the part that strip keeps.
	rm -f /boot/*-rescue-* /boot/loader/entries/*-rescue.conf
	find /usr/lib/firmware/qcom -mindepth 1 -maxdepth 1 ! -name 'sdx*' -exec rm -r {} +
	rpm -ql qt6-qtmultimedia-devel | grep '\.a$' | xargs rm -f
	# Keep the global top 12 and all European languages, including regional ones.
	# Trim only known others so new translations are kept by default.
	for dir in /usr/share/{locale,help}/*; do
		[[ -d "$dir" && ! -L "$dir" ]] || continue
		locale_name=${dir##*/}
		case ${locale_name%%[_@.-]*} in
			ace|ach|af|ain|ak|am|as|ay|bal|bem|ber|bi|bo|bqi|brx|byn|cgg|ch|chr|ckb|dv|dz|ee|fa|ff|\
			fil|gez|gn|gu|ha|haw|he|hne|ht|ig|ilo|iu|ja|jam|jv|kab|kg|ki|kl|km|kn|ko|kok|ks|lg|ln|lo|\
			mai|mg|mi|mjw|ml|mn|mnk|mr|ms|my|na|nah|nan|ne|nqo|nso|nv|om|or|pa|pap|pau|pi|ps|rw|sa|sat|sd|\
			shn|si|sm|sn|so|son|sw|ta|te|tg|th|ti|tig|tk|tl|ts|tzm|ug|uz|ve|vi|wal|wo|xh|yo|yue|zgh|zu)
				rm -rf -- "$dir" ;;
		esac
	done
	rm -rf -- /usr/share/doc/*-devel/{api,doxygen,html,reference}
	find /opt/blinddl /opt/blindpilot /opt/fauxdacious -type f \( -name '*.so' -o -name '*.so.[0-9]*' \) -exec strip --strip-unneeded {} +
	dnf -q clean all
	dconf update
	rm -f /var/cache/akmods/*/*.rpm

	semodule -n -i /usr/share/selinux/packages/serrebios-brltty.cil
	# The first account and the login screen need no polkit check to use braille. BRLTTY leaks memory on each.
	echo 'api-parameters Auth=keyfile:/etc/brlapi.key+user:1000+user:lightdm+polkit' >>/etc/brltty.conf
	systemctl enable nix-daemon.socket dnf5-automatic.timer linda-update.timer \
		$(printf 'source-app-update@%s.timer ' $source_apps) serrebios-install-speech.path \
		fauxdacious-update.timer openevv-update.timer zoom-update.timer bitwarden-install.timer discord-install.timer edge-install.timer signal-install.timer teams-install.timer driver-install.timer serrebios-timezone.service \
		akmods.service brltty.service tailscaled.service snapd.socket
	set +euo pipefail
fi
