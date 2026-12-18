# SerrebiOS

SerrebiOS is a live and installable x86-64 Linux system based on Fedora 45 with MATE. Linda speaks in the desktop session. Orca runs at the login screen.

## Download SerrebiOS 45.20261217.1

The [Internet Archive release page](https://archive.org/details/serrebios-45-20261217-1) lists the release notes and files for x86-64 computers. The [SourceForge files page](https://sourceforge.net/projects/serrebios/files/) lists available mirrors.

- [Download the live ISO (7.67 GB)](https://archive.org/download/serrebios-45-20261217-1/SerrebiOS-45.20261217.1.x86_64.iso)
- [Download the SHA-256 checksum](https://archive.org/download/serrebios-45-20261217-1/SerrebiOS-45.20261217.1.x86_64.iso.sha256)

### Previous release 45.20261217

The [Internet Archive release page](https://archive.org/details/serrebios-45-20261217) includes release notes and both files for x86-64 computers.

- [Download the live ISO (7.67 GB)](https://archive.org/download/serrebios-45-20261217/SerrebiOS-45.20261217.x86_64.iso)
- [Download the SHA-256 checksum](https://archive.org/download/serrebios-45-20261217/SerrebiOS-45.20261217.x86_64.iso.sha256)

## Boot and install

Use a USB drive of at least 16 GB. Verify the ISO against its SHA-256 file first. Writing the image in raw or DD mode erases the selected USB drive.

The first boot entry, Start SerrebiOS, starts automatically after ten seconds. The second checks the media before starting. Select Install SerrebiOS on the desktop to start the installer in Firefox. Back up your data before installing.

Use Ctrl+Super+Arrow to switch workspaces. Ctrl+Alt+Arrow stays available to Linda for navigating tables. With Secure Boot enabled, the graphics service can fall back to nouveau when the NVIDIA module cannot load.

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

### App Store and Software Updates

Open **App Store** from the MATE menu. Use Ctrl+Page Up and Ctrl+Page Down to move between tabs, or use these shortcuts.

- **Home, Alt+F**. Type a package name or keyword and press Enter. Search shows up to 100 matches per source.
- **Browse, Alt+B**. Choose one of 18 categories with the arrow keys. Press Alt+L to list featured apps available from the enabled sources. Use Home to search beyond these lists.
- **Installed, Alt+D**. Type part of an app name or leave the field blank for all apps. Press Enter to hear the first match. Use the arrows to choose an app. Press Enter again to review removal. Cancel is selected by default. Check the full list of affected packages in the terminal before confirming. Alt+N returns to the name field and Alt+R refreshes the list.
- **Updates, Alt+C**. Opening this tab checks for updates. Alt+C checks again. The **Software Updates** launcher opens this tab directly.

Installed lists desktop apps and user Flatpaks. Several shortcuts may share a system package. Removing that package removes all its shortcuts. Apps managed separately by SerrebiOS are listed for reference.

Use Up and Down to hear each result and its source. On Home and Browse, Enter reviews the selected app for installation. On Updates, Enter or Alt+U reviews **all updates from the sources with results**. If both have updates, the system upgrade runs first. Flatpak follows only if the first command succeeds. Each package manager asks for confirmation separately.

Both sources start enabled. Alt+Y toggles system packages and Alt+P toggles **Flatpak (Flathub)**. Keep at least one selected. The first Flatpak search or category listing adds Flathub to your account. Flatpak updates cover your user-installed apps and runtimes.

Flatpak apps use the desktop accessibility service for Linda and Orca. Start one screen reader, open the app and press Tab to hear the controls. Individual apps still need to provide accessible names and keyboard navigation.

MATE Terminal asks for your administrator password if needed. Read the proposed changes and disk space requirements before confirming. Press Enter when finished to close the terminal. Check again to refresh the list.

The live USB supports browsing only. Install SerrebiOS and restart to change packages. Automatic system package updates remain enabled on installed systems. Linda and other separately managed apps keep their own update timers. Check Flatpak updates manually.

### Cloud storage in Caja

After installation, open Caja and press Shift+F10 on a file or folder. Choose **Cloud storage**, then SeaDrive, Dropbox or OneDrive. This opens the default folder or offers to start setup. You can also start each client from the MATE menu. No account is linked by default.

- **SeaDrive** mounts your libraries at `~/SeaDrive` when connected.
- **Dropbox** downloads its sync engine on first setup. The default folder is `~/Dropbox`.
- **OneDrive** uses the Linux command-line client. Follow the terminal instructions to sign in. Paste the full redirect URL only into the requesting terminal. Type `yes` to enable two-way sync now and at login. The default sync includes all files in `~/OneDrive`. Changes and deletions can propagate both ways. To stop automatic syncing, run `systemctl --user disable --now onedrive.service`.

If you choose a custom folder, open it in Caja and press Ctrl+D to bookmark it.

## Build

Run `sudo sh build.sh` from this directory on a Linux host with Docker and Git. The build uses a privileged container. Set `WORK` to a dedicated build directory if needed. The default is `/root/serrebios`. A rebuild replaces the contents of `out`, `out-build` and the temporary KIWI checkout. Save earlier images elsewhere first.

The ISO and checksum appear in `$WORK/out`. The build fetches current packages and application releases. It does not reproduce historical images byte for byte.

Run `sudo python3 test-vm.py /absolute/path/to/image.iso` on an Ubuntu host with KVM, QEMU, OVMF and Python 3. The test uses a temporary disk overlay and checks the live system, speech, installer startup and login. It does not install to a disk.

## Sources

The [SerrebiOS repository](https://sourceforge.net/p/serrebios/code/) contains the image configuration, application updaters and tests. The system keeps Fedora package identifiers and signed EFI paths for compatibility. SerrebiOS is an independent distribution.

- [Fedora package sources](https://src.fedoraproject.org/) and [KIWI descriptions](https://forge.fedoraproject.org/releng/fedora-kiwi-descriptions)
- [RPM Fusion packages](https://rpmfusion.org/) and [Brave](https://github.com/brave/brave-browser)
- [xcape 1.2 source](https://deb.debian.org/debian/pool/main/x/xcape/xcape_1.2.orig.tar.gz) for Windows key taps
- [Linda](https://github.com/getlinda/linda), [Fenrir](https://git.stormux.org/storm/fenrir), [ReLoq C](https://github.com/hozosch/reloq-c) and [OpenEVV](https://github.com/Mudb0y/openevv)
- [Serrebi applications](https://git.serrebiradio.com/serrebi), [Fast applications](https://github.com/masonasons), [Fauxdacious](https://github.com/wildstar84/fauxdacious) and [Audiogame Manager](https://git.stormux.org/storm/audiogame-manager)

Bundled programs, firmware and drivers retain their respective licenses. The image includes nonfree components such as the NVIDIA driver.
