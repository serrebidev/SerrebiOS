# SerrebiOS

A vibe-coded Linux system for blind people, built on Fedora 45 with the MATE desktop. It talks from the first start, runs live from a USB drive, and you can install it yourself with a screen reader.

[![Join SerrebiProjects on Telegram](https://img.shields.io/badge/Telegram-SerrebiProjects-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/SerrebiProjects)

**[Download the latest release, SerrebiOS 45.20261224 (ISO, 7.15 GB)](https://sourceforge.net/projects/serrebios/files/45.20261224/SerrebiOS-45.20261224.x86_64.iso/download)**

**Questions, bugs, or release news?** Join the [SerrebiProjects Telegram group](https://t.me/SerrebiProjects), the fastest place to get help.

More serrebi projects: [projects.serrebiradio.com](https://projects.serrebiradio.com)

## Features

- Linda reads the desktop and Orca reads the login screen. ReLoq C, OpenEVV and other voices are included.
- The installer runs in Firefox, so your screen reader works there as on any web page.
- The Windows key opens app search, with your folders and the power options.
- [Windows shortcuts](docs/user-guide.md#windows-shortcuts) work, such as Windows+E, Windows+R, Windows+L and Windows+1 to Windows+0.
- [Equalizer](docs/user-guide.md#equalizer) for every speaker, headphone and microphone. It reads Equalizer APO's files, corrects headphones and sets up gaming headsets.
- Keys restart speech and switch the sound output. Low battery, Bluetooth codes, volume and brightness are spoken.
- [Braille displays](docs/user-guide.md#braille) work when you plug them in, on the desktop, at the login screen and in the console.
- The Serrebi [Add-on Store](docs/user-guide.md#add-ons-for-linda) for Linda.
- [Dictation](docs/user-guide.md#dictation) types what you say and works offline.
- [WiFi Settings](docs/user-guide.md#wifi-settings), an [App Store](docs/user-guide.md#app-store-and-software-updates) and a [Drivers](docs/user-guide.md#drivers) list, all made for the keyboard.
- The installer detects your hardware and downloads drivers, including NVIDIA's.
- `apt-get` and [Debian programs](docs/user-guide.md#debian-programs) work next to Fedora packages and Flatpak apps, and so do [Ubuntu programs](docs/user-guide.md#ubuntu-programs) and [Arch programs](docs/user-guide.md#arch-programs) from Arch and the AUR. [Snap programs](docs/user-guide.md#snap-programs) from the Snap Store work too.
- [Cloud storage](docs/user-guide.md#cloud-storage) for SeaDrive, Dropbox, OneDrive, pCloud and Rclone Manager from the context menu in Caja.
- iCloud in the browser, and its mail, calendars and contacts in Evolution.
- [NextDNS](docs/user-guide.md#nextdns) blocks ads, trackers and malicious sites in every program. [DNS Configuration](docs/user-guide.md#dns-configuration) switches to Cloudflare, Google, Quad9, OpenDNS, AdGuard and others, or your own servers.
- [Search](docs/user-guide.md#search-the-web) finds things on the web and reads the results as a plain list, with no web page in the way.
- Firefox, Brave, Chrome, Tor Browser, Evolution and Telegram are included. First-start downloads include Zoom, Bitwarden, Discord, Edge, Signal and Portal for Teams.
- [Developer tools](docs/user-guide.md#developer-tools) include launchers for Claude Code, OpenAI Codex, Antigravity CLI, Muse Code and muse.ai. Each downloads on first use.
- WhatSnap, Paperback and AGNow are included. Blender, Godot, Steam and Lutris install themselves the first time you open them.
- Windows programs run through Wine, and Audiogame Manager installs Windows audio games.
- [Linux Game Manager and Audiogame Manager](docs/user-guide.md#audio-games) install audio games, and a client for MUDs is included.
- The [Minecraft](docs/minecraft.md) launcher shortcut, United Minecraft mod and [Hearthstone helpers](docs/hearthstone.md) are included. Download the games separately.
- Accessible apps for media and more: BlindRSS, BlindRadio, Accessible IPTV Client, blindDL, SerrebiTorrent, BlindPilot, BlindFB, FastGH, FastPlay, FastSMRW, TeamTalk, Fauxdacious and Sona Media Center.
- [Fenrir Terminal](docs/user-guide.md#fenrir-terminal) is a terminal with a screen reader of its own.
- [Casting](docs/user-guide.md#casting): Windows+C sends the whole computer to a Chromecast, DLNA, UPnP or AirPlay device, and Windows+W sends one window. AirPlay carries sound only.
- [Bluetooth pairing](docs/user-guide.md#bluetooth) in a window you can actually read, with the code spoken. It also shows an iPhone's or Android phone's screen here.
- [Change boot option](docs/user-guide.md#change-boot-option) restarts into Windows without a boot menu that doesn't talk.
- Laptops run at full speed on the charger and [save power on battery](docs/user-guide.md#laptops-and-battery).
- Support for the [Sound Blaster AE-9](docs/user-guide.md#sound-blaster-ae-9) and for Broadcom Wi-Fi in older Intel Macs.
- The system, Linda and most other apps [update themselves](docs/user-guide.md#automatic-updates).

## Help

This README is a mix of user and contributor material, and only a summary. The [user guide](docs/user-guide.md) is the real manual: every feature, key and setting, each under its own heading. It also says [what I changed under the hood](docs/user-guide.md#what-i-changed-under-the-hood).

Two games have guides of their own. The [Minecraft guide](docs/minecraft.md) sets up United Minecraft, and the [Hearthstone guide](docs/hearthstone.md) walks through Battle.net, the game and the Hearthstone Access patch. For a version-by-version history, see the [changelog](CHANGELOG.md).

## Download and install

Already running SerrebiOS 45? [Upgrade through DNF](docs/user-guide.md#upgrade-an-existing-installation) — no reinstall required. The full app selection is optional.

You need an x86-64 computer and a USB drive of at least 16 GB. Writing the image erases that drive.

1. Download the [live ISO (7.15 GB)](https://sourceforge.net/projects/serrebios/files/45.20261224/SerrebiOS-45.20261224.x86_64.iso/download) and its [SHA-256 checksum](https://sourceforge.net/projects/serrebios/files/45.20261224/SerrebiOS-45.20261224.x86_64.iso.sha256/download).
2. Check the ISO against the checksum.
3. Write the ISO to the USB drive in raw or DD mode, or copy it to a Ventoy stick. [Which tool to use](docs/user-guide.md#boot-and-install)
4. Start the computer from the drive. SerrebiOS starts by itself after ten seconds and speaks. It doesn't change your internal disks, so try it first.
5. To install, open **Install SerrebiOS** on the desktop. Nothing is written until you confirm. Choosing the whole disk erases Windows and everything else on it, so back up first.

Planning to keep Windows? Read [Boot and install](docs/user-guide.md#boot-and-install) before you install next to it.

The [SourceForge files page](https://sourceforge.net/projects/serrebios/files/) has the newest releases with their notes. Older ones are on the [Internet Archive](https://archive.org/search?query=serrebios).

**Previous release**

SerrebiOS 45.20261223.2: [live ISO (7.15 GB)](https://sourceforge.net/projects/serrebios/files/45.20261223.2/SerrebiOS-45.20261223.2.x86_64.iso/download), [SHA-256 checksum](https://sourceforge.net/projects/serrebios/files/45.20261223.2/SerrebiOS-45.20261223.2.x86_64.iso.sha256/download) and [release page](https://sourceforge.net/projects/serrebios/files/45.20261223.2/).

## Privacy policy

SerrebiOS has no telemetry, analytics or accounts of its own. It does make some connections by itself:

- Address lookups go to NextDNS, through a profile that I run for the project with logs turned off. NextDNS handles them under its [privacy policy](https://nextdns.io/privacy). You can [choose another service](docs/user-guide.md#dns-configuration) or [turn it off](docs/user-guide.md#nextdns).
- The network connection is checked against a Fedora server, which also detects sign-in pages.
- The time zone is looked up from your internet address during installation, or the first time an offline installation goes online.
- Updates come from the [signed SerrebiOS repository](https://dnf.serrebiradio.com/), Fedora, RPM Fusion, Flathub, GitHub and the other [sources](CREDITS.md) of the included programs. Zoom, Bitwarden, Discord, Edge, Signal and Portal for Teams are downloaded after installation, and you can [prevent that](docs/user-guide.md#telegram-zoom-and-bitwarden).

What you dictate stays on your computer. The programs and cloud services you choose to use each have their own privacy policy.

## Building

Run `sudo sh build.sh` from this directory on a Linux host with Docker and Git. The build uses a privileged container. Set `WORK` to a dedicated build directory if needed. The default is `/root/serrebios`. A rebuild replaces the contents of `out`, `out-build` and the temporary KIWI checkout, so move any image you want to keep somewhere else first.

Successful builds remove the temporary image tree. Rebuilds reuse KIWI downloads and one verified Evolution RPM set under `$WORK/cache`. If you want everything fresh, delete this directory between builds. The separate Docker volume `linda-nix` holds Linda's build inputs.

The [DNF packaging repository](https://github.com/serrebidev/SerrebiOS-Repo-DNF) supplies the seven bundled Serrebi apps and the desktop integration package. Publish any changes to its desktop-files list and their contents before building a release, because the RPM installation replaces those overlay files.

The ISO and checksum appear in `$WORK/out`. The build always fetches current packages and application releases, so it won't reproduce an old image byte for byte.

Run `sudo python3 test-vm.py /absolute/path/to/image.iso` on an Ubuntu host with KVM, QEMU, OVMF, ntfs-3g and Python 3. The test uses a temporary disk overlay and checks the live system, speech, installer startup and login. It also makes sure that a virtual disk holding Windows stays unchanged. Add `--install` to test a full installation instead: it erases that virtual disk through the installer, then starts the installed system and logs in.

Before a release, also run `python3 test-media.py /absolute/path/to/image.iso` on a Fedora host with KVM, QEMU, edk2-ovmf and Docker. It starts the unchanged image from raw, Ventoy and NTFS sticks, on UEFI and BIOS, and each one has to speak. Add `--wide` to start raw sticks on many kinds of computer instead, such as old and AMD processors, other graphics cards, little memory, no network and a slow USB port.

## Contributing

Pull requests are welcome on [GitHub](https://github.com/serrebidev/SerrebiOS). If SerrebiOS has been useful to you, open a PR with a fix or feature and I'll review it. [SourceForge](https://sourceforge.net/p/serrebios/code/) has the same source. Releases are on the Internet Archive and SourceForge.

The source contains the image configuration, application updaters and tests. The system keeps Fedora package identifiers and signed EFI paths for compatibility.

## License

SerrebiOS's own files in this repository are under the [MIT License](LICENSE) — use them, change them, redistribute them, no permission needed. One file is different: `overlay/usr/local/bin/serrebios-dictate` is adapted from Sona Linux and is under the [GNU GPL, version 3 or later](LICENSES/GPL-3.0-or-later.txt).

Bundled programs, firmware and drivers keep their own licenses, and the image includes nonfree parts such as device firmware.

## Community and support

Report bugs and request features in [Issues](https://github.com/serrebidev/SerrebiOS/issues). For questions, feedback, and release news, join the [SerrebiProjects Telegram group](https://t.me/SerrebiProjects).

## Credits

SerrebiOS stands on a lot of other people's work. See [CREDITS.md](CREDITS.md) for the projects it's built from.
