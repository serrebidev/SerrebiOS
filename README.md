# SerrebiOS

SerrebiOS is a live and installable x86-64 Linux system based on Fedora 45 with MATE. Linda speaks in the desktop session. Orca runs at the login screen.

## Download SerrebiOS 45.20261215

The [Internet Archive release page](https://archive.org/details/serrebios-45-20261215) lists the release notes and files for x86-64 computers. The [SourceForge files page](https://sourceforge.net/projects/serrebios/files/) lists available mirrors.

- [Download the live ISO](https://archive.org/download/serrebios-45-20261215/SerrebiOS-45.20261215.x86_64.iso)
- [Download the SHA-256 checksum](https://archive.org/download/serrebios-45-20261215/SerrebiOS-45.20261215.x86_64.iso.sha256)

### Previous release 45.20261214

The [Internet Archive release page](https://archive.org/details/serrebios-45-20261214) includes release notes and both files for x86-64 computers.

- [Download the live ISO (8.58 GB)](https://archive.org/download/serrebios-45-20261214/SerrebiOS-45.20261214.x86_64.iso)
- [Download the SHA-256 checksum](https://archive.org/download/serrebios-45-20261214/SerrebiOS-45.20261214.x86_64.iso.sha256)

## Boot and install

Use a USB drive of at least 16 GB. Verify the ISO against its SHA-256 file first. Writing the image in raw or DD mode erases the selected USB drive.

The first boot entry, Start SerrebiOS, starts automatically after ten seconds. The second checks the media before starting. Select Install SerrebiOS on the desktop to start the installer in Firefox. Back up your data before installing.

Use Ctrl+Super+Arrow to switch workspaces. Ctrl+Alt+Arrow stays available to Linda for navigating tables. With Secure Boot enabled, the graphics service can fall back to nouveau when the NVIDIA module cannot load.

## App Store and Software Updates

Open **App Store** from the MATE menu. Type a package name or keyword and press Enter. Use Up and Down to hear each package, version and description. Press Enter to review the selected package. Alt+F returns to search. Search shows up to 100 matches.

Open **Software Updates** or press Alt+C in App Store. Use the arrows to review available updates. Press Alt+U to review all updates together. Enter on an update also reviews all updates.

Press Alt+P to switch to **Flatpak (Flathub)**. The first search adds Flathub to your account. Alt+F returns to the search field. Alt+C checks your user-installed Flatpak apps and runtimes, and Alt+U reviews those updates. Press Alt+P again to return to system packages. Each source has its own update list.

Flatpak apps use the desktop accessibility service for Linda and Orca. Start one screen reader, open the app and press Tab to hear the controls. Individual apps still need to provide accessible names and keyboard navigation.

MATE Terminal asks for your administrator password if needed. Read the proposed changes and disk space requirements before confirming. Press Enter when finished to close the terminal. Check again to refresh the list.

The live USB supports browsing only. Install SerrebiOS and restart to change packages. Automatic system package updates remain enabled on installed systems. Linda and other separately managed apps keep their own update timers. Check Flatpak updates manually.

## Build

Run `sudo sh build.sh` from this directory on a Linux host with Docker and Git. The build uses a privileged container. Set `WORK` to a dedicated build directory if needed. The default is `/root/serrebios`. A rebuild replaces the contents of `out`, `out-build` and the temporary KIWI checkout. Save earlier images elsewhere first.

The ISO and checksum appear in `$WORK/out`. The build fetches current packages and application releases. It does not reproduce historical images byte for byte.

Run `sudo python3 test-vm.py /absolute/path/to/image.iso` on an Ubuntu host with KVM, QEMU, OVMF and Python 3. The test uses a temporary disk overlay and checks the live system, speech, installer startup and login. It does not install to a disk.

## Sources

The [SerrebiOS repository](https://sourceforge.net/p/serrebios/code/) contains the image configuration, application updaters and tests. The system keeps Fedora package identifiers and signed EFI paths for compatibility. SerrebiOS is an independent distribution.

- [Fedora package sources](https://src.fedoraproject.org/) and [KIWI descriptions](https://forge.fedoraproject.org/releng/fedora-kiwi-descriptions)
- [RPM Fusion packages](https://rpmfusion.org/) and [Brave](https://github.com/brave/brave-browser)
- [Linda](https://github.com/getlinda/linda), [Fenrir](https://git.stormux.org/storm/fenrir), [ReLoq C](https://github.com/hozosch/reloq-c) and [OpenEVV](https://github.com/Mudb0y/openevv)
- [Serrebi applications](https://git.serrebiradio.com/serrebi), [Fast applications](https://github.com/masonasons), [Fauxdacious](https://github.com/wildstar84/fauxdacious) and [Audiogame Manager](https://git.stormux.org/storm/audiogame-manager)

Bundled programs, firmware and drivers retain their respective licenses. The image includes nonfree components such as the NVIDIA driver.
