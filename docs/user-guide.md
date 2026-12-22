# SerrebiOS user guide

Move between sections by heading. For a summary of the system, see the [README](../README.md).

## Boot and install

Use a USB drive of at least 16 GB. Verify the ISO against its SHA-256 file first. Writing the image in raw or DD mode erases the selected USB drive.

The first boot entry, Start SerrebiOS, starts automatically after ten seconds. The second checks the media before starting. The live session does not change your internal disks. Select Install SerrebiOS on the desktop to start the installer in Firefox. Nothing is written until you confirm the installation there. Choosing the whole disk erases Windows and everything else on it, so back up first.

If you install next to Windows, the installer can warn that `/boot/efi` is less than 500 MiB. This is only a recommendation: press Next again to continue. Do not format or delete the existing EFI partition, because Windows needs it to start.

Use Ctrl+Super+Arrow to switch workspaces. Ctrl+Alt+Arrow stays available to Linda for navigating tables. NVIDIA cards use the open nouveau driver in the live session.

## App search and power

Tap and release either **Windows key** or press **Alt+F3**. Type an app name such as `pluma` and press Enter to launch the first match. Press Down to hear the first result, then use the arrows to choose another. Escape closes search. Holding the Windows key with another key still works for shortcuts.

In app search, press **Tab** to move past the results to **Folders**, then **Power**. Folders lists Home, Downloads, Documents, Music, Videos, Pictures and Desktop. Use the arrows and press Enter to open one in Caja. Alt+O jumps to Folders.

Press Enter on **Power**, or Alt+P from anywhere in app search, to choose Sleep, Hibernate, Hybrid sleep, Log out, Restart or Shut down. Apps with unsaved work can ask you to save before logging out, restarting or shutting down. Hibernate and Hybrid sleep need a swap partition and Secure Boot turned off. Otherwise they are marked unavailable.

## Windows shortcuts

The list follows [LinDeck](https://github.com/aaron-gh/LinDeck). Change most of them in **Keyboard Shortcuts**, in the Control Center.

Windows and the desktop:

- **Windows** or **Ctrl+Escape** opens or closes app search.
- **Windows+D** shows the desktop, and again brings the windows back.
- **Windows+M** minimizes all windows. **Windows+Shift+M** restores them.
- **Windows+Home** minimizes all windows but the active one, and again restores them.
- **Windows+Up** maximizes the window. **Windows+Down** restores a maximized window, or minimizes it.
- **Windows+Left** and **Windows+Right** put the window on one half of the screen.
- **Alt+Tab** and **Alt+Shift+Tab** switch windows. **Windows+Tab** includes the windows of other workspaces.
- **Ctrl+Alt+Tab** opens a list of windows that stays open. Choose with the arrows and Enter.
- **Alt+Escape** moves to another window without a list.
- **Alt+F4** closes the window. On the desktop, it opens Shut Down.
- **Alt+Space** opens the window's menu.

Panels:

- **Windows+T** and **Windows+Shift+T** move through the window buttons on the panel.
- **Windows+B** moves to the notification area.
- **Windows+1** to **Windows+9**, and **Windows+0** for the tenth, start a program or switch to its window. The launchers on the panel come first, then other open programs. Add Shift to start another copy.

Programs and tools:

- **Windows+E** opens Computer in Caja.
- **Windows+R** opens Run.
- **Windows+F** or **Windows+S** searches for files.
- **Windows+I** opens the Control Center. **Windows+U** opens Assistive Technologies.
- **Windows+Pause** shows system information. **Ctrl+Shift+Escape** opens System Monitor.
- **Ctrl+Alt+T** opens MATE Terminal.
- **Windows+L** locks the computer.
- **Ctrl+Alt+Delete** offers Lock Computer, Log Off, Shut Down, Change Password and Task Manager.
- **Print Screen** copies the screen to the clipboard as a picture. **Alt+Print Screen** copies the active window.

Ctrl+Alt+Escape still moves between the panels. Ctrl+Alt+Tab did that before.

On laptops such as the Lenovo IdeaPad Slim 3 15IRU8, Windows+Fn+Up and Windows+Fn+Down change the volume, and Windows+Fn+Left and Windows+Fn+Right change the screen brightness. On that laptop, the right Control key is the Applications key, which opens the context menu.

## Speech and spoken messages

Linda starts with ReLoq C for new users. Press Linda+Ctrl+S to choose another synthesizer. New audio outputs start at 70% and microphones at 31%. WirePlumber remembers later changes for each one.

Only Linda speaks in your session. Orca speaks only at the login screen, before you sign in; nothing starts Orca once you are signed in, so no second voice ever reads the same program at the same time. This includes programs in the Debian, Ubuntu and Arch containers: they get no screen reader of their own, and Linda reads them.

- Speech from programs that do not choose their own voice or speed, including programs in the Debian, Ubuntu and Arch containers, uses Linda's speech settings. Change Linda's speech settings and this speech changes to match.
- **Ctrl+Alt+N** starts Linda, or restarts it if it stopped talking.
- **Ctrl+Alt+S** moves speech and other sound to the next sound output and says its name.
- If the desktop's accessibility service stops, it is started again together with your screen reader.
- The battery level is spoken at 10 and at 3 percent while the PC is not charging.
- A laptop runs at full processor speed on the charger and saves power on battery. The file search index waits for the charger.
- Bluetooth pairing codes open in a window that your screen reader reads.
- In the live session, a failed installation is spoken with its reason.
- Linda says the volume or screen brightness percentage after you press their keys.
- On laptops whose camera reports its shutter, Linda says "Camera shutter open" or "Camera shutter closed" when you slide it while a program uses the camera. At other times, open **Check camera shutter** from app search. It turns the camera on for a few seconds and saves no picture.

## Braille

Plug in a USB braille display and it works: BRLTTY finds it, and Linda shows braille on it without a restart. Orca does the same at the login screen, and BRLTTY itself shows the text console. Pair a Bluetooth display first.

- Set the braille table and other options in Linda's settings, under Braille.
- The keys of the display scroll, route the cursor and type braille. BRLTTY's keys for arrows, Tab and Escape also work in programs.
- BRLTTY supports displays from most makers, such as Freedom Scientific, HIMS, HumanWare, Baum, Handy Tech and Orbit. [List of supported displays](https://brltty.app/details.html)
- If a device that is not a braille display stops working because BRLTTY takes it, run `sudo systemctl disable --now brltty`.

## Add-ons for Linda

Linda includes the [Serrebi Add-on Store](https://git.serrebiradio.com/serrebi/nvda-addon-mirror). Open it from Linda's menu, under Tools. One list has the official store, add-ons from their authors' releases and other catalogs, with a column that names the source. It has voice packs, older versions and favourites too. The official store is one menu item away.

## Dictation

Press **Alt+Shift+D**, talk, then press it again. The words are typed into the current window, copied to the clipboard and read back. The first use downloads a speech model of 190 MB. After that, dictation works offline. It understands English only. Recording stops after ten minutes.

## WiFi Settings

Open app search, type `wifi` and press Enter. **WiFi Settings** says whether you are connected, then lists nearby networks with their signal, security and whether they are saved. The connected network comes first. Use the arrows to review them.

- **Enter** connects to the selected network and asks for the password if needed. On the connected network, Enter disconnects. Saved networks reconnect without asking.
- **Alt+F** forgets a saved network. **Alt+R** refreshes the list. **Alt+W** turns Wi-Fi on or off.
- **Alt+S** opens the full settings of a saved network, or Network Connections for hidden networks and work or school sign-in.

A message tells you whether the connection worked or why it failed. WiFi Settings also works on the live USB, before you install.

## NextDNS

SerrebiOS looks up internet addresses through [NextDNS](https://nextdns.io/), encrypted. This blocks most ads, trackers and malicious sites in every program. It uses a NextDNS profile that the SerrebiOS project runs, with logs turned off. Where a network blocks NextDNS, or asks you to sign in first, that network's own DNS is used instead.

If a site does not open, turn NextDNS off to find out whether it is the cause. Local names, such as those of your router, still come from your network.

To turn NextDNS off:

```sh
sudo mkdir -p /etc/systemd/resolved.conf.d
sudo ln -sf /dev/null /etc/systemd/resolved.conf.d/50-nextdns.conf
sudo systemctl restart systemd-resolved
```

To turn it on again:

```sh
sudo rm /etc/systemd/resolved.conf.d/50-nextdns.conf
sudo systemctl restart systemd-resolved
```

To use your own NextDNS profile, copy the servers after `DNS=` in the systemd-resolved steps on the Setup page at [my.nextdns.io](https://my.nextdns.io/). Paste them as custom servers in [DNS Configuration](#dns-configuration), with spaces between them.

## DNS Configuration

Press the Windows key, type **DNS** and open **DNS Configuration**. The list says which service is in use and what each one blocks. It has 41 free services, starting with NextDNS and the SerrebiOS profile, then Cloudflare (1.1.1.1), Google, Quad9, OpenDNS, AdGuard, CleanBrowsing, CIRA Canadian Shield, DNS4EU and more. Custom is last. Several have family versions that block adult sites. Each service handles your lookups under its own privacy policy, and one far from you can be slower. Select a service and press **Enter**. All listed services are encrypted with DNS over TLS.

For your own servers, press **Alt+S**, type their IP addresses with spaces between them and press **Enter**. Servers typed this way are not encrypted. For DNS over TLS, add `#` and the server's name to each address, such as `94.140.14.14#dns.adguard-dns.com`.

Where a network does not reach the chosen service, that network's own DNS is used instead.

## Upgrade an existing installation

On an installed SerrebiOS 45 system, close the bundled apps and open MATE Terminal. If your installation predates the SerrebiOS repository, [set up the signed repository first](https://github.com/serrebidev/SerrebiOS-Repo-DNF#set-up-an-existing-fedora-45-desktop).

```sh
sudo dnf5 --refresh upgrade --repo=serrebios
sudo dnf5 install serrebios-desktop
```

This updates the desktop without reinstalling Fedora. Restart to load the new services. Continue using **Software Updates** for routine updates. The desktop package also brings in Fenrir, FastRoute, Whisper, Fauxdacious and OpenEVV as packages and turns off their old daily source-build timers, so an upgraded system needs no compiler for them. Linda uses its own update service. Existing personal Speech Dispatcher configuration files take precedence over automatic speech sync.

To also get the [bundled apps added to the image](../overlay/usr/local/share/serrebios/image-apps), run `serrebios-install-image-apps`. Review the package list before confirming. This can bring back apps you removed. It enables first-start downloads for Bitwarden, Discord, Edge, Signal, Teams and Zoom. Restart when finished.

For an existing account without Tor Browser, run `serrebios-torbrowser-setup "$HOME"` as your own user to download and verify the browser with the accessible profile. Skip this if you already have a Tor Browser profile. Follow the [Minecraft setup](minecraft.md) separately. Neither the game nor a Minecraft account is included.

If Orca and Linda both speak after upgrading, turn off Orca in your session's **Startup Applications**. This leaves the login screen reader enabled. New accounts already have this setting.

## Developer tools

Press the Windows key and type the app name, or use MATE Terminal. The first time you run a command, its launcher downloads the tool for your account. Wait for the terminal prompt and sign in with your own account when asked. No sign-in runs at desktop startup.

- **Claude Code** uses `claude`.
- **OpenAI Codex** uses `codex`.
- **Muse Code** from Meta uses `muse`.
- **muse.ai** uses `muse-cli` or `musecli`. It is a separate service from Muse Code.

GitHub CLI (`gh`), ripgrep (`rg`) and `socat` are installed. Other first-use commands include `claudio`, `rtk`, `freebuff`, `firecrawl-mcp`, `brave-mcp` and `brave-devtools`. Configure API keys in your own account. Run `tty-clock` to install it in the Arch container on first use.

## App Store and Software Updates

Open **App Store** from the MATE menu. Use Ctrl+Page Up and Ctrl+Page Down to move between tabs, or use these shortcuts.

- **Home, Alt+F**. Type a package name or keyword and press Enter. Search shows up to 100 matches per source.
- **Browse, Alt+B**. Choose one of 19 categories with the arrow keys. Press Alt+L to list featured apps available from the enabled sources. Use Home to search beyond these lists.
- **Installed, Alt+D**. Type part of an app name or leave the field blank for all apps. Press Enter to hear the first match. Use the arrows to choose an app. Press Enter again to review removal. Cancel is selected by default. Check the full list of affected packages in the terminal before confirming. Alt+N returns to the name field and Alt+R refreshes the list.
- **Updates, Alt+C**. Opening this tab checks for updates. Alt+C checks again. The **Software Updates** launcher opens this tab directly.
- **Drivers, Alt+V**. Lists this PC's hardware and its drivers. See [Drivers](#drivers).

Installed lists desktop apps and Flatpaks. Several shortcuts may share a system package. Removing that package removes all its shortcuts. System Flatpaks and apps managed separately by SerrebiOS are listed for reference.

Use Up and Down to hear each result and its source. On Home and Browse, Enter reviews the selected app for installation. On Updates, Enter or Alt+U reviews **all updates from the sources with results**. If both have updates, the system upgrade runs first. Flatpak follows only if the first command succeeds. Each package manager asks for confirmation separately.

All sources start enabled. Alt+Y toggles system packages, Alt+P toggles **Flatpak (Flathub)** and Alt+O toggles **Snap (Snap Store)**. Keep at least one selected. The first Flatpak search or category listing adds Flathub to your account. Flatpak updates cover apps and runtimes installed for you or for the whole system.

Flatpak apps use the desktop accessibility service for Linda. Open the app and press Tab to hear the controls. Individual apps still need to provide accessible names and keyboard navigation.

Beta versions are in the same store. **Flathub Beta** is a second Flatpak remote whose apps are beta builds; their results say "Flathub beta", and Thunderbird Beta is one of them. Mozilla's own repository is set up for the system and inside the Debian and Ubuntu programs, and it carries the Firefox channels the distributions do not package: Beta, Developer Edition, Nightly and ESR. A snap that publishes a beta channel shows that channel as its own result when a search names it, and choosing it installs from that channel. Search results put the application itself first; its language packs, dictionaries and add-ons follow below it, unless the search asks for those. To find the Thunderbird channels: search `thunderbird` for the stable release, `thunderbird beta` for Beta, and `thunderbird daily` for Daily (the repositories also call Daily "nightly"; either word finds it, from the Arch AUR).

MATE Terminal asks for your administrator password if needed. Read the proposed changes and disk space requirements before confirming. Press Enter when finished to close the terminal. Check again to refresh the list.

The live USB supports browsing only. Install SerrebiOS and restart to change packages. Automatic system package updates remain enabled on installed systems. Linda and other separately managed apps keep their own update timers. Check Flatpak updates manually.

## Remove Applications

Open **Remove Applications** from the MATE menu. It lists what is installed from every source the App Store knows: system packages, Flatpaks, Debian, Ubuntu, Arch, the Arch AUR, and Snap. Each line names its source. The list opens on **Applications** (Alt+A): desktop applications, Flatpak apps and application snaps only, with no libraries, runtimes or system pieces. **All packages** (Alt+P) shows everything, including those pieces. Type part of a name after **Name** (Alt+N) to shorten the list. Move with the arrow keys and press Space to check or uncheck an app. **Remove checked apps** (Alt+V) removes everything checked in one go. MATE Terminal asks for your administrator password if needed, removes the apps one by one, and the window then says and shows what was removed and what failed, with the reason. Alt+R reads the list again.

Every package can be removed this way, including the apps SerrebiOS downloads after the first startup, such as Bitwarden, Discord, Microsoft Edge, Signal and Portal for Teams. A removed app stays removed: nothing downloads it again. A few packages that Fedora itself protects, such as the boot loader and the package manager's own pieces, refuse removal. Remove Applications reports those as failed, with Fedora's reason, instead of hiding them.

## Debian programs

On an installed system, type `apt-get install NAME` in MATE Terminal, or open **Debian Terminal** from app search. The first use asks to set up Debian, which downloads about 400 MB. Programs you install then appear in app search with **(Debian)** after their names, and Linda reads them like other programs.

- `apt-get`, `apt`, `apt-cache` and `apt-mark` work as on Debian, with or without `sudo`. `apt-get source NAME` downloads source code.
- Press Enter on a downloaded `.deb` file in Caja to install it.
- `debian` opens a Debian command line. `debian COMMAND` runs one Debian command.
- Debian stable is set up with main, contrib, non-free, non-free-firmware, updates, security and backports, all with source code. Popular outside repositories are added through Debian's `extrepo`, such as Google Chrome, Microsoft Edge, Visual Studio Code, Signal, Slack, Spotify, Steam, Docker, WineHQ, Mozilla and Deb Multimedia. Mozilla's repository carries the Firefox Beta, Developer Edition, Nightly and ESR packages. When Debian also has a package, Debian's version is used. `apt-get install -t trixie-backports NAME` installs the newer one from backports.
- Debian runs in a Distrobox container, so it cannot replace Fedora's packages. It shares your home folder, so its programs can read and change your files. Drivers and system services still come from Fedora.
- Once a day, SerrebiOS updates everything in Debian: your programs and the system parts below them. **Software Updates** does it right away.
- To remove Debian and every program in it, run `distrobox rm debian`.

## Ubuntu programs

On an installed system, type `ubuntu-install NAME` in MATE Terminal, or open **Ubuntu Terminal** from app search. The first use asks to set up Ubuntu, which uses about 1 GB of disk space. Programs you install then appear in app search with **(Ubuntu)** after their names, and Linda reads them like other programs.

- `ubuntu-install NAME` installs from Ubuntu. `ubuntu` opens an Ubuntu command line. `ubuntu COMMAND` runs one Ubuntu command. Inside Ubuntu, `sudo apt-get` works as usual for everything else, such as removing a program with `sudo apt-get remove NAME`.
- Ubuntu 24.04 LTS is set up with main, restricted, universe and multiverse, including updates, security and backports, all with source code. Mozilla's own repository is added as well, for the Firefox Beta, Developer Edition, Nightly and ESR packages Ubuntu does not carry; its signing key is checked against Mozilla's published fingerprint during setup, and the repository is skipped if the key does not match.
- Ubuntu runs in a Distrobox container, so it cannot replace Fedora's packages. It shares your home folder, so its programs can read and change your files. Drivers and system services still come from Fedora.
- Ubuntu programs use SerrebiOS's accessibility and speech. A program's windows register with the same accessibility service as SerrebiOS's own programs, so Linda reads them, and speech from inside Ubuntu goes through SerrebiOS's speech-dispatcher with Linda's voice and Linda's speech settings, not a voice or speed of its own, and follows them when you change them. A program still has to be accessible itself: one with no labels or no keyboard support stays silent, as it would on SerrebiOS itself.
- Once a day, SerrebiOS updates everything in Ubuntu: your programs and the system parts below them. It also takes the updates that Ubuntu offers to a part of its users first. **Software Updates** does it right away.
- To remove Ubuntu and every program in it, run `distrobox rm ubuntu`.

## Arch programs

Arch is on, like Ubuntu and Debian. Nothing of Arch is downloaded until you first use it: type `arch-install NAME` in MATE Terminal, or open **Arch Terminal** from app search, and the first use asks to set up Arch, which uses about 2.2 GB of disk space. Programs you install then appear in app search with **(Arch)** after their names, and Linda reads them like other programs.

- `arch-install NAME` installs from Arch's official repositories: core, extra and multilib. `aur-install NAME` installs from the AUR, the Arch community repository, using a helper called yay. `archlinux` opens an Arch command line. `archlinux COMMAND` runs one Arch command.
- AUR packages are recipes the community publishes, built on your own PC when you install them. yay shows what a recipe will do before it builds. Read those prompts as you would any install prompt.
- Arch programs use SerrebiOS's accessibility and speech, the same way Ubuntu programs do: windows register with SerrebiOS's accessibility service, and speech from inside Arch speaks through SerrebiOS's speech-dispatcher with Linda's voice and Linda's speech settings, and follows them when you change them.
- Once a day, SerrebiOS updates everything in Arch: your Arch and AUR programs and the system parts below them. **Software Updates** does it right away.
- To turn Arch off, run `serrebios-disable-arch`. Its install commands stop working and its programs stop updating. To turn it back on, run `serrebios-enable-arch` or open **Turn on Arch programs** from app search; it does not need setting up again. To remove Arch and every program in it, run `distrobox rm arch`.

## Snap programs

Snap is on, like the other sources. Type `sudo snap install NAME` in MATE Terminal, or install from the **Snap (Snap Store)** source in the App Store. The first install also downloads the pieces snapd itself needs. Programs you install appear in app search, and Linda and Orca read them like other programs.

- `snap find NAME` searches the Snap Store. `snap list` shows your snaps. `sudo snap remove NAME` removes one.
- Snap programs use SerrebiOS's accessibility and speech, the same way Ubuntu programs do. A desktop snap connects its desktop interface by itself when it is installed, and that connection is what lets its windows register with SerrebiOS's accessibility service and its speech reach SerrebiOS's speech-dispatcher, with Linda's voice and Linda's speech settings. A program still has to be accessible itself: one with no labels or no keyboard support stays silent, as it would on SerrebiOS itself.
- Snaps update themselves. snapd checks the Snap Store several times a day and refreshes every snap on its own, whether you installed it or it came with another snap. That is snapd's own design. Software Updates also lists snap updates that are waiting, and choosing them refreshes those snaps right away.
- A few snaps ask for classic confinement, which means they run without the snap sandbox. App Store results mark them "classic confinement", and the App Store leaves those to you: read snap's own explanation in the terminal, then run `sudo snap install --classic NAME` yourself if you want that snap anyway.

## Drivers

SerrebiOS includes the drivers and firmware Fedora and RPM Fusion offer for common PCs, printing and scanning, and the usual VPN types. Every RPM Fusion repository for stable packages is enabled, Free and Nonfree, including both Tainted ones and the source code of each. Their testing and debug repositories are listed but turned off. To download a package's source code, run `dnf5 download --srpm` followed by its name.

Open app search, type `drivers` and press Enter, or press **Alt+V** in the App Store. The list shows each device and its driver, with problems and available updates first. Use the arrows to review it.

- **Enter** or **Alt+U** installs missing drivers, updates the others and checks for new firmware for the PC itself. MATE Terminal shows each step and asks before changing anything.
- **Alt+H** checks the hardware again.

The installer does this by itself at its last step, **Running post-installation scripts**. If you are online, it downloads the drivers your PC needs. For an NVIDIA card, that is NVIDIA's own driver in the series that supports it, and this step then takes several minutes longer. The installed system checks again a few minutes after startup and once a day, so a PC that was offline gets its drivers later. Restart after that to use a new NVIDIA driver. Until then the card uses nouveau. Installed drivers update with the daily system updates. BIOS and other device firmware is only updated when you choose it here. To turn off automatic installation, run `sudo systemctl disable --now driver-install.timer`.

Secure Boot blocks NVIDIA's driver, the Sound Blaster AE-9 driver and Broadcom's Wi-Fi driver. Turn it off in the firmware settings to use them, before you install if you can. With Secure Boot on, NVIDIA cards stay on nouveau. The Broadcom driver is in the image and loads only for cards that need it.

A Goodix fingerprint reader with ID `27c6:550a`, found in some Lenovo laptops, gets its driver from a [third-party repository](https://copr.fedorainfracloud.org/coprs/antiderivative/libfprint-tod-goodix-0.0.9/). To use it, run `fprintd-enroll`, then `sudo authselect enable-feature with-fingerprint`.

On a Lenovo laptop, open **Lenovo Vantage** from app search. It can stop charging at about 80 percent to spare the battery, power USB devices while the laptop sleeps, and change the fan mode, the power profile and Fn Lock. It shows only the settings your laptop has, and asks for your password when it opens. On an installed system without it, run `sudo dnf5 install serrebios-vantage`.

If Drivers reports a hidden disk, Intel RAID mode keeps an NVMe disk out of reach of Linux and of the SerrebiOS installer. Change the storage mode from RAID or RST to AHCI in the firmware settings. A Windows installation on that disk can stop starting after this change, so prepare Windows for AHCI and back up first.

Tailscale is included and its service runs from the start. Tailscale is a private network that connects your own computers as if they were on the same network at home. Nothing joins a network until you sign in: run `tailscale up`, open the sign-in link it shows, and sign in with your Tailscale account. To leave the network again, run `sudo tailscale down`.

WireGuard is included. WireGuard is a private tunnel that connects this computer to another network or to a VPN service, using a small config file the other side gives you. Nothing is connected until you add a tunnel: import the config as a new WireGuard connection in Network Settings, or save it in `/etc/wireguard` and start it with `sudo wg-quick up name`, replacing name with the config's name. Stop it again with `sudo wg-quick down name`.

## Sound Blaster AE-9

The kernel's own driver does not support this card and can freeze the PC. The image includes the [third-party AE-9 driver](https://github.com/3xHelix/SbAe9-Drv) and keeps the kernel's driver away from the card. The AE-9 stays silent until you add Creative's firmware, which SerrebiOS cannot redistribute. Use another sound output for the live USB and the installation.

1. Turn off Secure Boot in the firmware settings. It blocks this driver and the NVIDIA driver.
2. Install SerrebiOS and start the installed system.
3. Open **Drivers** from app search and press Alt+U. After the updates, Creative's download page opens.
4. Read Creative's terms and press the **Agree** link. Save the file in Downloads. The terminal continues by itself and installs the firmware without running Creative's installer.
5. Shut down, switch off the power supply for 30 seconds, then start the PC. A restart is not enough.

Sound starts on the card's speaker jacks. Hold the knob on the control module for two seconds to switch between speakers and headphones.

## Telegram, Zoom and Bitwarden

Telegram Desktop is included. Zoom's licence does not allow copies in the image, so an installed system downloads it from Zoom a few minutes after it first goes online. Zoom then appears in app search and updates itself hourly while closed. Using Zoom means accepting its terms. To prevent the download, run `sudo systemctl disable --now zoom-update.timer`.

Bitwarden is downloaded from Flathub in the same way, once, and Software Updates keeps it current. To prevent this, run `sudo systemctl disable --now bitwarden-install.timer`.

Discord is downloaded from Flathub in the same way, once, and Software Updates keeps it current. To prevent this, run `sudo systemctl disable --now discord-install.timer`.

Microsoft Edge is downloaded from Flathub in the same way, once, and Software Updates keeps it current. To prevent this, run `sudo systemctl disable --now edge-install.timer`.

Google Chrome is included as a system package, next to Brave, and Software Updates keeps it current. Chrome only shows its windows and pages to a screen reader when it is told to, so SerrebiOS ships its own Chrome menu entry, in `/usr/local/share/applications`, that starts Chrome with its accessibility turned on. Linda reads Chrome through that entry, and Chrome updates do not remove it.

Signal is downloaded from Flathub in the same way, once, and Software Updates keeps it current. To prevent this, run `sudo systemctl disable --now signal-install.timer`.

Microsoft no longer makes a Teams app for Linux. Portal for Teams, a community app that wraps the Teams web app, is downloaded from Flathub in the same way, once, and Software Updates keeps it current. To prevent this, run `sudo systemctl disable --now teams-install.timer`.

## Tor Browser

Tor Browser is included and ready to use: open **Tor Browser** in app search. The browser itself is already downloaded, and Tor Browser keeps it current. It is set up for a screen reader: accessibility is fully on, the security level is Standard, animation is off, and it connects to Tor by itself when it opens, with no first-run screen to work through.

Nothing Tor starts with the computer. There is no Tor service running in the background, and Tor Browser's own tor runs only while the browser is open.

## Serrebi apps

In **App Store**, open **Browse**, select **Serrebi apps** and press Alt+L. Keep **System packages** selected. Choose an app and press Enter to review installation. The [DNF catalog](https://dnf.serrebiradio.com/) lists package names for terminal users.

Find **FastGH** by masonasons in app search or run `fastgh`. On new installations, DNF updates FastGH, FastEdit, FastPlay and FastSMRW with the system.

For accessible Minecraft Java setup, see [United Minecraft and Linda](minecraft.md).

## Cloud storage

In Caja, press Shift+F10 and choose **Cloud storage**. SeaDrive, Dropbox and OneDrive open a local folder or offer setup after installation. **iCloud in browser** opens Apple's website. You can also find these entries in app search.

To share, press Shift+F10 on one file or folder in SeaDrive, Dropbox or OneDrive and choose **Copy share link**, or **Copy download link** for a file. Anyone with the link can open the item. The item must have finished uploading. A work or school account can forbid such links, and you then hear the reason. For iCloud, share from its website.

- **SeaDrive** mounts your libraries at `~/SeaDrive` when connected. A link an item already has is used again.
- **Dropbox** downloads its sync engine on first setup. The default folder is `~/Dropbox`.
- **Rclone Manager** lists cloud accounts, called remotes. Press Alt+C for **Configure**. In the terminal, type `n`, choose a name, then follow rclone’s prompts for your provider. Type `q` at the main menu to return. Choose a remote and press Alt+O to open it in Caja under `~/Cloud`. Changes affect the remote. Wait for uploads to finish and close files before pressing Alt+D to disconnect. Alt+F refreshes the list. Closing the manager leaves connections open until you disconnect or sign out.
- **OneDrive** uses the Linux command-line client. Follow the terminal instructions to sign in. Paste the full redirect URL only into the requesting terminal. Type `yes` to enable two-way sync now and at login. The default sync includes all files in `~/OneDrive`. Changes and deletions can propagate both ways. To stop automatic syncing, run `systemctl --user disable --now onedrive.service`.

If you choose a custom folder, open it in Caja and press Ctrl+D to bookmark it.

## iCloud

- Open **iCloud** from app search for Drive, Photos, Notes, Reminders and other web apps. [Apple's list of iCloud web features](https://support.apple.com/en-us/105119)
- For local mail, calendars and contacts, in Evolution choose **File**, **New**, **Collection Account** and look up your iCloud email address. When Evolution asks for a password, enter an app-specific password from your Apple Account. For manual discovery, use `https://caldav.icloud.com` for calendars and `https://contacts.icloud.com` for contacts. [Evolution setup](https://discourse.gnome.org/t/gnome-settings-carddav-caldav-icloud-account/22859/7) · [Apple app-specific passwords](https://support.apple.com/en-us/102654)
- For a local Drive mount, SerrebiOS includes rclone's iCloud Drive backend. It uses Apple two-factor authentication and needs sign-in again when the trust token expires. Encrypt the rclone configuration before storing an Apple Account password. [rclone iCloud Drive setup](https://rclone.org/iclouddrive/) · [rclone configuration encryption](https://rclone.org/commands/rclone_config_encryption/)
- Apple Passwords can transfer selected passwords and passkeys into Bitwarden on iOS 26 or later. In Apple Passwords, choose **Export Data to Another App**, then **Bitwarden**. Open the same Bitwarden vault on SerrebiOS. Future changes in Apple Passwords require another transfer or a switch to Bitwarden on both devices. [Bitwarden's Apple Passwords import instructions](https://bitwarden.com/help/import-from-safari/)

## Programs from Sona

These come from [Sona Linux](https://sona-linux.sourceforge.io/), by chasecichorz on GitHub. They are packages in the SerrebiOS DNF repository, so **Software Updates** keeps them current like the other apps. Open them from app search. No Sona games are included. Linux Game Manager and Audiogame Manager install games on request.

- **Sona Media Center** plays radio, podcasts, music, audiobooks and CDs.
- **Postroom** is a mail program. Evolution still opens mail links.
- **Sona MUD** plays text adventures on MUD servers.

## Audio games

No games are included. **Linux Game Manager** installs games made for Linux, and **Audiogame Manager** installs Windows audio games. Some of these are commercial or have their own terms.

## Steam, Lutris and Battle.net

Steam and Lutris are in app search, but they are not in the image. The first time you start one, a terminal installs its package, and later starts open it directly. This first start needs an internet connection and only works on an installed system, not in the live session. Blender and Godot work the same way. Games you buy or install are yours to download, and each game still has to work on Linux, on its own or through Steam's or Lutris's compatibility tools.

Steam's desktop program is a Chromium window, and its screen reader support on Linux is only partial. The workable way to use it is to start it from MATE Terminal with its accessibility forced on:

```sh
steam -cef-force-accessibility
```

Then use Big Picture mode, which Valve points screen reader users to. Steam's built-in screen reader is only on SteamOS, not in the Linux desktop program. Buying games and other account tasks are easier on the [Steam website](https://store.steampowered.com/) in a browser.

Lutris is a launcher for games from other places, and for Windows games run with Wine. SerrebiOS already includes Wine and Winetricks, and Fedora's Wine is built with the staging patches. Installing Steam also brings in the 32-bit Mesa and Vulkan libraries those Windows games need.

Battle.net is not included. It runs under the same Wine, in the games prefix at `~/.local/wine64`, the prefix Audiogame Manager uses. Do not use `~/.wine` for games: that prefix belongs to Linda.

To install Battle.net and Hearthstone:

1. Download `Battle.net-Setup.exe` from [battle.net](https://www.battle.net/).
2. Run it in the games prefix from MATE Terminal: `WINEPREFIX=~/.local/wine64 wine ~/Downloads/Battle.net-Setup.exe`
3. When the install finishes, close the sign-in window without signing in. Start Battle.net again and sign in then.
4. Install Hearthstone from inside Battle.net. It goes into the same prefix. Signing in and downloading the game, about 10 GB, are your own steps.

If the sign-in window comes up blank, add `WINE_SIMULATE_WRITECOPY=1` in front of the command you run it with.

The included `serrebi-hearthstone-access` helper downloads the community accessibility patch when you run it. Use `serrebi-hearthstone-access apply` after installing Hearthstone and after game updates. The patch itself is a separate download. Speech in the game under Wine has not been verified.

For the full walkthrough, from installing the three packages to applying the patch and fixing a broken Battle.net, see [Hearthstone](hearthstone.md).

## Windows programs

When you first open Windows Notepad, wait for **Starting Notepad** to close. Wine prepares its new profile in the background. You do not need to press Enter. On an installed system, this preparation can also happen at login.
