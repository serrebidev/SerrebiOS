# SerrebiOS desktop app review

The Fedora 45 test image exposed 115 visible desktop entries and 56 hidden entries through GIO under MATE. I went through all of them and grouped them by task, to decide what stays in the image. Being on this list doesn't mean an app works well with a screen reader.

## Available on demand

LibreOffice and Thunderbird can be installed from Browse. Pluma handles plain text and Evolution handles mail. If you need spreadsheets, presentations or rich text documents, install the LibreOffice parts you want before you go offline.

## Accessibility and personal apps

Keep the requested tools, including the separate text and media workflows. Linda, ReLoq C, BRLTTY and Orca also run outside the normal application list.

Accessible IPTV Client, Assistive Technologies, Audiogame Manager, BlindFB, BlindPilot, BlindRadio, BlindRSS, FastEdit, FastGH, FastPlay, FastRoute, FastSMRW, Fauxdacious, Fenrir Terminal, SerrebiTorrent, TeamTalk 5, blindDL.

## Mail, web and file transfer

Keep Evolution for mail and calendars. Firefox runs the installer, Brave provides a second browser, and the cloud services require individual setup. FTP and IRC clients cover separate protocols.

Brave Web Browser, Dropbox, Evolution, FileZilla, Firefox, Rclone Manager, OneDrive, pCloud, SeaDrive, ZoiteChat.

## Reading, files and writing

Keep document reading, scanning, notes, text editing, search, archives, printing and clipboard utilities. Screenshots and images can be shared with someone providing assistance.

Atril Document Viewer, Caja, Caja-Actions Configuration Tool, Character Map, Document Scanner, Engrampa Archive Manager, Eye of MATE Image Viewer, File Management, Gnote, Help, MATE Calculator, MATE Dictionary, MATE Search Tool, Pluma, Print Settings, Take Screenshot.

## Audio and hardware

Keep both software mixing and hardware-specific tools. The volume controls and jack routing tools are useful when speech comes from the wrong output.

Bluetooth Adapters, Bluetooth Manager, Displays, Echomixer, Envy24 Control, HDAJackRetask, HDSPConf, HDSPMixer, Hwmixvolume, Sound, VLC media player, Volume Control.

## Storage and recovery

Keep partition editors, disk inspection, USB creation and optical disc writing for offline recovery and installation.

Disk Management, Disks, Fedora Media Writer, GParted, MATE Disk Usage Analyzer, Xfburn, blivet-gui.

## Desktop and input

Keep keyboard settings, language support, low-vision settings, account tools and session preferences. Some visual utilities share a package with the desktop or Control Center.

About Me, About Myself, Appearance, Control Center, Input Method Selector, Keyboard, Keyboard Shortcuts, Language, Login Window, MATE Color Selection, MATE Font Viewer, MATE User Manager, Main Menu, Mouse, Password, Popup Notifications, Power Management, Power Statistics, Preferred Applications, Screensaver, Startup Applications, Time And Date Manager, Windows, dconf Editor.

## System administration

Keep software management, network and security configuration, troubleshooting and both terminals. Fenrir uses XTerm.

Advanced Network Configuration, App Store, Firewall, Log File Viewer, MATE System Monitor, MATE Terminal, Network Proxy, Passwords and Keys, Problem Reporting, SELinux Troubleshooter, Software Updates, XTerm, system-info.

## Debian programs

Keep Podman and Distrobox for `apt-get` and Debian-only programs. The Debian files themselves are downloaded on first use.

Debian Terminal, Install Debian package.

## Windows and DOS compatibility

Keep Wine and its bundled programs together for audio games and Windows applications. Removing individual launchers saves very little space. DOSBox runs older software.

DOSBox Staging, Notepad, Regedit, Wine Boot, Wine Configuration, Wine File, Wine Help, Wine OLE View, Wine Software Uninstaller, Wine Wordpad, WineMine, Winetricks.

## Excluded from Windows-key search

Six screensaver previews and the YAD icon browser clutter search results. Keep their parent packages for screen locking and audio game dialogs.

Cosmos, Floating GNOME, Floating MATE, Icon Browser, Pictures folder, Pop art squares, Starfield.

## Hidden desktop entries

Keep the 56 hidden entries with their packages. These include desktop services, the installer, alternate file and URL handlers, input methods, authentication prompts, toolkit demos and media actions. The installer has its own live desktop shortcut. Multiple entries can launch the same program.

## Where the space went

The [image size audit](CHANGELOG.md#image-size-audit) has the package sizes and why I removed what I did.
