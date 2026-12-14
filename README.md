# SerrebiOS

SerrebiOS is a live and installable x86-64 Linux system based on Fedora 45 with MATE. Linda speaks in the desktop session. Orca runs at the login screen.

## Boot and install

Use a USB drive of at least 16 GB. Verify the ISO against its SHA-256 file first. Writing the image in raw or DD mode erases the selected USB drive.

The first boot entry, Start SerrebiOS, starts automatically after ten seconds. The second checks the media before starting. Select Install SerrebiOS on the desktop to start the installer in Firefox. Back up your data before installing.

Use Ctrl+Super+Arrow to switch workspaces. Ctrl+Alt+Arrow stays available to Linda for navigating tables. With Secure Boot enabled, the graphics service can fall back to nouveau when the NVIDIA module cannot load.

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
