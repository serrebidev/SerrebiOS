# SerrebiOS

A vibe-coded Linux system for blind people, built on Fedora 45 with the MATE desktop. It talks from the first start, runs live from a USB drive, and you can install it yourself with a screen reader.

[![Join SerrebiProjects on Telegram](https://img.shields.io/badge/Telegram-SerrebiProjects-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/SerrebiProjects)

**[Download the latest release, SerrebiOS 45.20261228.1 (ISO, 7.19 GB)](https://sourceforge.net/projects/serrebios/files/45.20261228.1/SerrebiOS-45.20261228.1.x86_64.iso/download)**

**Questions, bugs, or release news?** Join the [SerrebiProjects Telegram group](https://t.me/SerrebiProjects), the fastest place to get help.

More serrebi projects: [projects.serrebiradio.com](https://projects.serrebiradio.com)

## Download

SerrebiOS is free. Download it from SourceForge:

- [SerrebiOS 45.20261228.1, live ISO, 7.19 GB](https://sourceforge.net/projects/serrebios/files/45.20261228.1/SerrebiOS-45.20261228.1.x86_64.iso/download)
- [SHA-256 checksum](https://sourceforge.net/projects/serrebios/files/45.20261228.1/SerrebiOS-45.20261228.1.x86_64.iso.sha256/download), to check the download
- [All files on SourceForge](https://sourceforge.net/projects/serrebios/files/), with release notes
- [SerrebiOS project page on SourceForge](https://sourceforge.net/projects/serrebios/)

The steps are under [Install](#install).

## What SerrebiOS is

- **For whom:** blind people who want a computer that talks from the first start, without sighted help. Braille works too.
- **Base:** Fedora 45 with the MATE desktop, Fedora's own packages, SELinux and signed startup files.
- **Live and installable:** try it from a USB drive without changing your disks, then install it with the screen reader. It can go next to Windows.
- **Screen readers:** Linda on the desktop, Orca at the login screen, Fenrir in the console.
- **Always current:** an installed system updates itself, with new apps too. You don't download a new ISO for that.
- **Vibe-coded:** I build it with AI tools and test it with a screen reader. The source is all here.

**You need** a 64-bit Intel or AMD (x86-64) computer and a USB drive of at least 16 GB. Drivers and the first-start downloads need an internet connection. It doesn't run on ARM computers or Macs with Apple chips.

## Features

### Speech and braille

- Linda reads the desktop and Orca reads the login screen. ReLoq C, OpenEVV and other voices are included.
- Keys restart speech and switch the sound output. Low battery, Bluetooth codes, volume and brightness are [spoken](docs/user-guide.md#speech-and-spoken-messages).
- [Braille displays](docs/user-guide.md#braille) work when you plug them in, on the desktop, at the login screen and in the console.
- The Serrebi [Add-on Store](docs/user-guide.md#add-ons-for-linda) for Linda.
- [Dictation](docs/user-guide.md#dictation) types what you say and works offline.
- [Transcribe Audio](docs/user-guide.md#transcribe-audio) turns recordings and videos into text or subtitles with Whisper, on your own NVIDIA, AMD or Intel graphics card or on the processor.
- Windows+O [reads the text in the picture](docs/user-guide.md#windows-that-say-nothing) of a window that says nothing.
- [Fenrir Terminal](docs/user-guide.md#fenrir-terminal) is a terminal with a screen reader of its own.

### Desktop and keyboard

- The Windows key opens [app search](docs/user-guide.md#app-search-and-power), with your folders and the power options.
- [File Search](docs/user-guide.md#file-search) finds files by name while you type, like Everything on Windows. Press Windows+F.
- [Windows shortcuts](docs/user-guide.md#windows-shortcuts) work, such as Windows+E, Windows+R, Windows+L and Windows+1 to Windows+0.
- Tab goes around the desktop: the icons, the Super button, the running apps and the system tray.
- [WiFi Settings](docs/user-guide.md#wifi-settings), an [App Store](docs/user-guide.md#app-store-and-software-updates), [Remove Applications](docs/user-guide.md#remove-applications) and a [Drivers](docs/user-guide.md#drivers) list, all made for the keyboard.
- [Search](docs/user-guide.md#search-the-web) finds things on the web and reads the results as a plain list, with no web page in the way.

### Sound, casting and Bluetooth

- [Equalizer](docs/user-guide.md#equalizer) for every speaker, headphone and microphone. It reads Equalizer APO's files, corrects headphones and sets up gaming headsets. Installed systems get it with their updates, and the next ISO has it.
- [System Sounds](docs/user-guide.md#system-sounds) for login, shutdown and USB devices, with sound packs or your own files.
- [Casting](docs/user-guide.md#casting): Windows+C sends the whole computer to a Chromecast, DLNA, UPnP or AirPlay device, and Windows+W sends one window. AirPlay carries sound only.
- [Bluetooth pairing](docs/user-guide.md#bluetooth) in a window you can actually read, with the code spoken. It also shows an iPhone's or Android phone's screen here.
- [OSARA](docs/user-guide.md#reaper-with-osara) is included, so the audio editor REAPER speaks. Install REAPER from its website.

### Apps

- **Web and mail:** Firefox, Brave, Chrome, [Tor Browser](docs/user-guide.md#tor-browser), and Evolution for [mail and calendars](docs/user-guide.md#mail-and-calendars).
- **Chat:** Telegram and WhatSnap are included. [Zoom, Discord, Signal and Portal for Teams](docs/user-guide.md#telegram-zoom-and-bitwarden) download at the first start, and so do Bitwarden and Edge.
- **[More from Sona](docs/user-guide.md#programs-from-sona):** Sona Telegram and 14 other programs are in App Store, such as a talking dictionary, Mumble chat and a music studio.
- **[Media servers](docs/user-guide.md#media-servers):** Plex, Emby, Jellyfin, Sonarr, Radarr, Prowlarr and Jackett are in App Store.
- **[Programs from matalvernaz](docs/user-guide.md#programs-from-matalvernaz):** genericMud, PlayPalace, Ficary and seven others are in App Store.
- **Media:** BlindRSS, BlindRadio, Accessible IPTV Client, FastPlay, Fauxdacious and [Sona Media Center](docs/user-guide.md#programs-from-sona).
- **More [accessible apps](docs/user-guide.md#serrebi-apps):** blindDL, SerrebiTorrent, BlindPilot, BlindFB, FastGH, FastSMRW, TeamTalk and Paperback.
- **[Cloud storage](docs/user-guide.md#cloud-storage):** Google Drive with several accounts, SeaDrive, Dropbox, OneDrive, pCloud and Rclone Manager from the context menu in Caja. [iCloud](docs/user-guide.md#icloud) works in the browser, with its mail, calendars and contacts in Evolution.
- **[Developer tools](docs/user-guide.md#developer-tools):** launchers for Claude Code, OpenAI Codex, Antigravity CLI, Muse Code and muse.ai. Each downloads on first use.

### Programs from other systems

- `apt-get` and [Debian programs](docs/user-guide.md#debian-programs) work next to Fedora packages and Flatpak apps, and so do [Ubuntu programs](docs/user-guide.md#ubuntu-programs) and [Arch programs](docs/user-guide.md#arch-programs) from Arch and the AUR.
- [Snap programs](docs/user-guide.md#snap-programs) from the Snap Store work too.
- [Windows programs](docs/user-guide.md#windows-programs) run through Wine.

### Games

The games themselves aren't included. SerrebiOS installs and connects them, and you bring your own copy of the ones that cost money.

- [Linux Game Manager and Audiogame Manager](docs/user-guide.md#audio-games) install audio games for Linux and Windows, among them [Shadow Rine](docs/user-guide.md#shadow-rine). AGNow and a client for MUDs are included.
- [Steam](docs/user-guide.md#steam-lutris-and-battlenet) installs itself the first time you open it. Windows games that speak through NVDA speak through Linda, without launch options.
- One command each installs the game with its accessibility mod: [Civilization V](docs/user-guide.md#civilization-v), [Street Fighter V](docs/user-guide.md#street-fighter-v) and [Magic: The Gathering Arena](docs/user-guide.md#magic-the-gathering-arena).
- The same for [18 more games](docs/user-guide.md#games-that-speak-through-prism): Final Fantasy I to VIII, X, XII and Resonance, Cook, Serve, Delicious! 1, 2 and 3, Killer Instinct, Dragon Ball Z: Kakarot, Soulcalibur VI and Hogwarts Legacy.
- [Speech mods for five Windows PC ports](docs/user-guide.md#fighting-games-with-windows-pc-ports) including Mortal Kombat 9, Dragon Ball Z Budokai 1 and 3 HD and Soulcalibur II and III. Supply your own ports and game data.
- [MelonLoader](docs/user-guide.md#melonloader-for-other-games) prepares other Unity games from Steam for their accessibility mods.
- [Accessible browser games](docs/user-guide.md#browser-games), such as Cookie Clicker and Trimps, open in windows of their own.
- [Forza Motorsport](docs/user-guide.md#forza-motorsport) has a setup too. It is experimental. The guide says for each game what has been tested.
- The [Minecraft](docs/minecraft.md) launcher shortcut with the United Minecraft mod, and [Hearthstone helpers](docs/hearthstone.md).
- AntiMicroX plays keyboard games with a gamepad. Lutris, Blender and Godot install themselves the first time you open them.

### Hardware, network and updates

- The installer runs in Firefox, so your screen reader works there as on any web page. It detects your hardware and downloads [drivers](docs/user-guide.md#drivers), including NVIDIA's.
- Support for the [Sound Blaster AE-9](docs/user-guide.md#sound-blaster-ae-9) and for Broadcom Wi-Fi in older Intel Macs.
- [Data Disks](docs/user-guide.md#data-disks) connects a second disk at every startup.
- Laptops run at full speed on the charger and [save power on battery](docs/user-guide.md#laptops-and-battery).
- [Change boot option](docs/user-guide.md#change-boot-option) restarts into Windows without a boot menu that doesn't talk.
- [NextDNS](docs/user-guide.md#nextdns) blocks ads, trackers and malicious sites in every program. [DNS Configuration](docs/user-guide.md#dns-configuration) switches to Cloudflare, Google, Quad9, OpenDNS, AdGuard and others, or your own servers.
- The system, Linda and most other apps [update themselves](docs/user-guide.md#automatic-updates). It never restarts on its own.

## Help

The [SerrebiOS Cheat Sheet](overlay/usr/local/share/serrebios/SerrebiOS-Cheat-Sheet.txt) opens at login. Find it on the desktop or in app search. To skip it at login, uncheck it in Startup Applications.

This README is a mix of user and contributor material, and only a summary. The [user guide](docs/user-guide.md) is the real manual: every feature, key and setting, each under its own heading. It also says [what I changed under the hood](docs/user-guide.md#what-i-changed-under-the-hood).

Two games have guides of their own. The [Minecraft guide](docs/minecraft.md) sets up United Minecraft, and the [Hearthstone guide](docs/hearthstone.md) walks through Battle.net, the game and the Hearthstone Access patch. For a version-by-version history, see the [changelog](CHANGELOG.md).

## Install

Already running SerrebiOS 45? [Upgrade through DNF](docs/user-guide.md#upgrade-an-existing-installation) — no reinstall required. The full app selection is optional.

Writing the image erases the USB drive.

1. Download the [live ISO (7.19 GB)](https://sourceforge.net/projects/serrebios/files/45.20261228.1/SerrebiOS-45.20261228.1.x86_64.iso/download) and its [SHA-256 checksum](https://sourceforge.net/projects/serrebios/files/45.20261228.1/SerrebiOS-45.20261228.1.x86_64.iso.sha256/download).
2. Check the ISO against the checksum.
3. Write the ISO to the USB drive in raw or DD mode, or copy it to a Ventoy stick. [Which tool to use](docs/user-guide.md#boot-and-install)
4. Start the computer from the drive. SerrebiOS starts by itself after ten seconds and speaks. It doesn't change your internal disks, so try it first.
5. To install, open **Install SerrebiOS** on the desktop. Nothing is written until you confirm. Choosing the whole disk erases Windows and everything else on it, so back up first.

Planning to keep Windows? Read [Boot and install](docs/user-guide.md#boot-and-install) before you install next to it.

The [SourceForge files page](https://sourceforge.net/projects/serrebios/files/) has the newest releases with their notes.

**Previous release**

SerrebiOS 45.20261228: [live ISO (7.19 GB)](https://sourceforge.net/projects/serrebios/files/45.20261228/SerrebiOS-45.20261228.x86_64.iso/download), [SHA-256 checksum](https://sourceforge.net/projects/serrebios/files/45.20261228/SerrebiOS-45.20261228.x86_64.iso.sha256/download) and [release page](https://sourceforge.net/projects/serrebios/files/45.20261228/).

## Privacy policy

SerrebiOS has no telemetry, analytics or accounts of its own. It does make some connections by itself:

- Address lookups go to NextDNS, through a profile that I run for the project with logs turned off. NextDNS handles them under its [privacy policy](https://nextdns.io/privacy). You can [choose another service](docs/user-guide.md#dns-configuration) or [turn it off](docs/user-guide.md#nextdns).
- The network connection is checked against a Fedora server, which also detects sign-in pages.
- The time zone is looked up from your internet address during installation, or the first time an offline installation goes online.
- Updates come from the [signed SerrebiOS repository](https://dnf.serrebiradio.com/), Fedora, RPM Fusion, Flathub, GitHub and the other [sources](CREDITS.md) of the included programs. Zoom, Bitwarden, Discord, Edge, Signal and Portal for Teams are downloaded after installation, and you can [prevent that](docs/user-guide.md#telegram-zoom-and-bitwarden).

What you dictate stays on your computer. The programs and cloud services you choose to use each have their own privacy policy.

## Building

Run `sudo sh build.sh` from this directory on a Linux host with Docker and Git. The build uses a privileged container. Set `WORK` to a dedicated build directory if needed. The default is `/root/serrebios`. For a second release on the same day, pass an explicit revision such as `sudo IMAGE_RELEASE=20261228.1 sh build.sh`. A rebuild replaces the contents of `out`, `out-build` and the temporary KIWI checkout, so move any image you want to keep somewhere else first.

Successful builds remove the temporary image tree. Rebuilds reuse KIWI downloads and one verified Evolution RPM set under `$WORK/cache`. If you want everything fresh, delete this directory between builds. The separate Docker volume `linda-nix` holds Linda's build inputs.

The [DNF packaging repository](https://github.com/serrebidev/SerrebiOS-Repo-DNF) supplies the seven bundled Serrebi apps and the desktop integration package. Publish any changes to its desktop-files list and their contents before building a release, because the RPM installation replaces those overlay files.

The ISO and checksum appear in `$WORK/out`. The build always fetches current packages and application releases, so it won't reproduce an old image byte for byte.

Run `sudo python3 test-vm.py /absolute/path/to/image.iso` on an Ubuntu host with KVM, QEMU, OVMF, ntfs-3g and Python 3. The test uses a temporary disk overlay and checks the live system, speech, installer startup and login. It also makes sure that a virtual disk holding Windows stays unchanged. Add `--install` to test a full installation instead: it erases that virtual disk through the installer, then starts the installed system and logs in.

Before a release, also run `python3 test-media.py /absolute/path/to/image.iso` on a Fedora host with KVM, QEMU, edk2-ovmf and Docker. It starts the unchanged image from raw, Ventoy and NTFS sticks, on UEFI and BIOS, and each one has to speak. Add `--wide` to start raw sticks on many kinds of computer instead, such as old and AMD processors, other graphics cards, little memory, no network and a slow USB port.

## Contributing

The sound packs SerrebiOS Bright and SerrebiOS Warm are made by `make-sounds.py`. After editing the guide, image files or shortcuts, run `python3 make-cheat-sheet.py` and commit the updated text file. Run `python3 make-cheat-sheet.py --check` and `python3 test-cheat-sheet.py` before publishing.

Pull requests are welcome on [GitHub](https://github.com/serrebidev/SerrebiOS). If SerrebiOS has been useful to you, open a PR with a fix or feature and I'll review it. [SourceForge](https://sourceforge.net/p/serrebios/code/) has the same source. Releases are on [SourceForge](https://sourceforge.net/projects/serrebios/files/).

The source contains the image configuration, application updaters and tests. The system keeps Fedora package identifiers and signed EFI paths for compatibility.

## License

SerrebiOS's own files in this repository are under the [MIT License](LICENSE) — use them, change them, redistribute them, no permission needed. Two files are different: `overlay/usr/local/bin/serrebios-dictate` and `overlay/usr/local/bin/serrebios-sounds` are adapted from Sona Linux and are under the [GNU GPL, version 3 or later](LICENSES/GPL-3.0-or-later.txt).

Bundled programs, firmware and drivers keep their own licenses, and the image includes nonfree parts such as device firmware.

## Community and support

Report bugs and request features in [Issues](https://github.com/serrebidev/SerrebiOS/issues). For questions, feedback, and release news, join the [SerrebiProjects Telegram group](https://t.me/SerrebiProjects).

## Credits

SerrebiOS stands on a lot of other people's work. See [CREDITS.md](CREDITS.md) for the projects it's built from.
