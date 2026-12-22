# SerrebiOS

A vibe-coded Linux system for blind people, built on Fedora 45 with the MATE desktop. It talks from the first start, runs live from a USB drive and installs with a screen reader.

[![Join SerrebiProjects on Telegram](https://img.shields.io/badge/Telegram-SerrebiProjects-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/SerrebiProjects)

**[Download the latest release, SerrebiOS 45.20261219 (ISO, 7.7 GB)](https://archive.org/download/serrebios-45-20261219/SerrebiOS-45.20261219.x86_64.iso)**

**Questions, bugs, or release news?** Join the [SerrebiProjects Telegram group](https://t.me/SerrebiProjects), the fastest place to get help.

More serrebi projects: [projects.serrebiradio.com](https://projects.serrebiradio.com)

## Features

- Linda reads the desktop and Orca reads the login screen. ReLoq C, OpenEVV and other voices are included.
- The installer runs in Firefox, so your screen reader works there as on any web page.
- The Windows key opens app search, with your folders and the power options.
- [Windows shortcuts](docs/user-guide.md#windows-shortcuts) work, such as Windows+E, Windows+R, Windows+L and Windows+1 to Windows+0.
- Keys restart speech and switch the sound output. Low battery, Bluetooth codes, volume and brightness are spoken.
- [Braille displays](docs/user-guide.md#braille) work when you plug them in, on the desktop, at the login screen and in the console.
- The Serrebi [Add-on Store](docs/user-guide.md#add-ons-for-linda) for Linda.
- [Dictation](docs/user-guide.md#dictation) types what you say and works offline.
- [WiFi Settings](docs/user-guide.md#wifi-settings), an [App Store](docs/user-guide.md#app-store-and-software-updates) and a [Drivers](docs/user-guide.md#drivers) list, all made for the keyboard.
- The installer detects your hardware and downloads drivers, including NVIDIA's.
- `apt-get` and [Debian programs](docs/user-guide.md#debian-programs) work next to Fedora packages and Flatpak apps, and so do [Ubuntu programs](docs/user-guide.md#ubuntu-programs) and [Arch programs](docs/user-guide.md#arch-programs) from Arch and the AUR. [Snap programs](docs/user-guide.md#snap-programs) from the Snap Store work too.
- [Cloud storage](docs/user-guide.md#cloud-storage) for SeaDrive, Dropbox, OneDrive and Rclone Manager from the context menu in Caja.
- iCloud in the browser, and its mail, calendars and contacts in Evolution.
- [NextDNS](docs/user-guide.md#nextdns) blocks ads, trackers and malicious sites in every program. [DNS Configuration](docs/user-guide.md#dns-configuration) switches to Cloudflare, Google, Quad9, OpenDNS, AdGuard and others, or your own servers.
- Firefox, Brave, Chrome, Tor Browser, Evolution and Telegram are included. First-start downloads include Zoom, Bitwarden, Discord, Edge, Signal and Portal for Teams.
- [Developer tools](docs/user-guide.md#developer-tools) include launchers for Claude Code, OpenAI Codex, Muse Code and muse.ai. Each downloads on first use.
- WhatSnap, Paperback and AGNow are included. Blender, Godot, Steam and Lutris install themselves the first time you open them.
- Windows programs run through Wine, and Audiogame Manager installs Windows audio games.
- [Linux Game Manager and Audiogame Manager](docs/user-guide.md#audio-games) install audio games, and a client for MUDs is included.
- The [Minecraft](docs/minecraft.md) launcher shortcut, United Minecraft mod and [Hearthstone helpers](docs/hearthstone.md) are included. Download the games separately.
- Accessible apps for media and more: BlindRSS, BlindRadio, Accessible IPTV Client, blindDL, SerrebiTorrent, BlindPilot, BlindFB, FastGH, FastPlay, FastSMRW, TeamTalk, Fauxdacious and Sona Media Center.
- Fenrir reads the text console.
- Support for the [Sound Blaster AE-9](docs/user-guide.md#sound-blaster-ae-9) and for Broadcom Wi-Fi in older Intel Macs.
- The system, Linda and the other apps update themselves.

## Help

This README is a summary. The [user guide](docs/user-guide.md) explains every feature, key and setting under its own heading. The [Hearthstone guide](docs/hearthstone.md) walks through installing Battle.net and Hearthstone, and applying the Hearthstone Access patch. The [changelog](CHANGELOG.md) lists what is new in each release.

## Download and install

Already running SerrebiOS 45? [Upgrade through DNF](docs/user-guide.md#upgrade-an-existing-installation) without reinstalling Fedora. The full app selection is optional.

You need an x86-64 computer and a USB drive of at least 16 GB. Writing the image erases that drive.

1. Download the [live ISO (7.7 GB)](https://archive.org/download/serrebios-45-20261219/SerrebiOS-45.20261219.x86_64.iso) and its [SHA-256 checksum](https://archive.org/download/serrebios-45-20261219/SerrebiOS-45.20261219.x86_64.iso.sha256).
2. Check the ISO against the checksum.
3. Write the ISO to the USB drive in raw or DD mode.
4. Start the computer from the drive. SerrebiOS starts by itself after ten seconds and speaks. Your internal disks are not changed.
5. To install, open **Install SerrebiOS** on the desktop. Nothing is written until you confirm. Choosing the whole disk erases Windows and everything else on it, so back up first.

Read [Boot and install](docs/user-guide.md#boot-and-install) before you install next to Windows.

The [Internet Archive page](https://archive.org/details/serrebios-45-20261219) has the release notes and files. The [SourceForge files page](https://sourceforge.net/projects/serrebios/files/) lists mirrors.

**Previous release**

SerrebiOS 45.20261218.1: [live ISO (9.57 GB)](https://archive.org/download/serrebios-45-20261218-1/SerrebiOS-45.20261218.1.x86_64.iso), [SHA-256 checksum](https://archive.org/download/serrebios-45-20261218-1/SerrebiOS-45.20261218.1.x86_64.iso.sha256) and [release page](https://archive.org/details/serrebios-45-20261218-1).

## Privacy policy

SerrebiOS has no telemetry, analytics or accounts of its own. It makes these connections by itself:

- Address lookups go to NextDNS, through a profile that the SerrebiOS project runs with logs turned off. NextDNS handles them under its [privacy policy](https://nextdns.io/privacy). You can [choose another service](docs/user-guide.md#dns-configuration) or [turn it off](docs/user-guide.md#nextdns).
- The network connection is checked against a Fedora server, which also detects sign-in pages.
- The time zone is looked up from your internet address during installation, or the first time an offline installation goes online.
- Updates come from the [signed SerrebiOS repository](https://dnf.serrebiradio.com/), Fedora, RPM Fusion, Flathub, GitHub and the other [sources](CREDITS.md) of the included programs. Zoom and Bitwarden are downloaded after installation.

Dictation stays on your computer. The programs and cloud services you use have their own privacy policies.

## Building

Run `sudo sh build.sh` from this directory on a Linux host with Docker and Git. The build uses a privileged container. Set `WORK` to a dedicated build directory if needed. The default is `/root/serrebios`. A rebuild replaces the contents of `out`, `out-build` and the temporary KIWI checkout. Save earlier images elsewhere first.

Successful builds remove the temporary image tree and Linda export. Rebuilds reuse KIWI downloads and one verified Evolution RPM set under `$WORK/cache`. Delete this directory between builds to force fresh downloads and recompilation. The separate Docker volume `linda-nix` holds Linda's build inputs.

The [DNF packaging repository](https://github.com/serrebidev/SerrebiOS-Repo-DNF) supplies the seven bundled Serrebi apps and the desktop integration package. Publish any changes to its desktop-files list and their contents before building a release. The RPM installation replaces those overlay files.

The ISO and checksum appear in `$WORK/out`. The build fetches current packages and application releases. It does not reproduce historical images byte for byte.

Run `sudo python3 test-vm.py /absolute/path/to/image.iso` on an Ubuntu host with KVM, QEMU, OVMF, ntfs-3g and Python 3. The test uses a temporary disk overlay and checks the live system, speech, installer startup and login. It also checks that a virtual disk holding Windows stays unchanged. Add `--install` to test a full installation instead: it erases that virtual disk through the installer, then starts the installed system and logs in.

## Contributing

Pull requests are welcome on [GitHub](https://github.com/serrebidev/SerrebiOS). [SourceForge](https://sourceforge.net/p/serrebios/code/) has the same source. Releases are on the Internet Archive and SourceForge.

The source contains the image configuration, application updaters and tests. The system keeps Fedora package identifiers and signed EFI paths for compatibility.

## License

SerrebiOS's own files in this repository are under the [MIT License](LICENSE). One file is not: `overlay/usr/local/bin/serrebios-dictate` is adapted from Sona Linux and is under the [GNU GPL, version 3 or later](LICENSES/GPL-3.0-or-later.txt).

Bundled programs, firmware and drivers retain their respective licenses. The image includes nonfree components such as device firmware.

## Community and support

Report bugs and request features in [Issues](https://github.com/serrebidev/SerrebiOS/issues). For questions, feedback, and release news, join the [SerrebiProjects Telegram group](https://t.me/SerrebiProjects).

## Credits

See [CREDITS.md](CREDITS.md) for the projects SerrebiOS is built from.
