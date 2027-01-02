# SerrebiOS user guide

This is the full manual for SerrebiOS: every feature, key and setting, each under its own heading, so jump around by heading and skip what you don't need. For the short version, see the [README](../README.md).

## Boot and install

You need a USB drive of at least 16 GB. Check the ISO against its SHA-256 file first, then write it in raw or DD mode. That erases the USB drive, so make sure you picked the right one.

- **Fedora Media Writer** and **balenaEtcher** always write that way, so there's nothing to choose.
- **Rufus** may ask how to write the image. Pick **DD image**, not the ISO mode it suggests. On most computers a stick made in ISO mode stops before the start menu.
- **Ventoy** works too: just copy the ISO to the stick. Images before 45.20261223.2 need Ventoy 1.1.18 or newer. With an older Ventoy they stay on the SerrebiOS logo forever and never talk. That's the first thing to check if an older image won't start for you. If your computer has Secure Boot on, use the newest Ventoy with any image: 1.1.17 stopped at a black screen in my test, and 1.1.19 worked.

Speech starts by itself, usually within a minute or two of the start menu. A slow USB drive takes longer. If you hear nothing after five minutes, write the stick again with one of the first two tools, and if that doesn't help, please [open an issue](https://github.com/serrebidev/SerrebiOS/issues) with your computer's model and the tool you used.

The first boot entry, Start SerrebiOS, starts by itself after ten seconds. The second one checks the media first. The live session doesn't change your internal disks, so have a look around for as long as you like.

When you're ready, choose Install SerrebiOS on the desktop. The installer opens in Firefox, and nothing is written until you confirm it there. Choosing the whole disk erases Windows and everything else on it, so back up first.

From the next ISO on, the installer also gives the serial number and the partitions of each disk, with their labels. A space in a label can appear as an underscore, so `My Data` is `My_Data`. With more than one disk it chooses none for you: press **Change destination** and check the right one. After the review page, one last question names the disks that will be erased and the disks that stay untouched. **Cancel** has the focus, and nothing is written before you choose **Yes, erase and install**. Tip: give your data partition a clear label in Windows first.

Is there a second disk with your data? After the installation, open [Data Disks](#data-disks) to connect it at every startup.

Installing next to Windows? The installer can warn that `/boot/efi` is less than 500 MiB. That's only a recommendation: press Next again to continue. Don't format or delete the existing EFI partition — Windows needs it to start.

Ctrl+Super+Arrow switches workspaces, which leaves Ctrl+Alt+Arrow to Linda for navigating tables. NVIDIA cards use the open nouveau driver in the live session.

## Cheat sheet

Open **SerrebiOS Cheat Sheet.txt** on the desktop or search for **Cheat Sheet**. It opens in Pluma, by itself only the first time you log in. Press Ctrl+F to find a word, F3 for the next match and Ctrl+Home to return to the start.

## Data Disks

Open **Data Disks** from app search to connect a second disk or partition at every startup. The list gives the label, size, format, model and serial number of each one. Choose one with the arrow keys, press Alt+C for **Connect at every startup** and enter your password. The disk is then in `/media`, in a folder with its label, and in Caja's side pane. The computer also starts normally when the disk is missing.

Alt+D stops connecting it at startup. Nothing on the disk is erased or formatted either way. Alt+O or Enter opens a disk in Caja. Other accounts on this computer can read a Windows disk that you connect this way.

If Windows was not shut down completely, you can only read its disks. Turn off Fast Startup in Windows and shut it down again. Encrypted partitions and USB sticks are not listed.

## USB sticks and disks

USB sticks sleep after 30 seconds without use and external USB disks after 5 minutes, so they stay cooler and use less power. They wake up by themselves when a program needs them, and a disk with a motor then takes a few seconds. You still have to eject a stick before you pull it out. The disk SerrebiOS runs from never sleeps this way.

If a stick or disk disconnects by itself, turn this off with this command and restart: `sudo touch /etc/udev/rules.d/91-serrebios-usb-sleep.rules`

## App search and power

This is the quickest way to open anything. Tap and release either **Windows key**, or press **Alt+F3**. Type an app name such as `pluma` and press Enter to launch the first match. Not sure it's the right one? Press Down to hear the first result, then use the arrows to choose another. When no app matches, Enter [searches the web](#search-the-web) for what you typed. Escape closes search. Holding the Windows key with another key still works for shortcuts.

Press **Tab** to move past the results to **Folders**, then **Power**. Folders lists Home, Downloads, Documents, Music, Videos, Pictures and Desktop. Use the arrows and press Enter to open one in Caja. Alt+O jumps straight to Folders.

Press Enter on **Power**, or Alt+P from anywhere in app search, to choose Sleep, Hibernate, Hybrid sleep, Log out, Restart, Shut down or [Change boot option](#change-boot-option). Apps with unsaved work can ask you to save before logging out, restarting or shutting down. Hibernate and Hybrid sleep need a swap partition and Secure Boot turned off. Without those, they're marked unavailable.

## File Search

Press **Windows+F** or **Windows+S** to find files and folders by name, as Everything does on Windows. Type a part of the name. The results come while you type, and Linda says how many there are and reads the first one.

- Several words must all match, in any order. `*.mp3` finds one kind of file. With a slash, as in `music/live`, the folder counts too.
- **Down** moves to the results. Each one says its name, folder, size and date. **Up** on the first one goes back to typing.
- **Enter** opens the file. **Ctrl+Enter** shows it in its folder in Caja. **Ctrl+C** copies its path. The context menu has the same choices.
- **Escape** closes the window.

Your home folder and connected disks are read again when you open the window, or when you come back to it after a minute. **F5** does it right away. The first time takes a few seconds. System files come from an index that is renewed once a day on AC power. Cloud folders that are only connected, such as Google Drive, are left out.

Network shares are searched too, such as those of a NAS. Connect to the share in Caja first: press **Ctrl+L**, type `smb://` and the name of the server, and open the share. File Search finds it the next time you open its window. Linda says when it reads the names there for the first time and when it is done. A large NAS can take some minutes, and you can search everything else meanwhile. Shares are read again when you open the window if ten minutes have passed, and **F5** does it right away. The list says the server and the share, as in `nas/music`. Only connected shares are searched, so open yours again after a restart. Shares that the system mounts itself, over SMB or NFS, work the same way.

File Search looks at names only. To search inside files, open **MATE Search Tool** from app search.

## Windows shortcuts

If you're coming from Windows, your fingers already know most of this. The list follows [LinDeck](https://github.com/aaron-gh/LinDeck), and you can change most of it in **Keyboard Shortcuts**, in the Control Center.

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

- **Tab** on the desktop moves to the Super button, then to the running apps, the system tray and back to the desktop. **Shift+Tab** goes the other way. Left and Right move within each. Enter on Super opens app search.
- **Windows+T** and **Windows+Shift+T** move through the running apps.
- **Windows+B** moves to the system tray.
- **Windows+1** to **Windows+9**, and **Windows+0** for the tenth, start a program or switch to its window. The launchers on the panel come first, then other open programs. Add Shift to start another copy.

Programs and tools:

- **Windows+E** opens Computer in Caja.
- **Windows+R** opens Run.
- **Windows+F** or **Windows+S** opens [File Search](#file-search).
- **Windows+I** opens the Control Center. **Windows+U** opens Assistive Technologies.
- **Windows+Pause** shows system information. **Ctrl+Shift+Escape** opens System Monitor.
- **Ctrl+Alt+T** opens MATE Terminal.
- **Windows+C** casts the whole computer to a TV or speaker. **Windows+W** casts one window. See [Casting](#casting).
- **Windows+O** reads the text in the picture of the active window. See [Windows that say nothing](#windows-that-say-nothing).
- **Windows+L** locks the computer.
- **Ctrl+Alt+Delete** offers Lock Computer, Log Off, Shut Down, Change Password and Task Manager.
- **Print Screen** copies the screen to the clipboard as a picture. **Alt+Print Screen** copies the active window.

Ctrl+Alt+Escape still moves between the panels. Ctrl+Alt+Tab used to do that too, but now it opens the window list.

On laptops such as the Lenovo IdeaPad Slim 3 15IRU8, Windows+Fn+Up and Windows+Fn+Down change the volume, and Windows+Fn+Left and Windows+Fn+Right change the screen brightness. The brightness you choose stays after a restart, and on battery it is kept separately from the one on the charger unless you go above that. On that laptop, the right Control key is the Applications key, which opens the context menu.

### Windows that say nothing

When a window has no text that a screen reader can find, such as a stuck game installer, press **Windows+O**. [OCRdesktop](https://github.com/chrys87/ocrdesktop) takes a picture of the active window and opens the text it finds in it. That takes a few seconds. You can click on a word there too, with the choices in its menus. Close it with Alt+F4 or Ctrl+Q; Escape does nothing. It recognizes English, and it can misread text.

## Speech and spoken messages

Linda starts with ReLoq C for new users. Press Linda+Ctrl+S to choose another synthesizer. New audio outputs start at 70% and microphones at 31%, and WirePlumber remembers whatever you change them to.

To change the voice for apps that use Speech Dispatcher, open **Speech Dispatcher Voice** from app search. Choose **Use eSpeak NG**, then log out and back in. Open it again to switch back to **ReLoq C**. This choice stays in your account when Linda's settings change. It leaves Linda, the login screen and other accounts alone. Apps that choose their own synthesizer keep using it.

Only Linda speaks in your session. Orca speaks only at the login screen, and nothing starts it once you're signed in, so you never get two voices reading the same program at once. That goes for programs in the Debian, Ubuntu and Arch containers too: they get no screen reader of their own, because Linda reads them.

- Programs that don't choose their own voice or speed, including those in the Debian, Ubuntu and Arch containers, use Linda's speech settings. Change Linda's and theirs follow. So do Windows programs with a voice of their own (SAPI), in the default Wine folder and in Audiogame Manager's. This works while Linda uses ReLoq C, her usual synthesizer.
- Lost speech? **Ctrl+Alt+N** starts Linda, or restarts it if it stopped talking.
- Sound coming out of the wrong place? **Ctrl+Alt+S** moves speech and other sound to the next sound output and says its name.
- If the desktop's accessibility service stops, it's started again together with your screen reader.
- The battery level is spoken at 10 and at 3 percent while the PC isn't charging. See [Laptops and battery](#laptops-and-battery).
- Bluetooth pairing codes are spoken and open in a window that your screen reader reads. See [Bluetooth](#bluetooth).
- In the live session, a failed installation is spoken with its reason.
- Linda says the volume or screen brightness percentage after you press their keys.
- On laptops whose camera reports its shutter, Linda says "Camera shutter open" or "Camera shutter closed" when you slide it while a program uses the camera. At other times, open **Check camera shutter** from app search. It turns the camera on for a few seconds and saves no picture.

## Login screen

Orca reads the login screen, and it should sound like home. SerrebiOS copies the ReLoq C settings of whoever changed Linda's settings last, matches Orca's speed and pitch to them, and copies your sound volume. This happens at startup and after you log out.

The volume there never goes below 70 percent and is never muted, so you can't lock yourself out by turning the sound down. Braille works there too.

## Bluetooth

When a device wants to pair, SerrebiOS says its name and code and opens a normal window with Yes and No buttons. MATE's own version is a notification whose buttons a screen reader can't reach, so I replaced it. Nothing is paired unless you choose Yes. After that, the device can reconnect by itself.

To pair something yourself, open **Bluetooth Pairing** from app search. It's a program from Sona Linux.

- **Pair a new device** makes this computer visible for 3 minutes, so you can pair from the other device. The button is **Get ready to pair**.
- **Pair headphones, keyboards, mice and braille displays** is for when you start from this side. Choose the kind of device, put it in pairing mode and choose **Search for devices**. Pick it in the list and press Enter. **Forget this device** removes one.
- **Play sound on this computer again** brings all sound, your screen reader included, back from the headphones to the computer's own speakers.
- **Your phone on this computer** shows an iPhone's or Android phone's screen here and lets you control the phone from this keyboard. While the phone keyboard is on, press F1 for help and F12 to leave. An iPhone comes in over AirPlay: open Control Center on it, choose Screen Mirroring and pick this computer. An Android phone needs USB debugging or wireless debugging turned on, and the window explains how.

**How to use this** and **How to pair devices**, in the same window, explain each step.

## Braille

Plug in a USB braille display and it works. BRLTTY finds it, and Linda shows braille on it without a restart. Orca does the same at the login screen, and BRLTTY itself shows the text console. A Bluetooth display needs pairing first.

- Set the braille table and other options in Linda's settings, under Braille.
- The display's own keys scroll, route the cursor and type braille. BRLTTY's keys for arrows, Tab and Escape also work in programs.
- BRLTTY supports displays from most makers, such as Freedom Scientific, HIMS, HumanWare, Baum, Handy Tech and Orbit. Not sure about yours? Here's the [list of supported displays](https://brltty.app/details.html).
- BRLTTY sometimes grabs a device that isn't a braille display. If something stops working because of that, run `sudo systemctl disable --now brltty`.

## Add-ons for Linda

Linda includes the [Serrebi Add-on Store](https://git.serrebiradio.com/serrebi/nvda-addon-mirror). Open it from Linda's menu, under Tools. It puts the official store, add-ons from their authors' releases and other catalogs in one list, with a column that tells you where each one comes from. You'll find voice packs, older versions and favourites there too. The official store is still one menu item away.

## Dictation

Press **Alt+Shift+D**, talk, then press it again. Your words are typed into the current window, copied to the clipboard and read back to you.

The first press downloads a speech model of about 190 MB. Wait for the ready message, then press Alt+Shift+D again to start recording. After that, dictation works offline, and what you say stays on your computer. It understands English only, and recording stops after ten minutes.

## Transcribe Audio

**Transcribe Audio** turns a recording or video into text with Whisper. Open it from app search. It works on your computer, and your recordings are not sent anywhere.

1. Choose the file. Anything FFmpeg can read works, such as MP3, M4A, WAV, MP4 and MKV.
2. Choose the language, or leave **Find out by itself**. Whisper knows 100 languages.
3. Choose a model. Each one downloads once. **Small** suits most computers. **Large turbo** makes fewer mistakes and is best with a graphics card.
4. Press **Start**. Linda says when it is done, and the text is in the window. Correct it there if you like, then save or copy it.

- **Work on** lists your graphics cards by name. NVIDIA, AMD and Intel all work, through Vulkan and the normal drivers. In a laptop with two, the one with its own memory is chosen. If the card runs out of memory, the work starts again on the processor. The window says which one did it.
- **Show and save as** switches between plain text and subtitles with times, SRT or VTT.
- **Translate to English** works with every model except Large turbo.

Whisper can mishear, and it sometimes invents words where there is only music or silence. Check anything important.

## System Sounds

SerrebiOS plays a sound when you log in, when you log out, restart or shut down, and when a USB device is connected or disconnected. Open **System Sounds** from app search to change them.

- **Sound pack** chooses the pack. This also changes MATE's own sounds. **Ocean**, from KDE, is the default. SerrebiOS Bright and SerrebiOS Warm are made for SerrebiOS. Arcade, Coffee House, Country, Orchestra and Woodland come from Sona Linux. If you ever chose a pack in MATE's Sound Preferences, that one stays until you change it here.
- **Add Windows sounds from your Windows disk** makes a Windows pack. Connect the disk first, for example by opening it in Caja. If it isn't found, a window asks for it.
- **Add Mac sounds from a folder** makes a Mac pack from the Mac's alert sounds, such as Glass, Hero and Submarine. On the Mac, copy the folder Sounds from System, Library to a USB stick, and connect it here. The Mac's startup chime isn't in that folder.
- Each sound can be turned off, listened to or replaced with your own WAV, OGG, MP3 or FLAC file.

SerrebiOS doesn't include the Windows and Mac sounds, because they belong to Microsoft and Apple. The buttons copy yours, and they stay in your account on this computer.

The login sound plays after you sign in, not while the computer starts. The shutdown sound can hold up a shutdown for five seconds at most. Turn off all four if you want silence.

## Casting

Press **Windows+C** to cast the whole computer, picture and sound, or **Windows+W** to cast just one window with its own sound. My app Caster does the work.

A window opens with everything on your network that can play: Chromecast, AirPlay and AirPlay 2, DLNA and UPnP, Sonos, Roku and Kodi. The search takes about six seconds, and the list fills in when it's done. For a window, choose it first. The one you were in is already selected.

- Press Enter to cast to the selected device. To use several at once, tick them with Space first.
- **Search again**, Alt+S, looks for devices once more.
- **Stop casting**, Alt+T, ends it. Press either key again to get back here. While something plays, Caster also has an icon in the notification area.

A few things to know:

- AirPlay carries sound only, on AirPlay 2 devices too. No free program can send a picture to an Apple TV. Those devices say "sound only" in the list. Most TVs with AirPlay also take DLNA or Chromecast, and then you get the picture.
- An Apple TV shows a four-digit code the first time, and Caster asks for it. After that it knows the device.
- The picture arrives a little late: usually a couple of seconds on a Chromecast, plus the time your TV needs itself. Other TVs can take longer. That's fine for a film, but not for a game. Sound on AirPlay speakers is much closer, but still not instant.
- Casting the screen to a Chromecast uses about 6 megabits per second of your Wi-Fi at the default quality, even when nothing moves.
- A minimized window opens before it's cast, because a hidden one has no picture.
- To choose other keys, open Keyboard Shortcuts in the Control Center.

TVs and speakers fetch the stream from your computer, so the firewall lets them reach Caster. The address of a screen or window cast has a secret part, so nobody else on the network can watch along.

To get your phone's screen onto this computer instead, see [Bluetooth](#bluetooth).

## WiFi Settings

Open app search, type `wifi` and press Enter. **WiFi Settings** says whether you're connected, then lists nearby networks with their signal, security and whether they're saved. The network you're on comes first. Use the arrows to review them.

- **Enter** connects to the selected network and asks for the password if it needs one. On the connected network, Enter disconnects. Saved networks reconnect without asking.
- **Alt+F** forgets a saved network. **Alt+R** refreshes the list. **Alt+W** turns Wi-Fi on or off.
- **Alt+S** opens the full settings of a saved network, or Network Connections for hidden networks and work or school sign-in.

You always get a message saying whether it worked, or why it didn't. WiFi Settings also works on the live USB, so you can get online before you install.

## NextDNS

SerrebiOS looks up internet addresses through [NextDNS](https://nextdns.io/), encrypted, which blocks most ads, trackers and malicious sites in every program. It uses a NextDNS profile that I run for the project, with logs turned off. Where a network blocks NextDNS, or wants you to sign in first, that network's own DNS is used instead.

A blocker sometimes blocks something you wanted. If a site doesn't open, turn NextDNS off to find out whether it's the cause. Local names, such as those of your router, still come from your network.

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

Got your own NextDNS profile? Go to the Setup page at [my.nextdns.io](https://my.nextdns.io/), find the systemd-resolved steps and copy the servers after `DNS=`. Paste them as custom servers in [DNS Configuration](#dns-configuration), with spaces between them.

## DNS Configuration

If NextDNS isn't for you, switch. Press the Windows key, type **DNS** and open **DNS Configuration**. The list says which service is in use and what each one blocks. Select one and press **Enter**.

There are 41 free services to pick from: NextDNS with the SerrebiOS profile first, then Cloudflare (1.1.1.1), Google, Quad9, OpenDNS, AdGuard, CleanBrowsing, CIRA Canadian Shield, DNS4EU and more, with Custom last. Several have family versions that block adult sites. All of the listed services are encrypted with DNS over TLS. Each one handles your lookups under its own privacy policy, and one that's far from you can be slower.

For your own servers, press **Alt+S**, type their IP addresses with spaces between them and press **Enter**. Servers typed this way aren't encrypted. For DNS over TLS, add `#` and the server's name to each address, such as `94.140.14.14#dns.adguard-dns.com`.

Where a network doesn't reach the service you chose, that network's own DNS is used instead.

## Equalizer

Too much bass, or speech that's hard to follow? Press the Windows key, type **Equalizer** and press **Enter**. Choose a speaker, headphones or a microphone, press **Alt+P** for a preset and activate **Use preset**. You hear every change at once. **Alt+E** turns the equalizer off and on, to compare.

The filters are a list. **Up** and **Down** choose a frequency, **Left** and **Right** change it by 1 decibel, or by 0.1 with **Shift**. **Space** turns one off or on, and **Delete** removes it. The fields after the list change its type, frequency, width and channel. With **Lower the volume so that nothing distorts** checked, loud sounds stay clean when you raise something.

- **Correct headphones** has measurements of about 6000 models from [AutoEq](https://github.com/jaakkopasanen/AutoEq). Type yours and press **Enter**. This needs the internet.
- **Open file** reads the files of Equalizer APO, Peace, AutoEq and Squiglink, and impulse responses in WAV or FLAC. It understands `Preamp`, `Filter`, `GraphicEQ`, `Channel`, `Copy`, `Delay`, `Convolution` and `Include`. If a file has something else in it, such as a VST plug-in, Equalizer tells you which lines it left out.
- **Edit as text** shows the settings in Equalizer APO's format, and **Write to file** saves them that way.
- **Keep as preset** saves the settings under a name of your own.
- **Spatial audio for headphones** gives games and films with 5.1 or 7.1 sound eight speakers around your head. Leave it off for audio games and others that are already made for headphones, or directions get harder to hear. It's SerrebiOS's own, not THX or Dolby.

Every device keeps its own settings, also after a restart.

Got a gaming headset? If it has settings of its own, there's a button with its name. Depending on the model, that's the battery, hearing your own voice, noise cancelling, lights or the time until it turns off. [HeadsetControl](https://github.com/Sapd/HeadsetControl) lists the models. The Razer Kraken V3 Pro works through its wireless dongle, with vibration, hearing your own voice, lights and the time until it turns off. Its vibration can't be changed while it charges.

## Change boot option

Got Windows on the same computer? Open **Change boot option** from app search, or from the Power menu there. It lists the systems this computer can start, and says which one is running and which one starts by default. No need to catch a boot menu that doesn't talk.

- **Restart into it once**, or Enter in the list, restarts into that system this time only. SerrebiOS asks first.
- **Always start it** makes that system the default. If you pick Windows, the SerrebiOS start menu no longer appears. To come back, open Settings, System, Recovery in Windows, press Restart now next to Advanced startup, then choose Use a device and the system you want.

Changing either one asks for your administrator password. It only works on computers that start in UEFI mode, and the window tells you if yours didn't.

## Automatic updates

An installed system keeps itself up to date, and it never restarts on its own. A new kernel or driver takes effect the next time you restart. The live USB doesn't update itself.

- **System packages**: every hour. That covers Fedora (its mirrors and its main server, whichever is newer), RPM Fusion, Brave, Chrome and the SerrebiOS repository, so most of the bundled apps too, and the daily Evolution build.
- **Linda**: with the system packages. The SerrebiOS repository builds every change her developers make, usually within a few hours, so your computer no longer has to. You get the new version the next time you log in. If something goes wrong on the way, the Linda you have keeps working.
- **Debian, Ubuntu and Arch**: once a day, everything in them.
- **Zoom**: every hour, while it's closed.
- **Snaps**: several times a day, by snapd itself.
- **Drivers**: missing ones are looked for once a day. See [Drivers](#drivers).
- **Flatpaks**: once a day.
- **npm, pip, uv, pipx, Rust (rustup) and Nix**: once a day, every program you installed with them, in your account and for the whole PC. That goes for the AI tools SerrebiOS downloads on first use too. A Python package you installed from your own folder or from Git is left alone, and so is a uv tool you installed at one exact version. Programs you compiled with `cargo install` or `go install` are yours to update.

If the PC is offline at that moment, such as just after waking up, it tries again.

When system packages have been installed in the background, a notification says so. It goes to the session of the person Linda is configured for, so it is presented with their Linda configuration, and it is kept in **Notification History** like every notification.

Open **Notification History** in app search to deal with notifications you may have missed. The newest is first, and it keeps the last 200. New ones appear while the window is open, and you stay where you are in the list.

- **Enter** goes to the program that sent the notification, or starts it. **Open program**, Alt+O, does the same. It is unavailable if SerrebiOS cannot tell which program it was.
- **Open link**, Alt+L, opens the web address in the notification.
- **Ctrl+C** copies the notification, and **Delete** removes it from the list. **Delete all**, Alt+A, asks first.
- **Details**, Alt+T, has the whole text, to read by line, word or character.
- **Escape** closes the window.

Buttons that were on the notification itself, such as Reply, work only while it is on the screen. Open the program instead. For scripts, `serrebios-notification-history --list` prints the list and `--clear` empties it.

Want it more often, less often or not at all? Open **Software Updates** and press **Alt+W**, **Choose when to update**. Each line above has its own choice: every hour, every 6 hours, every day, every week or never. Pick with the arrows, press Tab for the next one, then Alt+S to save. It asks for your password, and the choices count for everyone who uses the PC. If you choose never, check for updates yourself now and then: they fix security holes.

## Laptops and battery

You don't have to set anything here. SerrebiOS notices whether the charger is in and changes these by itself:

- On the charger, the processor runs at full speed, programs that wait get the processor sooner, memory is freed ahead of time, and PCI graphics and audio devices stay awake. Speech and keys answer faster. On battery, SerrebiOS selects Power Saver and restores the usual scheduling, memory and audio settings.
- You can still choose another power mode, for example in [Lenovo Vantage](#drivers). It stays until you connect or remove the charger, or restart.
- On battery, PCIe devices use less power too.
- The file search index is only rebuilt on the charger.
- At 10 and at 3 percent, you hear the battery level and are told to connect the charger. At 3 percent, take it seriously: the computer is about to turn off.

When the processor is busy, Linda and the accessibility service go first, on laptops and desktops alike. Your screen reader shouldn't be the thing that waits.

I have a Lenovo IdeaPad Slim 3 15IRU8, so that one gets extra keys. See [Windows shortcuts](#windows-shortcuts) for volume, brightness and the Applications key. In FastSMRW's invisible interface, Ctrl+Alt+Windows+Fn with an arrow does the same as Ctrl+Alt+Windows with that arrow. For fan, charging and Fn Lock settings on Lenovo laptops, see [Lenovo Vantage](#drivers).

## Upgrade an existing installation

Already running SerrebiOS 45? You don't need to reinstall. Close the bundled apps and open MATE Terminal. If your installation is older than the SerrebiOS repository, [set up the signed repository first](https://github.com/serrebidev/SerrebiOS-Repo-DNF#set-up-an-existing-fedora-45-desktop).

```sh
sudo dnf5 --refresh upgrade --repo=serrebios
sudo dnf5 install serrebios-desktop
```

That updates the desktop without reinstalling Fedora. Restart to load the new services, then keep using **Software Updates** as usual.

The desktop package also brings in Fenrir, FastRoute, Whisper, Fauxdacious and OpenEVV as packages and turns off their old daily source-build timers, so your system no longer needs a compiler for them. Linda is a package too, `getlinda-linda`. If you have your own Speech Dispatcher configuration files, they win over the automatic speech sync.

Want the [bundled apps added to the image](../overlay/usr/local/share/serrebios/image-apps) as well? Run `serrebios-install-image-apps`, and review the package list before you confirm, because this can bring back apps you removed. It also turns on the first-start downloads for Bitwarden, Discord, Edge, Signal, Teams and Zoom. Restart when it's finished.

If your account doesn't have Tor Browser, run `serrebios-torbrowser-setup "$HOME"` as your own user. It downloads and verifies the browser with the accessible profile. Skip this if you already have a Tor Browser profile. Minecraft has its own [setup](minecraft.md), and neither the game nor a Minecraft account is included.

If Orca and Linda both speak after upgrading, turn off Orca in your session's **Startup Applications**. The login screen keeps its screen reader. New accounts already have this setting.

## Developer tools

SerrebiOS is vibe-coded, so of course the tools for that are here. Press the Windows key and type the app name, or use MATE Terminal. The first time you run one, its launcher downloads the tool for your account. Wait for the terminal prompt, and sign in with your own account when it asks. Nothing asks you to sign in when the desktop starts.

- **Claude Code** uses `claude`.
- **OpenAI Codex** uses `codex`.
- **Antigravity CLI** from Google uses `agy`.
- **Muse Code** from Meta uses `muse`.
- **muse.ai** uses `muse-cli` or `musecli`. It is a separate service from Muse Code.

GitHub CLI (`gh`), ripgrep (`rg`) and `socat` are already installed. These also download on first use: `claudio`, `rtk`, `freebuff`, `firecrawl-mcp`, `brave-mcp` and `brave-devtools`. API keys are yours to configure, in your own account. `tty-clock` installs itself in the Arch container the first time you run it.

## App Store and Software Updates

Open **App Store** from the MATE menu. Ctrl+Page Up and Ctrl+Page Down move between tabs, or jump straight to one:

- **Home, Alt+F**. Type a package name or keyword and press Enter. You get up to 100 matches per source.
- **Browse, Alt+B**. Choose one of 28 categories with the arrow keys, then press Alt+L to list featured apps from the sources you have on. **Recently added** comes first: the 20 newest apps in the SerrebiOS repository. After Accessibility come four lists by developer, then the topics in alphabetical order. The apps I package are in both: under their developer, and first in their topic. There's far more than these lists show, so use Home to search for the rest.
- **Installed, Alt+D**. Type part of an app name, or leave the field blank for all apps. Press Enter to hear the first match, and use the arrows to choose an app. Press Enter again to review removal. Cancel is selected by default. Check the full list of affected packages in the terminal before confirming. Alt+N returns to the name field and Alt+R refreshes the list.
- **Updates, Alt+C**. Opening this tab checks for updates, and Alt+C checks again. Alt+W sets [how often each source updates by itself](#automatic-updates). The **Software Updates** launcher opens this tab directly.
- **Drivers, Alt+V**. Lists this PC's hardware and its drivers. See [Drivers](#drivers).

Installed lists desktop apps and Flatpaks. Several shortcuts may share one system package, and removing that package removes all of them. System Flatpaks and apps that SerrebiOS manages separately are listed for reference.

Up and Down read each result and its source. On Home and Browse, Enter reviews the selected app for installation. On Updates, Enter or Alt+T reviews **all updates from the sources with results**, not only the one you're on. If both have updates, the system upgrade runs first, and Flatpak follows only if that worked. Each package manager asks for confirmation separately.

An update marked **waiting for matching packages from another repository** can't install yet: it needs a version that its other repository hasn't published. Nothing is broken, and you don't have to do anything. It installs with your normal updates once the matching packages arrive.

All sources start turned on. Alt+Y toggles system packages, Alt+P toggles **Flatpak (Flathub)** and Alt+O toggles **Snap (Snap Store)**. Keep at least one selected. The first Flatpak search or category listing adds Flathub to your account. Flatpak updates cover apps and runtimes installed for you or for the whole system.

Linda reads Flatpak apps through the desktop accessibility service. Open the app and press Tab to hear the controls. How well one reads is still up to its developer: the app has to provide accessible names and keyboard navigation.

Like living on the edge? Beta versions are in the same store:

- **Flathub Beta** is a second Flatpak remote whose apps are beta builds. Their results say "Flathub beta", and Thunderbird Beta is one of them.
- Mozilla's own repository is set up for the system and inside the Debian and Ubuntu programs. It carries the Firefox channels the distributions don't package: Beta, Developer Edition, Nightly and ESR.
- A snap that publishes a beta channel shows that channel as its own result when a search names it, and choosing it installs from that channel.
- For Thunderbird, search `thunderbird` for the stable release, `thunderbird beta` for Beta, and `thunderbird daily` for Daily. The repositories also call Daily "nightly", and either word finds it, from the Arch AUR.

Search results put the application itself first. Its language packs, dictionaries and add-ons come below it, unless you searched for those.

MATE Terminal asks for your administrator password if it's needed. Read the proposed changes and disk space before you confirm. Press Enter when it's finished to close the terminal, and check again to refresh the list.

On the live USB you can browse, but not change packages. Install SerrebiOS and restart for that. What updates by itself, and when, is under [Automatic updates](#automatic-updates).

### RHVoice

The [RHVoice repository](https://axelek.pl/asael/rhvoice/) is enabled, and RHVoice is installed with the English voice slt, which brings its Speech Dispatcher module with it. In MATE Terminal, run `dnf list --available 'rhvoice-voice-*'` to find more voices.

To add a voice, run `sudo dnf install rhvoice-voice-alan`, replacing `rhvoice-voice-alan` with the one you want. The language it needs comes with it. To install all voices, run `sudo dnf install rhvoice-all`. Updates to the voices you have arrive with the normal system updates. New voices in the repository only install by themselves with `rhvoice-all`.

After installation, run `rhvoice-configure-speech-dispatcher --reload` as your regular user, without sudo. Check that `spd-say -O` lists `rhvoice` and `spd-say -o rhvoice -L` lists your voices. Restart Linda with Ctrl+Alt+N. Choose **Speech Dispatcher** with Linda+Ctrl+S. In speech settings, set **Output module** to **rhvoice** before choosing a **Voice**.

If DNF asks you to import the RHVoice key, check the fingerprint before accepting. DNF may ask twice, once for repository metadata and once for packages.

`A263 A416 C89A D771 63AC 16C0 7CE0 7DB3 9AD2 DB61`

### Repositories you can turn on

The repositories of **Visual Studio Code** and **Tailscale** are set up, but off. Fedora already supplies Tailscale. To use the vendor repositories, run these commands in MATE Terminal:

- Visual Studio Code: `sudo dnf5 config-manager setopt code.enabled=1`, then `sudo dnf install code`
- Tailscale: `sudo dnf5 config-manager setopt tailscale-stable.enabled=1`, then `sudo dnf install tailscale`

End the first command with `0` in place of `1` to turn it off again.

## Media servers

None of these is included. Find them in App Store, or run `sudo dnf install` and the name in brackets.

- **Plex Media Server** (`serrebios-plex`) and **Emby Server** (`serrebios-emby`). Their makers don't let others distribute them, so the package downloads the server from its maker, starts it and updates it every day. That begins right after the installation and takes a few minutes. Then open **Plex Media Server** or **Emby Server** from app search to set it up in your browser. To remove one completely, remove its server too: `sudo dnf remove serrebios-plex plexmediaserver` or `sudo dnf remove serrebios-emby emby-server`.
- **Jellyfin** (`jellyfin`) comes from RPM Fusion.
- **Sonarr** (`serrebios-sonarr`) for series, **Radarr** (`serrebios-radarr`) for films, **Prowlarr** (`serrebios-prowlarr`) and **Jackett** (`serrebios-jackett`) for search sites. Open one from app search: it starts in your account, now and at every login, and its page opens in your browser. To turn one off, for example Sonarr: `systemctl --user disable --now sonarr`
- **qBittorrent** (`qbittorrent`) and **Transmission** (`transmission-gtk`) come from Fedora.

## Programs from matalvernaz

These come from [matalvernaz](https://github.com/matalvernaz) on GitHub, and aren't included either. The names in brackets work in App Store and with `sudo dnf install`.

- **genericMud** (`matalvernaz-genericmud`) plays text adventures on MUD servers, with speech.
- **PlayPalace** (`matalvernaz-playpalace`) has online games for people who use screen readers.
- **Ficary** (`matalvernaz-ficary`) downloads fan fiction, reads it and makes audiobooks of it.
- **Audiobook Converter** (`matalvernaz-audiobook-converter`) makes one audiobook with chapters from a folder of audio files.
- **describealaign** (`matalvernaz-describealaign`) puts an audio description into a video. **describarr** (`matalvernaz-describarr`) does that for what Sonarr and Radarr download.
- **Nextup** (`matalvernaz-nextup`) is a page where people ask your Jellyfin server for films, series and music.
- **buskarr** (`matalvernaz-buskarr`) finds and downloads the songs missing from your music library.
- **Claude Web** (`matalvernaz-claude-web`) opens Claude Code in the web browser. **claude-ha** (`matalvernaz-claude-ha`) continues a conversation of Claude Code on another account.

describarr, Nextup and buskarr have no window. Their settings and commands are in their READMEs on GitHub.

## Remove Applications

Open **Remove Applications** from the MATE menu when you want something gone. It lists what's installed from every source the App Store knows: system packages, Flatpaks, Debian, Ubuntu, Arch, the Arch AUR, and Snap. Each line names its source.

- **Applications** (Alt+A) is where the list opens: desktop applications, Flatpak apps and application snaps only, with no libraries, runtimes or system pieces. Applications are named as the menu names them, not by package name. The pieces the machine cannot lose (the login screen, the desktop, sound, speech, the screen readers), everything named in /etc/dnf/protected.d, and whatever those packages need are never offered here, so an app removed from this view cannot take the machine with it.
- **All packages** (Alt+P) shows everything, including those pieces.
- **Name** (Alt+N) takes part of a name and shortens the list.
- Move with the arrow keys and press Space to check or uncheck an app.
- **Remove checked apps** (Alt+V) removes everything checked in one go. MATE Terminal asks for your administrator password if it's needed and removes the apps one by one. The window then says and shows what was removed and what failed, with the reason.
- Alt+R reads the list again.

Every package can be removed this way, including the apps SerrebiOS downloads after the first startup, such as Bitwarden, Discord, Microsoft Edge, Signal and Portal for Teams. If you remove one, it stays removed: nothing downloads it again.

Fedora itself protects a few packages, such as the boot loader and the package manager's own pieces, and refuses to remove them. In All packages, Remove Applications reports those as failed, with Fedora's reason, instead of hiding them.

## Debian programs

Used to `apt-get`? It works here. On an installed system, type `apt-get install NAME` in MATE Terminal, or open **Debian Terminal** from app search. The first use asks to set up Debian, which downloads about 400 MB. Programs you install then appear in app search with **(Debian)** after their names, and Linda reads them like any others.

- `apt-get`, `apt`, `apt-cache` and `apt-mark` work as on Debian, with or without `sudo`. `apt-get source NAME` downloads source code.
- Downloaded a `.deb` file? Press Enter on it in Caja to install it.
- `debian` opens a Debian command line. `debian COMMAND` runs one Debian command.
- Debian stable is set up with main, contrib, non-free, non-free-firmware, updates, security and backports, all with source code. `apt-get install -t trixie-backports NAME` installs the newer version from backports.
- Popular outside repositories are added through Debian's `extrepo`, such as Google Chrome, Microsoft Edge, Visual Studio Code, Signal, Slack, Spotify, Steam, Docker, WineHQ, Mozilla and Deb Multimedia. Mozilla's repository carries the Firefox Beta, Developer Edition, Nightly and ESR packages. When Debian also has a package, Debian's version is used.
- Debian runs in a Distrobox container, so it can't replace Fedora's packages. It does share your home folder, so its programs can read and change your files. Drivers and system services still come from Fedora.
- Once a day, SerrebiOS updates everything in Debian: your programs and the system parts below them. **Software Updates** does it right away.
- To remove Debian and every program in it, run `distrobox rm debian`.

## Ubuntu programs

Some programs are only made for Ubuntu, so you can have that too. On an installed system, type `ubuntu-install NAME` in MATE Terminal, or open **Ubuntu Terminal** from app search. The first use asks to set up Ubuntu, which uses about 1 GB of disk space. Programs you install then appear in app search with **(Ubuntu)** after their names, and Linda reads them like any others.

- `ubuntu-install NAME` installs from Ubuntu. `ubuntu` opens an Ubuntu command line. `ubuntu COMMAND` runs one Ubuntu command. Inside Ubuntu, `sudo apt-get` works as usual for everything else, such as removing a program with `sudo apt-get remove NAME`.
- Ubuntu 24.04 LTS is set up with main, restricted, universe and multiverse, including updates, security and backports, all with source code.
- Mozilla's own repository is added as well, for the Firefox Beta, Developer Edition, Nightly and ESR packages Ubuntu doesn't carry. Its signing key is checked against Mozilla's published fingerprint during setup, and the repository is skipped if the key doesn't match.
- Ubuntu runs in a Distrobox container, so it can't replace Fedora's packages. It does share your home folder, so its programs can read and change your files. Drivers and system services still come from Fedora.
- Ubuntu programs use SerrebiOS's accessibility and speech. Their windows register with the same accessibility service as everything else, so Linda reads them. Their speech goes through SerrebiOS's speech-dispatcher with Linda's voice and Linda's speech settings, and follows them when you change them.
- A program still has to be accessible itself. One with no labels or no keyboard support stays silent, as it would on SerrebiOS itself.
- Once a day, SerrebiOS updates everything in Ubuntu: your programs and the system parts below them. It also takes the updates that Ubuntu offers to a part of its users first. **Software Updates** does it right away.
- To remove Ubuntu and every program in it, run `distrobox rm ubuntu`.

## Arch programs

If a program exists for Linux at all, the AUR probably has it. Arch is on, like Ubuntu and Debian, but nothing of it is downloaded until you first use it. Type `arch-install NAME` in MATE Terminal, or open **Arch Terminal** from app search. The first use asks to set up Arch, which uses about 2.2 GB of disk space. Programs you install then appear in app search with **(Arch)** after their names, and Linda reads them like any others.

- `arch-install NAME` installs from Arch's official repositories: core, extra and multilib. `aur-install NAME` installs from the AUR, the Arch community repository, using a helper called yay. `archlinux` opens an Arch command line. `archlinux COMMAND` runs one Arch command.
- AUR packages are recipes that anyone in the community can publish, and they're built on your own PC when you install them. yay shows what a recipe will do before it builds. Read that before you say yes.
- Arch programs use SerrebiOS's accessibility and speech, the same way Ubuntu programs do: Linda reads their windows, and their speech uses Linda's voice and Linda's speech settings, and follows them when you change them.
- Once a day, SerrebiOS updates everything in Arch: your Arch and AUR programs and the system parts below them. **Software Updates** does it right away.
- To turn Arch off, run `serrebios-disable-arch`. Its install commands stop working and its programs stop updating. To turn it back on, run `serrebios-enable-arch` or open **Turn on Arch programs** from app search. You won't have to set it up again.
- To remove Arch and every program in it, run `distrobox rm arch`.

## Snap programs

Snap is on, like the other sources. Type `sudo snap install NAME` in MATE Terminal, or install from the **Snap (Snap Store)** source in the App Store. The first install also downloads the pieces snapd itself needs. Programs you install appear in app search, and Linda reads them like any others.

- `snap find NAME` searches the Snap Store. `snap list` shows your snaps. `sudo snap remove NAME` removes one.
- Snap programs use SerrebiOS's accessibility and speech, the same way Ubuntu programs do. A desktop snap connects its desktop interface by itself when it's installed. That connection is what lets Linda read its windows and lets its speech use Linda's voice and Linda's speech settings.
- A program still has to be accessible itself. One with no labels or no keyboard support stays silent, as it would on SerrebiOS itself.
- Snaps update themselves. snapd checks the Snap Store several times a day and refreshes every snap on its own, whether you installed it or it came with another snap. That's snapd's design, not mine. Software Updates also lists snap updates that are waiting, and choosing them refreshes those snaps right away.
- A few snaps ask for classic confinement, which means they run without the snap sandbox. App Store results mark them "classic confinement", and the App Store leaves that decision to you. Read snap's own explanation in the terminal, then run `sudo snap install --classic NAME` yourself if you still want it.

## Drivers

Most of the time you won't have to think about drivers. The installer finds out what your PC needs and downloads it, and SerrebiOS keeps checking after that. This section is for when you want to look, or when something doesn't work.

SerrebiOS includes the drivers and firmware Fedora and RPM Fusion offer for common PCs, printing and scanning, and the usual VPN types. Every RPM Fusion repository for stable packages is on, Free and Nonfree, including both Tainted ones and the source code of each. Their testing and debug repositories are listed but turned off. To download a package's source code, run `dnf5 download --srpm` followed by its name.

Open app search, type `drivers` and press Enter, or press **Alt+V** in the App Store. The list shows each device and its driver, with problems and available updates first. Use the arrows to review it. Updates **waiting for matching packages from another repository** install with your normal updates once those packages arrive.

- **Enter** or **Alt+U** installs missing drivers, updates the others and checks for new firmware for the PC itself. MATE Terminal shows each step and asks before changing anything.
- **Alt+H** checks the hardware again.

The installer does this by itself at its last step, **Running post-installation scripts**. If you're online, it downloads the drivers your PC needs. For an NVIDIA card, that's NVIDIA's own driver in the series that supports it, and this step then takes several minutes longer. It hasn't frozen.

If you were offline, the installed system checks again a few minutes after startup and once a day. Restart after that to use a new NVIDIA driver. Until then the card uses nouveau. Installed drivers update with the daily system updates. BIOS and other device firmware is only updated when you choose it here. To turn off automatic installation, run `sudo systemctl disable --now driver-install.timer`.

**Secure Boot** blocks NVIDIA's driver, the Sound Blaster AE-9 driver and Broadcom's Wi-Fi driver. Turn it off in the firmware settings to use them, before you install if you can. With Secure Boot on, NVIDIA cards stay on nouveau. The Broadcom driver is in the image and loads only for cards that need it.

**Xbox wireless adapter.** The USB adapter for Xbox controllers gets its driver from [negativo17](https://negativo17.org/xbox-controller-drivers/) by itself. That driver then handles every Xbox controller on this PC, also on a cable. Without the adapter, controllers use the kernel's own drivers.

**DisplayLink docks and USB monitors** get DisplayLink's driver, also from [negativo17](https://negativo17.org/displaylink-silicon-motion-usb-displays-and-xr-glasses/), by itself. Restart if the monitor stays black.

**Razer** keyboards and mice work without a driver. **Drivers** also offers [OpenRazer](https://openrazer.github.io/), for lighting, battery level and sensitivity. It installs only when you press Alt+U and agree. Restart, then open **RazerGenie** from app search.

I have not tried these three with real devices. Their repositories stay off until you have the hardware, and Secure Boot blocks these drivers too.

**Printers.** Drivers for older Samsung and Xerox laser printers and for Brother label printers are included. On an older installation, run `sudo dnf5 install splix ptouch-driver`.

**Fingerprint readers.** A Goodix reader with ID `27c6:550a`, found in some Lenovo laptops, gets its driver from a [third-party repository](https://copr.fedorainfracloud.org/coprs/antiderivative/libfprint-tod-goodix-0.0.9/). To use it, run `fprintd-enroll`, then `sudo authselect enable-feature with-fingerprint`. Broadcom 58200 ControlVault readers, such as the one in Dell's Precision 3480, have no Linux driver yet, so that reader will not work. Everything else on that laptop is supported. Its Iris Xe graphics, RTX A500 card, Intel Wi-Fi and Bluetooth, wired network, sound, touchpad, camera and NVMe disk use drivers and firmware in the image, and the installer adds NVIDIA's driver for the RTX A500.

**Lenovo laptops.** Open **Lenovo Vantage** from app search. It can stop charging at about 80 percent to spare the battery, power USB devices while the laptop sleeps, and change the fan mode, the power profile and Fn Lock. It shows only the settings your laptop has, and asks for your password when it opens. On an installed system without it, run `sudo dnf5 install serrebios-vantage`.

**Hidden disks.** If Drivers reports one, Intel RAID mode is keeping an NVMe disk out of reach of Linux and of the SerrebiOS installer. Change the storage mode from RAID or RST to AHCI in the firmware settings. A Windows installation on that disk can stop starting after this change, so prepare Windows for AHCI and back up first.

**Tailscale** connects your computers over a private network. Open **Tailscale** from app search. On first use, you can authorize your account to manage Tailscale without sudo. This replaces the previous operator on a shared computer. To sign in from MATE Terminal, run `tailscale up` and open the link it gives you.

Tab through your addresses. Press Ctrl+A and Ctrl+C to copy one. Press Alt+T for the Tailscale menu, including **Exit Nodes** and **More settings**. The tray icon starts at login for the authorized account. Press Windows+B and use the arrow keys to find it. If you quit the tray, open **Tailscale** again to restart it.

In either menu, choose **Devices** and press Right Arrow. Select a device and press Enter to copy its IP address. The list includes this computer and offline devices visible to Tailscale. It uses IPv4 when available, otherwise IPv6.

**WireGuard** is included too. It's a private tunnel to another network or a VPN service, set up with a small config file the other side gives you. Nothing is connected until you add a tunnel. Import the config as a new WireGuard connection in Network Settings, or save it in `/etc/wireguard` and start it with `sudo wg-quick up name`, replacing name with the config's name. Stop it with `sudo wg-quick down name`.

## Sound Blaster AE-9

This card takes some work. The kernel's own driver doesn't support it and can freeze the PC, so the image includes the [third-party AE-9 driver](https://github.com/3xHelix/SbAe9-Drv) and keeps the kernel's driver away from the card. The AE-9 stays silent until you add Creative's firmware, which I'm not allowed to redistribute. Use another sound output for the live USB and the installation.

1. Turn off Secure Boot in the firmware settings. It blocks this driver and the NVIDIA driver.
2. Install SerrebiOS and start the installed system.
3. Open **Drivers** from app search and press Alt+U. After the updates, Creative's download page opens.
4. Read Creative's terms and press the **Agree** link. Save the file in Downloads. The terminal continues by itself and installs the firmware without running Creative's installer.
5. Shut down, switch off the power supply for 30 seconds, then start the PC. A restart is not enough.

Sound starts on the card's speaker jacks. Hold the knob on the control module for two seconds to switch between speakers and headphones.

## Telegram, Zoom and Bitwarden

**Sona Telegram** is the Telegram client included. Telegram Desktop is not in the image. If you want it later, you can add it from the App Store. Some other apps can't be in the image or would only make it bigger, so an installed system downloads them a few minutes after it first goes online.

**Zoom** comes from Zoom, because its licence doesn't allow copies in the image. It then appears in app search and updates itself hourly while closed. Using Zoom means accepting its terms. Don't want it? Run `sudo systemctl disable --now zoom-update.timer`.

The rest come from Flathub, once, and Software Updates keeps them current. To prevent a download, run the command next to it:

- **Bitwarden**: `sudo systemctl disable --now bitwarden-install.timer`
- **Discord**: `sudo systemctl disable --now discord-install.timer`
- **Microsoft Edge**: `sudo systemctl disable --now edge-install.timer`
- **Signal**: `sudo systemctl disable --now signal-install.timer`
- **Portal for Teams**: `sudo systemctl disable --now teams-install.timer`. Microsoft no longer makes a Teams app for Linux, so this is a community app that wraps the Teams web app.

**Google Chrome** is included as a system package, next to Brave, and Software Updates keeps it current. Chrome only shows its windows and pages to a screen reader when it's told to, so SerrebiOS ships its own Chrome menu entry, in `/usr/local/share/applications`, that starts Chrome with its accessibility turned on. Linda reads Chrome through that entry, and Chrome updates don't remove it.

### Quieter browsers

Firefox, Brave, Chrome and Microsoft Edge start without some features that are mostly visual or promotional, so there is less to pass with a screen reader. Google is the default search engine in Firefox, Brave and Chrome.

- **Firefox:** no news stories, weather, widgets, sponsored items, wallpapers, AI chatbot, tips or picture-in-picture button. Your shortcuts stay on the new tab page.
- **Brave:** the buttons for Rewards, Wallet, Leo, News, VPN and the sidebar are hidden. The new tab page has no search box, so type in the address bar, where you already are in a new tab. Shields also blocks annoyances and newsletter popups. Speedreader is still there for reading an article without the rest of the page.
- **Chrome:** no AI Mode, Gemini or tab search button, and no cards on the new tab page.
- **Brave, Chrome and Edge:** tab names no longer include how much memory a tab uses.
- **Edge:** keeps its news feed and Bing. Microsoft only lets an organization turn those off, and then Edge says an organization manages it. You can change both in Edge's settings.

These are ordinary settings, and you can change them. Most are in the browser's settings. In Firefox the rest are in `about:config`, and the list is in `/etc/firefox/defaults/pref/serrebios.js`. In the other browsers they are set once for each account, and a setting you made yourself is never replaced.

## Tor Browser

Tor Browser is included and ready to use: open **Tor Browser** in app search. It's already downloaded, it keeps itself current, and it's set up for a screen reader. Accessibility is fully on, the security level is Standard, animation is off, and it connects to Tor by itself when it opens, so there's no first-run screen to work through.

Nothing Tor starts with the computer. There's no Tor service in the background, and Tor Browser's own tor runs only while the browser is open.

## Serrebi apps

My own apps are in the **App Store**. Open **Browse**, select **Serrebi apps** and press Alt+L. I package other developers' apps too: **Orinks apps** has AccessiWeather and the Orinks games, **masonasons apps** has FastGH, FastSM and the other Fast apps, and **Accessible apps by other developers** has the rest, such as whatSnap and TeamTalk. Keep **System packages** selected. Choose an app and press Enter to review installation. If you'd rather use the terminal, the [DNF catalog](https://dnf.serrebiradio.com/) lists the package names.

Find **FastGH** by masonasons in app search or run `fastgh`. On new installations, DNF updates FastGH, FastEdit, FastPlay and FastSMRW with the system.

For accessible Minecraft Java setup, see [United Minecraft and Linda](minecraft.md).

## Mail and calendars

Evolution handles mail, contacts and calendars, and opens mail links. SerrebiOS doesn't use Fedora's build of it. I build Evolution 3.63 or newer from GNOME's development branches, together with matching data server and Exchange (EWS) support. A new build comes out every day that GNOME changes something, and an installed system gets it with its other updates.

Your login password also opens the keyring where Evolution keeps its sign-in tokens, so you aren't asked for it separately. For iCloud mail, see [iCloud](#icloud). Prefer something else? Postroom is included too, and Thunderbird is in the App Store.

## Drives and Windows disks

Your Windows drives open in Caja like any other folder, and you can read and write them. If your account is an administrator, SerrebiOS doesn't ask for a password to open, unlock or switch off an internal drive while you're at the computer. USB drives never needed one.

That's convenient, but it also means anyone sitting at your unlocked session can open those drives. Lock the computer with Windows+L when you walk away.

## Text consoles

Fenrir reads the text consoles, from the login prompt on. Press Ctrl+Alt+F3 to go to one, and type your user name and password. Ctrl+Alt+F7 brings you back to the desktop, where Linda carries on. Fenrir runs only while a text console is in front.

Its keys are those of [Fenrir Terminal](#fenrir-terminal). Fenrir+Q silences it until you switch to a console again. To turn it off for good: `sudo systemctl disable --now fenrir`

On any other Fedora 45, [add the SerrebiOS repository](https://github.com/serrebidev/SerrebiOS-Repo-DNF#readme) and run `sudo dnf install serrebios-fenrir`, then restart. Fedora draws its text consoles with kmscon, which no screen reader can read, so the package switches them to the Linux kernel's own console.

## Fenrir Terminal

**Fenrir Terminal**, in app search, is a terminal with a screen reader of its own, made for text programs. It uses ReLoq C at the speed Linda starts with. Insert or keypad 0 is the Fenrir key: Fenrir+H is help, Fenrir+F is the menu and Fenrir+Q quits. With NumLock off, the keypad reads by line with 7, 8 and 9, by word with 4, 5 and 6, and by character with 1, 2 and 3.

Settings you save from its menu go into your home folder, and win over mine from then on.

## Cloud storage

In Caja, press Shift+F10 and choose **Cloud storage**. SeaDrive, Dropbox, OneDrive, Google Drive and pCloud open a local folder, or offer setup if you haven't done that yet. Setup needs an installed system. **iCloud in browser** opens Apple's website. You can also find these entries in app search.

To share something, press Shift+F10 on one file or folder in SeaDrive, Dropbox or OneDrive and choose **Copy share link**, or **Copy download link** for a file. Anyone with the link can open the item, so mind who you send it to. The item must have finished uploading. A work or school account can forbid such links, and you then hear the reason. In pCloud the item is called **Share link**. For iCloud, share from its website.

- **SeaDrive** mounts your libraries at `~/SeaDrive` when connected. A link an item already has is used again.
- **Dropbox** downloads its sync engine on first setup. The default folder is `~/Dropbox`.
- **pCloud** downloads its own app on first setup, about 150 megabytes, and then asks you to sign in. Your files are in `~/pCloudDrive` while the app runs, and it starts by itself at login. After you sign in the first time it may offer to restart Caja. Say yes, because Caja shows pCloud's menu items only after that. Then press Shift+F10 on a file or folder in there and choose **Share link**, and the link is on your clipboard. On files outside pCloud you get **Upload to pCloud** instead. SerrebiOS updates the app every day, and the new version runs from the next login. If pCloud itself offers an update and then says it needs administrator privileges, just ignore that.
- **Rclone Manager** adds almost any other cloud service or server, without a terminal. That includes Nextcloud, Proton Drive, MEGA, a shared folder on Windows or a NAS, and SFTP. It keeps the accounts in a list and opens each as a folder in Caja under `~/Cloud`.
  - To add an account, press Alt+A for **Add account**. Choose the service: press the first letter of its name, or the arrow keys. Give the account a name if you like, and press Enter. Services such as Dropbox, OneDrive and Box then open your browser to sign in. The others show a form for things like the address, user name and password. Press Tab to go through it and Enter to go on. The manager tests the connection, tells you what is wrong if it fails, and otherwise opens your files.
  - For Nextcloud, choose **WebDAV**. Type the address you use in the browser, press the Down arrow in the next field until you hear `nextcloud`, then fill in your user name and password. If you sign in with a code from your phone, make an app password in Nextcloud's security settings and use that.
  - Choose an account with Alt+C, and press Alt+O to open it. What you change there changes in the cloud. Wait for uploads to finish and close files before you press Alt+D to disconnect. Check **Connect at login**, Alt+L, to have the account back by itself each time you log in. Without it, open the account here again after a restart. Accounts protected by an rclone password cannot connect at login.
  - Alt+M removes an account from this computer. Your files stay in the cloud. Alt+F refreshes the list. Closing the manager leaves connections open until you disconnect or sign out.
  - **Expert setup in terminal**, Alt+T, is there for encrypted or combined accounts and rclone's advanced options. Type `q` at its main menu to return.
- **Online Accounts**, in app search and in this menu, puts cloud files in Caja's side pane, with nothing to sync. It is the way GNOME and Linux Mint do it, and it works with four kinds of accounts: **Google** Drive, **Microsoft 365** with OneDrive, **Nextcloud** or ownCloud, and **WebDAV**, which knows the addresses of Fastmail, mailbox.org and Mail.ru by itself.
  - Choose a provider with the arrow keys, press Enter and sign in. Google and Microsoft open your browser. Leave **Files** on. If the account doesn't show up in Caja, sign out and in again once.
  - In Caja, press F6 for the side pane and Tab twice for its list. Choose the account and press Enter. You need the internet to open and save files. **Delete** puts a Google Drive file in Google's trash.
  - Google Docs, Sheets and Slides open as copies in Microsoft Office formats, so what you change in them isn't saved to Google. If a folder has two files with the same name, you see only one of them.
  - Calendars, contacts and mail of the same account appear in Evolution. Turn them off in the account if you don't want that. **Exchange**, **IMAP and SMTP**, **Fedora** and **Kerberos** accounts have no files.
  - For Dropbox, Proton Drive, iCloud, MEGA, Box and others, which Online Accounts doesn't know, use the entries here or **Rclone Manager**.
- **Google Drive** opens your browser. Sign in to Google and choose **Allow**, and your files open in Caja at `~/GoogleDrive`, now and after each login. Files download when you open them, and what you change or delete there changes in Google Drive. Google Docs, Sheets and Slides are links that open in the browser. If the sign-in expires or you closed the browser too early, open **Google Drive** from app search again.
  - Google may say that it has not verified the app. Choose **Advanced**, then the link that goes on.
  - Google lets only 100 people use an app it has not verified. If it blocks your sign-in, use **Online Accounts** above, which has no such limit. Or go back to the **Google Drive** window, choose **Cancel**, then **Make my own key**. Google's page opens. Sign in with the same account, choose **Desktop app**, accept the terms and choose **Continue**. Copy the client ID and the client secret into the window, then sign in once more. Only your account can use this key, it is free, and Google shows no warning for it.
  - **More than one Google account?** Open **Add Google Drive account** from app search or the **Cloud storage** menu. Type a name, such as Work, then choose the account in the browser. Each account has its own folder, `~/Cloud/Work` in this example, connects by itself at login and is in Caja's side pane under its name. Your first account stays at `~/GoogleDrive`. With several accounts, **Google Drive** opens a list where you can open, add, disconnect and remove them.
  - To disconnect, open **Rclone Manager** from app search, choose `gdrive` and press Alt+M for **Remove account**. To take away its access too, remove it in your Google Account under third-party connections.
- **OneDrive** uses the Linux command-line client. Follow the terminal instructions to sign in. Paste the full redirect URL only into the terminal that asked for it. Type `yes` to turn on two-way sync now and at login. The default sync includes all files in `~/OneDrive`. Changes and deletions can go both ways, so deleting a file here can delete it in the cloud. To stop automatic syncing, run `systemctl --user disable --now onedrive.service`.

If you choose a custom folder, open it in Caja and press Ctrl+D to bookmark it.

## iCloud

Apple doesn't make iCloud for Linux, but you can still get at most of it:

- **In the browser.** Open **iCloud** from app search for Drive, Photos, Notes, Reminders and other web apps. Here's [Apple's list of iCloud web features](https://support.apple.com/en-us/105119).
- **Mail, calendars and contacts.** In Evolution choose **File**, **New**, **Collection Account** and look up your iCloud email address. When Evolution asks for a password, enter an app-specific password from your Apple Account, not your normal one. For manual discovery, use `https://caldav.icloud.com` for calendars and `https://contacts.icloud.com` for contacts. See [Evolution setup](https://discourse.gnome.org/t/gnome-settings-carddav-caldav-icloud-account/22859/7) and [Apple app-specific passwords](https://support.apple.com/en-us/102654).
- **Drive as a folder.** In **Rclone Manager**, choose **Add account**, then **iCloud Drive and Photos**. It uses Apple two-factor authentication and needs you to sign in again when the trust token expires. Encrypt the rclone configuration before storing an Apple Account password in it. See [rclone iCloud Drive setup](https://rclone.org/iclouddrive/) and [rclone configuration encryption](https://rclone.org/commands/rclone_config_encryption/).
- **Passwords.** Apple Passwords can move selected passwords and passkeys into Bitwarden on iOS 26 or later. In Apple Passwords, choose **Export Data to Another App**, then **Bitwarden**. Open the same Bitwarden vault on SerrebiOS. It's a one-time copy: later changes in Apple Passwords need another transfer, or a switch to Bitwarden on both devices. See [Bitwarden's Apple Passwords import instructions](https://bitwarden.com/help/import-from-safari/).

## Programs from Sona

These come from [Sona Linux](https://github.com/sona-linux), by chasecichorz on GitHub. They're packages in the SerrebiOS DNF repository, so **Software Updates** keeps them current like the other apps. Open them from app search.

- **Sona Media Center** plays radio, podcasts, music, audiobooks and CDs.
- **Postroom** is a mail program. Evolution still opens mail links.
- **Sona MUD** plays text adventures on MUD servers.
- **Sona Telegram** is a Telegram client laid out like Unigram on Windows, with its keys. Press F1 in it for help. Once you have signed in, it starts with your desktop and tells you about new messages. You can turn that off in its settings. It gets the ID that Telegram asks every client for from Sona's website, the first time you open it. On an older installation, find it in App Store or run `sudo dnf install sona-telegram`.
- **MewPark** is an online amusement park and water park you play by ear. It isn't included: install it from App Store. It needs a free Brynify account, which you can create in the game.

These are not included. Find them in App Store, or run `sudo dnf install` and the name in brackets:

- **Sona Chat** (`sona-chat`) is for Mumble voice chat.
- **SonoBus** (`sona-sonobus`) is for playing music and talking together online with very little delay.
- **Sona Jukebox** (`sona-jukebox`) plays the same music queue on all computers in your home.
- **Sona Studio** (`sona-studio`) makes music by ear and with the keyboard. **Sona Sound Editor** comes with it. Together with the Surge XT synthesizer it needs, it is a large download. Sona's other instruments don't come with it.
- **Station** (`station`) broadcasts radio from the terminal. Its command is `sona-station`.
- **Virtual Cables** (`virtual-cables`) sends sound from one program to another.
- **AudioVault** (`audiovault-desktop`) finds and downloads from AudioVault's catalog.
- **Talking Maps** (`talking-maps`) has weather, places nearby and directions.
- **Fun with Language** (`fun-with-language`) is a talking dictionary and thesaurus with word games.
- **Space Battles** (`space-battles`) is an audio space combat game. Wear headphones.
- **Sona Magnifier** (`sona-magnifier`) magnifies the screen for people with low vision.
- **Sona Virtual Machines** (`sona-virtual-machines`) runs other systems with QEMU and KVM.
- **Codex Access** (`codex-access`) gives OpenAI Codex speech and an accessible window.
- **Alt+F4 Closer** (`alt-f4-closer`) is for desktops where Alt+F4 does nothing. SerrebiOS doesn't need it.

Linux Game Manager and Audiogame Manager install games when you ask for them.

## Audio games

No games are included, but getting them is easy. **Linux Game Manager** installs games made for Linux, and **Audiogame Manager** installs Windows audio games. Some of these are commercial or have their own terms.

Windows audio games that speak through NVDA speak through Linda. If a game asks which screen reader to use, choose NVDA. Start Linda before the game. If she isn't running when you start Audiogame Manager, the games use Speech Dispatcher instead.

**A Hero's Call** needs .NET Framework and other files from Microsoft, which SerrebiOS doesn't include. Audiogame Manager tells you about them and asks before it downloads them. In the game, Alt+O switches between Linda, a Windows voice and no speech. The installation takes a few minutes, and a beep every two seconds means it is still working.

**Arcadelux** and **Tekken 3** compile their speech when they first start, and need a compiler for that. After you install one of them, Audiogame Manager's window asks for your password and downloads the compiler. Both speak through Linda.

To play a keyboard game with a gamepad, open **AntiMicroX** from app search and activate **Quick Set**. Press the keyboard key first, then the gamepad button that should press it. Repeat that for each button, press Alt+C to close the window, and leave AntiMicroX running while you play. To use Space, choose it in the window's keyboard instead: the Space key itself changes the check box you are on. Don't use it for games that support gamepads themselves, or each press counts twice. On an older installation, install it with `sudo dnf install antimicrox`.

### Shadow Rine

**Shadow Rine** in app search installs and starts the game. Start Linda, open it and wait. It downloads the game, about 500 MB, and the first time also about 3 GB of Proton and other parts for Windows games. Then it sets the game to English and to speech through NVDA, which is Linda here, and opens it.

Press Space on **Start Game**, and Enter at the title screen. The title menu uses the game's own recorded voice: New Game, Continue, Tutorial, Option and Exit. The rest of the game speaks through Linda, in English. The same entry starts the game from then on.

Newer images include it. On an older installation, find **serrebios-shadow-rine** in App Store or run `sudo dnf install shadow-rine`. The game is also in Audiogame Manager, which calls it **Shadow Line**. If you install it there, open **Shadow Rine** afterwards to get the English settings.

### Magic: The Gathering Arena

**Magic: The Gathering Arena** in app search installs and starts the card game with [Accessible Arena](https://github.com/JeanStiletto/AccessibleArena), a mod that reads the menus, cards and matches. The game is free, and you don't need Steam.

Start Linda, open it and wait. It downloads the game from Wizards of the Coast, about 150 MB, and the mod, and starts both. The first time, the game downloads about 500 MB more, and Linda reads how far it is. Then sign in with your Wizards account, or create one there. The game begins with a form that asks for your birthday and country.

Move with Up and Down, press Enter to choose and Backspace to go back. F1 opens the help with all keys, and F2 the mod's settings. The same entry starts the game from then on, and first updates the game and the mod.

I tested the installation, the start, the first forms and the help with Linda. I haven't played a match on SerrebiOS yet.

Newer images include it. On an older installation, find **serrebios-mtg-arena** in App Store or run `sudo dnf install mtg-arena`. `mtg-arena remove` deletes the game and the mod. Your cards stay in your Wizards account. Audiogame Manager offers the game too, but that is a separate copy. Use the entry described here, because it connects the mod to Linda.

## REAPER with OSARA

[OSARA](https://github.com/jcsteh/osara) makes the audio editor REAPER speak. SerrebiOS includes its [Linux version](https://github.com/churst90/osara-linux), which is a preview, and connects it to REAPER by itself, with OSARA's keys. REAPER isn't included. Download it for Linux x86_64 from [reaper.fm](https://www.reaper.fm/download.php), extract the file, open a terminal in the extracted folder and run:

`./install-reaper.sh --install ~/opt --integrate-user-desktop`

Then open REAPER from app search while Linda runs. The first time, OSARA asks whether to set REAPER up for screen readers. Choose **Yes**. REAPER closes after that, so open it again. Control+T adds a track and asks for its name, Up and Down move between tracks, Alt+F opens the File menu, Control+P the preferences, and F the effects for the track. If you have changed REAPER's keys before, OSARA leaves them as they are. To get its keys, import `/usr/share/osara/reaper-kb.ini` in the preferences, under Keyboard/Multitouch, Keyboard shortcuts.

I tested tracks, volume, mute and solo, playback, menus, the preferences and the window for adding effects with Linda. Some parts still say less than on Windows, for example the names of tabs.

Newer images include OSARA. On an older installation, find **serrebios-osara** in App Store or run `sudo dnf install osara`. Then log out and in, because REAPER gets it at login.

## Steam, Lutris and Battle.net

Steam and Lutris are in app search, but not in the image, so you only download them if you want them. The first time you start one, a terminal installs its package and asks for your password. Then the program opens, and you can close the terminal. After that it opens directly, without a terminal. This first start needs an internet connection and an installed system, not the live session. Godot works the same way. Games you buy or install are yours to download, and each game still has to work on Linux, on its own or through Steam's or Lutris's compatibility tools.

I won't oversell Steam. Its desktop program is a Chromium window, and its screen reader support on Linux is only partial. SerrebiOS always starts it with its accessibility forced on, which is the workable way to use it. Then use Big Picture mode, which Valve points screen reader users to. Steam's built-in screen reader is only on SteamOS, not in the Linux desktop program. Buying games and other account tasks are easier on the [Steam website](https://store.steampowered.com/) in a browser.

Windows games from Steam are connected to Linda by themselves. Start Linda before Steam. The setups below restart Steam if it was started without her. A game that speaks through NVDA then speaks through her, and she reads its windows as far as the game allows. If you put `linda --wine-exec %command%` into a game's launch options before, SerrebiOS takes it out when Steam starts: inside Steam that command fails, and the game doesn't open. **Skullgirls 2nd Encore** has speech in its menus, but only in its Windows version. SerrebiOS chooses that one for you, so Steam downloads the game again if you have the Linux version. SerrebiOS turns Steam's overlay off once, because it takes Shift+Tab and can't be read. You can turn it on again in Steam's settings.

Lutris is a launcher for games from other places, and for Windows games run with Wine. SerrebiOS already includes Wine and Winetricks, and Fedora's Wine is built with the staging patches. Installing Steam also brings in the 32-bit Mesa and Vulkan libraries those Windows games need.

### Civilization V

**Civilization V Access** in app search installs and starts Civilization V with [Civ V Access](https://github.com/rashadnaqeeb/Civ-V-Access), a mod that makes the whole game playable with a screen reader. You need the game and its expansion Brave New World in your Steam account.

Open it and wait. It installs Steam if you don't have it, and Steam asks you to sign in. Then it chooses Proton for the game, downloads the game, about 7 GB, to a Steam folder with enough room, installs the mod and starts the game. The first time, Steam may ask you to accept the game's license. After that, start the game from the same entry or from Steam. The mod updates itself when the game starts.

The game opens with a legal notice. Press Enter to continue to the main menu. Shift+Slash lists the keys that work where you are, and the [mod's guide](https://github.com/rashadnaqeeb/Civ-V-Access#readme) explains how to play. Tested on SerrebiOS up to the main menu, not through a whole match.

Newer images include it. On an older installation, find **serrebios-civ5-access** in App Store or run `sudo dnf install civ5-access`. `civ5-access remove` takes the mod out and puts the game's own files back. Vox Populi and other large mods aren't supported by this setup.

### Street Fighter V

**Street Fighter V Access** in app search installs and starts Street Fighter V with [Street Fighter V Access](https://github.com/Kongster90/Street-Fighter-V-Access), a mod that reads the menus, character select, story and fight results, and plays sounds for health, counter hits and crossups. You need the game in your Steam account.

Start Linda, open it and wait. It installs Steam if you don't have it, and Steam asks you to sign in. Then it chooses Proton for the game, downloads the game, about 60 GB, to a Steam folder with enough room, installs the mod and starts both. The first time, Steam may ask you to accept the game's license, and the mod needs a few seconds to set up the game's text. After that, start the game from the same entry or from Steam. The mod updates itself when the game starts, and closes with it.

Keep the game in English, because the mod reads only that. In the game, Alt+K lists the keys, Alt+R repeats what is selected, Alt+H reads health and meters, and F10 closes the mod. Pictures for the mod's author with Alt+S don't work here.

I don't own the game. I tested the setup, the mod's start, its keys and its speech through Linda with a small Windows program in place of the game, so nobody has confirmed yet that the mod reads the real game on SerrebiOS. Players report on [ProtonDB](https://www.protondb.com/app/310950) that the game itself runs well on Linux.

Problems that players have reported on Linux:

- On some computers the game closes when it finds an opponent online. Nobody has found a fix. For most players, online matches work.
- If the game runs slowly, turn off network connections that you don't use, for example Wi-Fi without a network.
- If a fight stick doesn't work, open the game's properties in Steam, and turn off Steam Input under Controller.

Newer images include it. On an older installation, find **serrebios-sfv-access** in App Store or run `sudo dnf install sfv-access`. `sfv-access remove` takes the mod away. The mod doesn't change the game's files.

### Games that speak through Prism

Prism is what many new accessibility mods speak through. In Windows games that you start from Steam, it reaches Linda by itself.

These games have an entry in app search that installs and starts them with their mod. You need the game in your Steam account. Killer Instinct is free there.

- **Cook, Serve, Delicious!**, **Cook, Serve, Delicious! 2!!** and **Cook, Serve, Delicious! 3?!** with Access Delicious. Alt+A opens the settings of the mod in the first two games. In the third they are in the game's options, under Gameplay, Accessibility.
- **Killer Instinct** with the [Killer Instinct Accessibility Mod](https://github.com/skluttrell/killer-instinct-accessibility-mod), about 53 GB. The mod is a test version. For about ten seconds after the first screen, the game ignores keys.
- **Dragon Ball Z: Kakarot** with [KakarotAccess](https://github.com/Ali-Bueno/dbz-kakarot-access), about 66 GB. Use a game controller. F1 repeats, F2 reads the controls on the screen. This mod doesn't accept launch options of your own for the game.
- **Final Fantasy I**, **II**, **III**, **IV**, **V** and **VI Pixel Remaster** with the [Core Screen Reader](https://github.com/bladestorm360/FFPRCore-Screen-Reader), about 1 GB each.
- **Final Fantasy VII**, the edition of 2026, with the [Final Fantasy VII Accessibility mod](https://github.com/skluttrell/Final_Fantasy_VII_Accessibility), about 5 GB. The setup adds [FFNx](https://github.com/julianxhokaxhiu/FFNx), a graphics driver that the mod needs, and starts the game without its launcher.
- **Final Fantasy VIII**, the edition of 2013 and not the Remaster, in English, with the [FF8 Accessibility Mod](https://github.com/ampage87/FFVIII-Accessibility-Mod), about 4 GB, also with FFNx and without the launcher. The mod is a test version made for Windows' own voice. SerrebiOS hands what it says to Linda, so her speed and volume count, not the mod's keys for them.
- **Final Fantasy X HD Remaster** with the [FFX Screen Reader](https://github.com/bladestorm360/FFX-X2-Screen-Reader), about 40 GB. It starts Final Fantasy X without the launcher. The mod doesn't read Final Fantasy X-2.
- **Final Fantasy XII The Zodiac Age** with its [Screen Reader](https://github.com/bladestorm360/FFXII-Screen-Reader), about 31 GB.
- **Final Fantasy Resonance** with [FFRSAccess](https://github.com/derbruedi/ffrs-accessibility), about 15 GB. The mod is a test version. Its audio description of the films isn't included.
- **Hogwarts Legacy** with [Wandsong](https://github.com/matalvernaz/wandsong), about 90 GB.
- **Soulcalibur VI** with [Soul Guide](https://github.com/buu420/soul-guide), about 20 GB. Keep the game in English. F8 repeats. The mod is a test version and needs .NET from Microsoft. The setup asks you before it downloads that.

Start Linda, open the entry and wait. It installs Steam if you don't have it, and Steam asks you to sign in. Then it chooses Proton for the game, downloads the game to a Steam folder with enough room, installs the mod and starts the game. The first time, Steam may ask you to accept the game's license. After that, start the game from the same entry or from Steam. The mods update themselves when the game starts. If a mod can't be installed, a notification says why, and the game starts without it.

I don't own these games. I tested the setup with each mod in Proton, with a small Windows program in place of the game, and the mods of Killer Instinct, Soulcalibur VI and Final Fantasy loaded there. Each speech library of the Final Fantasy mods spoke through Linda. Nobody has confirmed yet that they read the real games on SerrebiOS. A mod fits certain versions of its game, so after an update of the game it can be silent until its maker updates it.

Final Fantasy IX and XIV have no mod that can be installed this way.

Newer images include them. On an older installation, find **serrebios-game-access** in App Store or run `sudo dnf install game-access`. To take a mod out, run the game's command with `remove`: `ff1-access remove` to `ff8-access remove`, `ff10-access remove`, `ff12-access remove`, `ff-resonance-access remove`, `csd1-access remove`, `csd2-access remove`, `csd3-access remove`, `ki-access remove`, `kakarot-access remove`, `sc6-access remove` or `hogwarts-access remove`.

### Fighting games with Windows PC ports

Run `sudo dnf install --refresh serrebios-game-access` to install or update the launchers. Start Linda and open the game from app search. Paste the Linux path to the extracted Windows port folder and press Enter. The launcher remembers that folder. To change it, run the command below followed by the new folder path in quotes.

Use a separate writable folder for each port. Supply your own game data. The launchers download the accessibility mods, verify their SHA-256 hashes and start them through Proton. The mods need the Windows versions of the ports.

- **Mortal Kombat 9 (Lauta)**, `mk9-access`. Choose the [Lauta port](https://github.com/machinebreak/mk9-lauta/releases) folder containing `mk9.exe`. For a fresh setup, enter the path to your Xbox 360 Komplete Edition disc image or extracted folder when prompted. [MK9 Access](https://github.com/BlindChallengerX/MK9Access/releases) loads as a plugin.
- **Dragon Ball Z Budokai 1 HD**, `budokai1-access`. Set up the [first HD port](https://github.com/novapowers0/DBZ-Budokai-1-HD-Collection) first. Choose the folder containing `dbz1.exe`.
- **Dragon Ball Z Budokai 3 HD**, `budokai3-access`. Set up the [third HD port](https://github.com/novapowers0/DBZ-Budokai-3-HD-Collection) first. Choose the folder containing `dbz3.exe`. Both commands use the separate [Budokai Access](https://github.com/BlindChallengerX/BudokaiAccess/releases) mod downloads.
- **Soulcalibur II Recomp**, `sc2-access`. Choose the [Windows recomp](https://github.com/tmcleroy/soulcalibur2-recomp/releases) folder with both `soulcalibur2.exe` and `soulcalibur2-launcher.exe`. [Soulcalibur II Access](https://github.com/BlindChallengerX/SoulcaliburIIAccess) needs your Xbox disc image. The launcher requests Direct3D 11 on first setup. If it crashes, keep `SC2Access/launch.log` from that folder.
- **Soulcalibur III Recomp**, `sc3-access`. Choose the [Windows recomp](https://github.com/TheBozos/SoulCaliburIII_Recomp/releases) folder containing `SC3 Launcher.exe`. [Soulcalibur III Access](https://github.com/Bartholomue/Soul-Calibur-3-Access) works best with the US disc.

**If Soulcalibur II stops with code 2 and `save:journal-unreadable`**, close every copy of the game. Open `sc2-access` and choose the same port folder, even if you already installed Soulcalibur II Access yourself. The launcher checks `user/Soulcalibur II/logs/game.log`. Press Enter to retry unchanged. Type `YES` only if you want to try a fresh save folder. The launcher renames the entire `saves` folder to `saves.before-recovery` and keeps it beside the new one. To restore it, close the game, move the new `saves` folder aside and rename `saves.before-recovery` back to `saves`.

Game updates can break mods. Gameplay and in-game speech still need confirmation.

### MelonLoader for other games

Many accessibility mods for games made with Unity need MelonLoader, which loads them into the game. Install the game in Steam, then open **MelonLoader for Steam games** from app search and type the number of your game. It installs the newest MelonLoader when the game starts through Steam, connects it to Proton, and opens the game's folder. Most mods go into the folder **Mods** there. The mod's own guide says what goes where.

MelonLoader doesn't make a game speak by itself: you need a mod for that game. Some games need .NET 6 from Microsoft, and the setup asks you before it downloads that. If a mod needs a certain older version of MelonLoader, copy that into the game first. The setup leaves it alone.

In a terminal, `steam-melonloader` does the same, and `steam-melonloader remove` takes it out. I tested it with Daggerfall Unity and a small mod, in Proton. It's in the same package as the games above.

### Steam Big Picture

If Steam's normal windows are hard to use, open **Steam Big Picture** from app search. It shows Steam in one window, made for the arrow keys, Enter and Escape, or a game controller. The setups of games then open Steam in Big Picture too, until you open Steam the normal way again. I have not tested how well Linda reads it. The screen reader that Valve built into Big Picture is only in SteamOS.

### Browser games

These games have entries in app search and open in windows of their own, in Chrome, Chromium or Brave. Most of them were made accessible by [matalvernaz](https://github.com/matalvernaz).

- **Cookie Clicker Access** is Cookie Clicker with its accessibility mod. The command downloads the mod from its newest release.
- **Trimps**, and **Trimps with AutoTrimps**, which plays the same saved game for you
- **DodecaDragons**
- **Festerwood**, **Goblin Inc.**, **MagicTap**, **Space Company** and **Swarm Simulator** open from the internet.

Your saved games stay in `~/.local/share/serrebios-browser-games`, apart from your normal browser. Newer images include these games. On an older installation, find **serrebios-browser-games** in App Store or run `sudo dnf install browser-games`.

### Forza Motorsport

**Forza Motorsport** in app search installs and starts the Steam game Forza Motorsport, app 2440510, with [forza-motorsport-linux](https://github.com/volcmen/forza-motorsport-linux), an experimental project by volunteers. People have played the game with it on Arch Linux and Manjaro. On SerrebiOS I have tested parts of the setup, the Xbox sign-in and Linda with a small Windows program in place of the game. I don't own the game, so I can't promise that it runs or how much of it Linda reads. The game has its own narrator and blind driving assists.

You need the game in your Steam account, a Microsoft account, about 190 GB of free space, and one file from Microsoft, `xgameruntime.dll`. Steam from Flatpak doesn't work.

Start Linda, open **Forza Motorsport** and type y to begin. It first looks for the Microsoft file in your Downloads folder, on USB sticks, and on the Windows disk if this computer also has Windows. If it doesn't find the file, a window opens. You decide where to get the file. Press Tab to move between the buttons:

- **Get it from Microsoft's web page** explains how to take the file out of [Microsoft's developer kit](https://www.nuget.org/packages/Microsoft.GDK.Windows), without Windows. The kit's license allows using it only to develop and test Windows games, so read it and decide yourself. Nobody has tried this file with the game on SerrebiOS yet.
- **Get it from a Windows computer** explains how to install [Gaming Services](https://apps.microsoft.com/detail/9mwpm2cqnlhn) there and copy `C:\Windows\System32\xgameruntime.dll` to a USB stick.
- **Choose the file** is for a file you already have, wherever it is.
- **Stop** ends the setup. Open Forza Motorsport again to continue.

The first two show the steps as text, and a button that opens the web page. Press Ctrl+Home to read the text from the top. The file goes into your Downloads folder, and its name must stay `xgameruntime.dll`. A USB stick works too. You do nothing else with it: the setup finds it, closes the window, copies the file to the right place and goes on by itself.

The rest is automatic: Steam downloads the game to one of its folders with enough room, the computer stays awake, and the setup installs its own version of Proton. Near the end, a notification asks you to sign in to Xbox. Your computer asks for its password first, because Xbox registers the computer with its hardware number. Linda reads the sign-in page like any web page. Then the game starts. If it stops while your profile loads, open it again. From then on, **Forza Motorsport** starts the game directly.

For menu speech, start Linda before Steam. In Forza's Accessibility settings, enable **Screen Narrator**. The experimental adapter sends Windows Runtime speech requests to Linda, using her voice and rate. It needs no Microsoft voice files. The adapter has been tested with a Windows test program. We haven't verified which speech requests the game makes. Driving assists and voice chat have separate settings.

If the adapter causes trouble, close the game and put `FORZA_LINDA=0 ` before `forza-motorsport run %command%` in Steam's Launch Options for this game. Remove that prefix to try again. After a forced shutdown, let one launch with the adapter exit normally to restore Wine's speech setting.

Newer images include it. On an older installation, find **serrebios-forza-motorsport** in App Store or run `sudo dnf install forza-motorsport`.

`forza-motorsport status` checks the setup, `forza-motorsport login` signs in again, and `forza-motorsport remove` takes the setup away but leaves the game. Invitations from Xbox friends don't appear by themselves. The setup turns off Steam Input for this game, because controllers work in it only that way. If the picture freezes or the screen goes black with an AMD graphics card, turn off ray tracing in the game's graphics settings. That helped another player on Linux.

Battle.net isn't included. It runs under the same Wine, in the games prefix at `~/.local/wine64`, the prefix Audiogame Manager uses. Don't use `~/.wine` for games: that prefix belongs to Linda.

To install Battle.net and Hearthstone:

1. Download `Battle.net-Setup.exe` from [battle.net](https://www.battle.net/).
2. Run it in the games prefix from MATE Terminal: `WINEPREFIX=~/.local/wine64 wine ~/Downloads/Battle.net-Setup.exe`
3. When the install finishes, close the sign-in window without signing in. Start Battle.net again and sign in then.
4. Install Hearthstone from inside Battle.net. It goes into the same prefix. Signing in and downloading the game, about 10 GB, are your own steps.

If the sign-in window comes up blank, add `WINE_SIMULATE_WRITECOPY=1` in front of the command you run it with.

The included `serrebi-hearthstone-access` helper downloads the community accessibility patch when you run it. Use `serrebi-hearthstone-access apply` after installing Hearthstone and after game updates. The patch itself is a separate download. Nobody has confirmed yet that the game speaks under Wine.

The [Hearthstone guide](hearthstone.md) has the full walkthrough, from installing the three packages to applying the patch and fixing a broken Battle.net.

## Windows programs

SerrebiOS runs Windows programs through Wine. When you first open Windows Notepad, wait for **Starting Notepad** to close. Wine is preparing its new profile in the background, and you don't need to press Enter. On an installed system, this can also happen at login.

To copy local audio files from foobar2000, select the tracks in the playlist and press **Ctrl+C**. Open the destination folder in Caja and press **Ctrl+V**. Streams have no local file to copy. Cut in foobar2000 removes tracks from the playlist and leaves the original files in place.

Copy and paste also works between Caja and other Windows programs that share files. Use **Copy** to keep the originals. If a program requests a move when you cut files, pasting can remove the originals.

Linda connects to Windows programs through a bridge that SerrebiOS sets up in Wine at login, and sets up again when Linda changes. The OpenEVV voices are installed there too, so Windows programs that speak through SAPI have a voice to use. None of this happens in the live session, because a Wine profile takes about 1 GB.

## Search the web

Press the Windows key, type **Search** and open **Search**. Type what you're looking for and press Enter, and you land in a list where each result reads its name, then its description, then its URL, then the search engines that found it. Enter opens one in your default browser. The context menu copies the URL or opens it in any browser you have.

Alt+T picks the type of search, such as images, news or music, and Alt+E searches again. Results come from my SearXNG at [search.serrebiradio.com](https://search.serrebiradio.com). Ctrl+Comma opens Settings, where you turn search engines on and off or switch to an instance of your own. The [Search README](https://github.com/serrebidev/serrebi-search#readme) has every key.

You don't have to open it first: tap the Windows key, type what you want to know, and press Enter. App search says nothing when no app matches.

Search arrives with the normal system updates.

## What I changed under the hood

SerrebiOS is Fedora's MATE edition underneath, with the same packages, SELinux turned on and Fedora's signed startup files. These are the smaller things I changed, in case you wonder why something isn't like plain Fedora.

**Accessibility**

- Accessibility is on from the start for every kind of program, including Flatpaks. On plain Fedora you turn it on yourself.
- SELinux blocks braille from reaching Linda and the login screen on Fedora. A small extra rule allows just that.
- The first account can read the keyboard directly, through the `input` group, because FastSMRW's invisible interface needs it. The catch is that any program you run could do the same. If you don't use FastSMRW, run `sudo gpasswd -d "$USER" input` and log in again.

**Sound**

- Speakers and headphones come before a monitor's HDMI or DisplayPort sound, because a silent monitor is a bad place for your screen reader to end up.
- The ASUS ROG Strix GL10CS can think its speakers are unplugged. On that PC, SerrebiOS turns the jack detection off.

**Network and time**

- The computer keeps the name you gave it. Fedora could take a new one from your internet provider with every connection.
- If you install offline, the time zone is looked up the first time you're online. That only happens if the installer couldn't find it.

**Size**

- Translations are kept for all European languages and the twelve most spoken languages in the world. The other known ones are left out of the image.
- Also left out: the rescue system from the build, Qualcomm firmware that isn't for PC modems, debug data and most developer manuals. The installer makes a rescue system of its own.

**Windows games**

- The kernel's `ntsync` is loaded, so Wine can use it.

Want to see or change the details? All of it is in the [overlay folder](../overlay) and the [setup script](../kiwi/config-hook.sh) on GitHub.
