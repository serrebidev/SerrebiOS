# SerrebiOS

SerrebiOS is a live and installable x86-64 Linux system based on Fedora 45 with MATE. Linda speaks in the desktop session. Orca runs at the login screen.

**[Download the latest release, SerrebiOS 45.20261218.1 (ISO, 9.57 GB)](https://archive.org/download/serrebios-45-20261218-1/SerrebiOS-45.20261218.1.x86_64.iso)**

## Download SerrebiOS 45.20261218.1

The [Internet Archive release page](https://archive.org/details/serrebios-45-20261218-1) lists the release notes and files for x86-64 computers. The [SourceForge files page](https://sourceforge.net/projects/serrebios/files/) lists available mirrors.

- [Download the live ISO (9.57 GB)](https://archive.org/download/serrebios-45-20261218-1/SerrebiOS-45.20261218.1.x86_64.iso)
- [Download the SHA-256 checksum](https://archive.org/download/serrebios-45-20261218-1/SerrebiOS-45.20261218.1.x86_64.iso.sha256)

This release makes the [Windows key](#whats-new-in-45202612181) more reliable, copies [SeaDrive links](#cloud-storage-in-caja) from Caja, sets the time zone after an offline installation and changes two starting volumes.

### Previous release 45.20261218

The [Internet Archive release page](https://archive.org/details/serrebios-45-20261218) includes release notes and both files for x86-64 computers. It added the [Drivers tool](#drivers), [Telegram and Zoom](#telegram-and-zoom), and support for the [Sound Blaster AE-9](#sound-blaster-ae-9).

- [Download the live ISO (7.76 GB)](https://archive.org/download/serrebios-45-20261218/SerrebiOS-45.20261218.x86_64.iso)
- [Download the SHA-256 checksum](https://archive.org/download/serrebios-45-20261218/SerrebiOS-45.20261218.x86_64.iso.sha256)

## Boot and install

Use a USB drive of at least 16 GB. Verify the ISO against its SHA-256 file first. Writing the image in raw or DD mode erases the selected USB drive.

The first boot entry, Start SerrebiOS, starts automatically after ten seconds. The second checks the media before starting. The live session does not change your internal disks. Select Install SerrebiOS on the desktop to start the installer in Firefox. Nothing is written until you confirm the installation there. Choosing the whole disk erases Windows and everything else on it, so back up first.

If you install next to Windows, the installer can warn that `/boot/efi` is less than 500 MiB. This is only a recommendation: press Next again to continue. Do not format or delete the existing EFI partition, because Windows needs it to start.

Use Ctrl+Super+Arrow to switch workspaces. Ctrl+Alt+Arrow stays available to Linda for navigating tables. With Secure Boot enabled, the graphics service can fall back to nouveau when the NVIDIA module cannot load.

## Telegram and Zoom

Telegram Desktop is included. Zoom's licence does not allow copies in the image, so an installed system downloads it from Zoom a few minutes after it first goes online. Zoom then appears in app search and updates itself hourly while closed. Using Zoom means accepting its terms. To prevent the download, run `sudo systemctl disable --now zoom-update.timer`.

## Drivers

SerrebiOS includes the drivers and firmware Fedora and RPM Fusion offer for common PCs, NVIDIA's own driver, printing and scanning, and the usual VPN types. Every RPM Fusion repository for stable packages is enabled, Free and Nonfree, including both Tainted ones and the source code of each. Their testing and debug repositories are listed but turned off. To download a package's source code, run `dnf5 download --srpm` followed by its name.

Open app search, type `drivers` and press Enter, or press **Alt+V** in the App Store. The list shows each device and its driver, with problems and available updates first. Use the arrows to review it.

- **Enter** or **Alt+U** installs missing drivers, updates the others and checks for new firmware for the PC itself. MATE Terminal shows each step and asks before changing anything.
- **Alt+H** checks the hardware again.

An installed system also does this by itself. A few minutes after startup and once a day, it installs drivers for devices that do not work. It swaps in the older NVIDIA driver if your card needs it. Installed drivers update with the daily system updates. BIOS and other device firmware is only updated when you choose it here. To turn off automatic installation, run `sudo systemctl disable --now driver-install.timer`.

Secure Boot blocks NVIDIA's driver, the Sound Blaster AE-9 driver and Broadcom's Wi-Fi driver. Turn it off in the firmware settings to use them. A PC whose only connection is Broadcom Wi-Fi needs a cable or phone tethering once, to download its driver.

A Goodix fingerprint reader with ID `27c6:550a`, found in some Lenovo laptops, gets its driver from a [third-party repository](https://copr.fedorainfracloud.org/coprs/antiderivative/libfprint-tod-goodix-0.0.9/). To use it, run `fprintd-enroll`, then `sudo authselect enable-feature with-fingerprint`.

If Drivers reports a hidden disk, Intel RAID mode keeps an NVMe disk out of reach of Linux and of the SerrebiOS installer. Change the storage mode from RAID or RST to AHCI in the firmware settings. A Windows installation on that disk can stop starting after this change, so prepare Windows for AHCI and back up first.

Tailscale is included but turned off. Run `sudo systemctl enable --now tailscaled`, then `sudo tailscale up` to sign in.

## Sound Blaster AE-9

The kernel's own driver does not support this card and can freeze the PC. The image includes the [third-party AE-9 driver](https://github.com/3xHelix/SbAe9-Drv) and keeps the kernel's driver away from the card. The AE-9 stays silent until you add Creative's firmware, which SerrebiOS cannot redistribute. Use another sound output for the live USB and the installation.

1. Turn off Secure Boot in the firmware settings. It blocks this driver and the NVIDIA driver.
2. Install SerrebiOS and start the installed system.
3. Open **Drivers** from app search and press Alt+U. After the updates, Creative's download page opens.
4. Read Creative's terms and press the **Agree** link. Save the file in Downloads. The terminal continues by itself and installs the firmware without running Creative's installer.
5. Shut down, switch off the power supply for 30 seconds, then start the PC. A restart is not enough.

Sound starts on the card's speaker jacks. Hold the knob on the control module for two seconds to switch between speakers and headphones.

## What's new in 45.20261218.1

- The Windows key search restarts by itself if it stops, and a slow tap still opens it.
- OpenEVV voices in Windows programs start at full volume. Voices you already adjusted keep your settings.
- New microphones and other inputs start at 31% (20000 of 65536). WirePlumber remembers later changes.
- The context menu in SeaDrive folders has **Copy share link** and, for files, **Copy download link**.
- If the PC was offline when the installer opened, the installed system sets its time zone the first time it goes online.
- Google Drive joins the cloud services. Sign in through the browser and choose **Allow**. Its files have the same **Copy share link** and **Copy download link** items.
- BlindRadio, an accessible internet radio player, is included.
- blindDL 0.28.2 lets Linda read its search results, queue and other lists. Ctrl+Tab moves between its tabs.
- **Change boot option**, in app search and its Power menu, lists the systems this computer can start, such as Windows and SerrebiOS. Restart into one once, or make it the default.
- `apt-get` and Debian programs work, with the non-free, backports, source and popular outside repositories. See [Debian programs](#debian-programs).
- Fenrir speaks with ReLoq C at the same speed as Linda.
- Evolution 3.63 or newer is built from GNOME's development branches, with matching Data Server and EWS builds. The login keyring stores Google sign-in tokens and unlocks with your login password.
- Bitwarden Desktop is included from Flathub's stable channel. Software Updates includes its Flatpak updates.
- Open iCloud from app search or Caja. Evolution can also sync iCloud mail, calendars and contacts.
- Linda says the volume or screen brightness percentage after you press their keys.
- On laptops whose camera reports its shutter, such as the Lenovo IdeaPad Slim 3 15IRU8, Linda says "Camera shutter open" or "Camera shutter closed" when you slide it while a program uses the camera. At other times, open **Check camera shutter** from app search. It turns the camera on for a few seconds and saves no picture.
- On the Lenovo IdeaPad Slim 3 15IRU8, Windows+Fn+Up and Windows+Fn+Down change the volume, and Windows+Fn+Left and Windows+Fn+Right change the screen brightness. Fn and the arrows alone are still Page Up, Page Down, Home and End.

## What's new in 45.20261217.1

In app search, press **Tab** to move past the results to **Folders**, then **Power**. Folders lists Home, Downloads, Documents, Music, Videos, Pictures and Desktop. Use the arrows and press Enter to open one in Caja. Alt+O jumps to Folders.

Press Enter on **Power**, or Alt+P from anywhere in app search, to choose Sleep, Hibernate, Hybrid sleep, Log out, Restart or Shut down. Apps with unsaved work can ask you to save before logging out, restarting or shutting down. Hibernate and Hybrid sleep need a swap partition and Secure Boot turned off. Otherwise they are marked unavailable.

**Windows+D** shows the desktop and returns to your app when pressed again, as Ctrl+Alt+D does. **Windows+M** minimizes every window on the current workspace and moves to the desktop. **Alt+F1** opens the Applications menu on the panel.

### WiFi Settings

Open app search, type `wifi` and press Enter. **WiFi Settings** says whether you are connected, then lists nearby networks with their signal, security and whether they are saved. The connected network comes first. Use the arrows to review them.

- **Enter** connects to the selected network and asks for the password if needed. On the connected network, Enter disconnects. Saved networks reconnect without asking.
- **Alt+F** forgets a saved network. **Alt+R** refreshes the list. **Alt+W** turns Wi-Fi on or off.
- **Alt+S** opens the full settings of a saved network, or Network Connections for hidden networks and work or school sign-in.

A message tells you whether the connection worked or why it failed. WiFi Settings also works on the live USB, before you install.

## Added in 45.20261217

Linda starts with ReLoq C for new users. Press Linda+Ctrl+S to choose another synthesizer. Existing profiles keep their settings. New audio outputs start at 70%. WirePlumber remembers later changes for each output.

Tap and release either **Windows key** or press **Alt+F3**. Type an app name such as `pluma` and press Enter to launch the first match. Press Down to hear the first result, then use the arrows to choose another. Escape closes search. Holding the Windows key with another key still works for shortcuts.

Pluma is included for plain text. Evolution provides mail, contacts and calendars, including Exchange support. LibreOffice and Thunderbird are available in the App Store after installation. The image omits network switch firmware, Node.js manuals and cached sources for Fauxdacious and OpenEVV. Their first automatic update downloads the sources again.

When you first open Windows Notepad, wait for **Starting Notepad** to close. Wine prepares its new profile in the background. You do not need to press Enter. On an installed system, this preparation can also happen at login.

### Image size audit

The 45.20261215 image contained two kernels and two rescue images. This release keeps the newer kernel and its rescue image. For future remasters, check for obsolete kernels, kernel development packages and rescue entries before packing.

The following figures are unpacked sizes from the previous image. Compression varies by file.

- LibreOffice, Thunderbird and the headless Java runtime occupied about 1,029 MiB. Pluma was already present through MATE and is now an explicit dependency.
- The two source caches occupied 550 MiB. Spectrum and Prestera switch firmware occupied 173 MiB, and Node.js manuals occupied 49 MiB.
- Optional Amazon S3 upload support for the `sos` diagnostic tool occupied 125 MiB. Install `python3-boto3` to use that upload destination. Local diagnostic reports still work.
- The build retains the 3,093 MiB Nix tree for Linda, speech engines, Braille support and desktop audio firmware. Wine core, Mono and development files account for 1,952 MiB and support Windows apps and audio games.
- Firefox runs the installer. Both browsers remain available. The NVIDIA display driver requires the CUDA libraries. Removing those libraries alone failed the RPM dependency check.

See the [desktop app review](APP-AUDIT.md) for the decisions by task.

### Debian programs

On an installed system, type `apt-get install NAME` in MATE Terminal, or open **Debian Terminal** from app search. The first use asks to set up Debian, which downloads about 400 MB. Programs you install then appear in app search with **(Debian)** after their names, and Linda and Orca read them like other programs.

- `apt-get`, `apt`, `apt-cache` and `apt-mark` work as on Debian, with or without `sudo`. `apt-get source NAME` downloads source code.
- Press Enter on a downloaded `.deb` file in Caja to install it.
- `debian` opens a Debian command line. `debian COMMAND` runs one Debian command.
- Debian stable is set up with main, contrib, non-free, non-free-firmware, updates, security and backports, all with source code. Popular outside repositories are added through Debian's `extrepo`, such as Google Chrome, Microsoft Edge, Visual Studio Code, Signal, Slack, Spotify, Steam, Docker, WineHQ and Deb Multimedia. When Debian also has a package, Debian's version is used. `apt-get install -t trixie-backports NAME` installs the newer one from backports.
- Debian runs in a Distrobox container, so it cannot replace Fedora's packages. It shares your home folder, so its programs can read and change your files. Drivers and system services still come from Fedora.
- Software Updates does not update Debian programs. Run `apt-get update`, then `apt-get upgrade`.
- To remove Debian and every program in it, run `distrobox rm debian`.

### App Store and Software Updates

Open **App Store** from the MATE menu. Use Ctrl+Page Up and Ctrl+Page Down to move between tabs, or use these shortcuts.

- **Home, Alt+F**. Type a package name or keyword and press Enter. Search shows up to 100 matches per source.
- **Browse, Alt+B**. Choose one of 18 categories with the arrow keys. Press Alt+L to list featured apps available from the enabled sources. Use Home to search beyond these lists.
- **Installed, Alt+D**. Type part of an app name or leave the field blank for all apps. Press Enter to hear the first match. Use the arrows to choose an app. Press Enter again to review removal. Cancel is selected by default. Check the full list of affected packages in the terminal before confirming. Alt+N returns to the name field and Alt+R refreshes the list.
- **Updates, Alt+C**. Opening this tab checks for updates. Alt+C checks again. The **Software Updates** launcher opens this tab directly.
- **Drivers, Alt+V**. Lists this PC's hardware and its drivers. See [Drivers](#drivers).

Installed lists desktop apps and Flatpaks. Several shortcuts may share a system package. Removing that package removes all its shortcuts. System Flatpaks and apps managed separately by SerrebiOS are listed for reference.

Use Up and Down to hear each result and its source. On Home and Browse, Enter reviews the selected app for installation. On Updates, Enter or Alt+U reviews **all updates from the sources with results**. If both have updates, the system upgrade runs first. Flatpak follows only if the first command succeeds. Each package manager asks for confirmation separately.

Both sources start enabled. Alt+Y toggles system packages and Alt+P toggles **Flatpak (Flathub)**. Keep at least one selected. The first Flatpak search or category listing adds Flathub to your account. Flatpak updates cover apps and runtimes installed for you or for the whole system.

Flatpak apps use the desktop accessibility service for Linda and Orca. Start one screen reader, open the app and press Tab to hear the controls. Individual apps still need to provide accessible names and keyboard navigation.

MATE Terminal asks for your administrator password if needed. Read the proposed changes and disk space requirements before confirming. Press Enter when finished to close the terminal. Check again to refresh the list.

The live USB supports browsing only. Install SerrebiOS and restart to change packages. Automatic system package updates remain enabled on installed systems. Linda and other separately managed apps keep their own update timers. Check Flatpak updates manually.

### Cloud storage in Caja

In Caja, press Shift+F10 and choose **Cloud storage**. SeaDrive, Dropbox, OneDrive and Google Drive open a local folder or offer setup after installation. **iCloud in browser** opens Apple's website. You can also find these entries in app search.

- **SeaDrive** mounts your libraries at `~/SeaDrive` when connected. Press Shift+F10 on one file or folder there and choose **Copy share link**, or **Copy download link** for a file. Anyone with the link can open the item. A link it already has is used again.
- **Dropbox** downloads its sync engine on first setup. The default folder is `~/Dropbox`.
- **Google Drive** opens the browser on first setup. Sign in and choose **Allow**. Your files then appear at `~/GoogleDrive`, now and at each login. Press Shift+F10 on a file or folder there and choose **Copy share link**, or **Copy download link** for a file. This shares the item with anyone who has the link. Google documents appear as links that open in the browser. SerrebiOS uses rclone and its shared Google sign-in, which Google will slow down from 1 April 2027. To stop the folder from connecting, run `systemctl --user disable --now serrebios-googledrive.service`.
- **OneDrive** uses the Linux command-line client. Follow the terminal instructions to sign in. Paste the full redirect URL only into the requesting terminal. Type `yes` to enable two-way sync now and at login. The default sync includes all files in `~/OneDrive`. Changes and deletions can propagate both ways. To stop automatic syncing, run `systemctl --user disable --now onedrive.service`.

If you choose a custom folder, open it in Caja and press Ctrl+D to bookmark it.

### iCloud

- Open **iCloud** from app search for Drive, Photos, Notes, Reminders and other web apps. [Apple's list of iCloud web features](https://support.apple.com/en-us/105119)
- For local mail, calendars and contacts, in Evolution choose **File**, **New**, **Collection Account** and look up your iCloud email address. When Evolution asks for a password, enter an app-specific password from your Apple Account. For manual discovery, use `https://caldav.icloud.com` for calendars and `https://contacts.icloud.com` for contacts. [Evolution setup](https://discourse.gnome.org/t/gnome-settings-carddav-caldav-icloud-account/22859/7) · [Apple app-specific passwords](https://support.apple.com/en-us/102654)
- For a local Drive mount, SerrebiOS includes rclone's iCloud Drive backend. It uses Apple two-factor authentication and needs sign-in again when the trust token expires. Encrypt the rclone configuration before storing an Apple Account password. [rclone iCloud Drive setup](https://rclone.org/iclouddrive/) · [rclone configuration encryption](https://rclone.org/commands/rclone_config_encryption/)
- Apple Passwords can transfer selected passwords and passkeys into Bitwarden on iOS 26 or later. In Apple Passwords, choose **Export Data to Another App**, then **Bitwarden**. Open the same Bitwarden vault on SerrebiOS. Future changes in Apple Passwords require another transfer or a switch to Bitwarden on both devices. [Bitwarden's Apple Passwords import instructions](https://bitwarden.com/help/import-from-safari/)

## Build

Run `sudo sh build.sh` from this directory on a Linux host with Docker and Git. The build uses a privileged container. Set `WORK` to a dedicated build directory if needed. The default is `/root/serrebios`. A rebuild replaces the contents of `out`, `out-build` and the temporary KIWI checkout. Save earlier images elsewhere first.

The ISO and checksum appear in `$WORK/out`. The build fetches current packages and application releases. It does not reproduce historical images byte for byte.

Run `sudo python3 test-vm.py /absolute/path/to/image.iso` on an Ubuntu host with KVM, QEMU, OVMF, ntfs-3g and Python 3. The test uses a temporary disk overlay and checks the live system, speech, installer startup and login. It also checks that a virtual disk holding Windows stays unchanged. Add `--install` to test a full installation instead: it erases that virtual disk through the installer, then starts the installed system and logs in.

## Sources

The SerrebiOS source is on [GitHub](https://github.com/serrebidev/SerrebiOS) and [SourceForge](https://sourceforge.net/p/serrebios/code/). Both repositories have the same content. Releases are on the Internet Archive and SourceForge. The source contains the image configuration, application updaters and tests. The system keeps Fedora package identifiers and signed EFI paths for compatibility. SerrebiOS is an independent distribution.

- [Fedora package sources](https://src.fedoraproject.org/) and [KIWI descriptions](https://forge.fedoraproject.org/releng/fedora-kiwi-descriptions)
- [Evolution](https://gitlab.gnome.org/GNOME/evolution), [Evolution Data Server](https://gitlab.gnome.org/GNOME/evolution-data-server) and [Evolution EWS](https://gitlab.gnome.org/GNOME/evolution-ews)
- [RPM Fusion packages](https://rpmfusion.org/) and [Brave](https://github.com/brave/brave-browser)
- [Sound Blaster AE-9 driver](https://github.com/3xHelix/SbAe9-Drv) and [Goodix fingerprint driver package](https://github.com/antidoid/libfprint-tod-goodix-0.0.9)
- [xcape 1.2 source](https://deb.debian.org/debian/pool/main/x/xcape/xcape_1.2.orig.tar.gz) for Windows key taps
- [Linda](https://github.com/getlinda/linda), [Fenrir](https://git.stormux.org/storm/fenrir), [ReLoq C](https://github.com/hozosch/reloq-c) and [OpenEVV](https://github.com/Mudb0y/openevv)
- [Serrebi applications](https://git.serrebiradio.com/serrebi), [Fast applications](https://github.com/masonasons), [Fauxdacious](https://github.com/wildstar84/fauxdacious) and [Audiogame Manager](https://git.stormux.org/storm/audiogame-manager)

Bundled programs, firmware and drivers retain their respective licenses. The image includes nonfree components such as the NVIDIA driver.
