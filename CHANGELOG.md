# Changelog

What's new in each release, newest first. If something here sounds useful, the [user guide](docs/user-guide.md) explains how to use it.

## Desktop update for installed systems, January 1, 2027

- **Blender is gone.** Its menu entry and its App Store listing are removed. Installing Blender also pulled in the ROCm compute libraries, over 2 GB that nothing else on SerrebiOS used.

- **The menus are shorter.** Gone: the pro sound-card tools (Echomixer, Envy24 Control, HDSP Mixer and their relatives), blivet-gui, Character Map, dconf Editor, SELinux Troubleshooter and the Problem Reporting windows. No longer shown: Wine's own applets (Minesweeper, Wordpad, Regedit, Help, OLE Viewer), the GTK demos and icon browsers, and a few other entries nobody opens. Every language and input method stays as it was, and XTerm is still there for Fenrir Terminal, it just has no menu entry of its own.

- **Less running in the background.** The file indexer still keeps its index up to date, but at the lowest priority, so it never slows the desktop down. The picture viewer, the help browser, the stock Fedora wallpapers and the Breeze and Bluecurve icon themes are gone, and three programs no longer start at login: the location demo, the installer leftover and Evolution alarm pop-ups. Printing stays as it was.

- **Remove Applications cannot break the machine from its Applications view.** That view names apps as the menu names them, and it never offers the pieces SerrebiOS cannot run without: the login screen, the desktop, sound, speech, the screen readers, everything in /etc/dnf/protected.d, and whatever those packages need. Removing a wallpaper package once removed the login manager and the whole session with it; from this view, that cannot happen. All packages still lists everything, with Fedora's own protection as the guard there.

- **File Search finds files on a NAS and other network shares.** Open the share in Caja, and its files are in the results with everything else. A slow server does not hold up the rest. See [File Search](docs/user-guide.md#file-search).

## Desktop update for installed systems, December 31, 2026

- **File Search** is new. Press **Windows+F** and type a part of a name: the results come while you type, as in Everything on Windows. It reads your home folder and connected disks again each time you open it, so new files are there. MATE Search Tool is still in the menu for searching inside files. See [File Search](docs/user-guide.md#file-search).
- **Transcribe Audio** is new. It turns a recording or video into text or subtitles with Whisper, on your own computer. It uses NVIDIA, AMD and Intel graphics cards, and the processor when there is none. Every control has a name and works from the keyboard. See [Transcribe Audio](docs/user-guide.md#transcribe-audio).
- **System Sounds** is new. You hear when you log in, log out or shut down, and when a USB device is connected or disconnected. The sounds are KDE's Ocean. Choose one of seven other packs, add the Windows or Mac sounds from your own disk, use your own files or turn each one off. The sounds start at your next login. See [System Sounds](docs/user-guide.md#system-sounds).
- **Braille** works again after a crash or a power cut. BRLTTY could mistake a leftover lock file for a running copy of itself, and then Linda could not reach the braille display until a restart.
- **Speech and sound keep working when the memory is full.** Linux ended the user's sound, speech and desktop services first, which could log you out while the program that used the memory kept running. Now the biggest program is ended first. This starts at your next login.
- **Speech comes back after the sound restarts.** Speech Dispatcher crashed when it spoke or stopped speaking after losing its connection to the sound. SerrebiOS now has its own build with the fix from its developers and one more of ours.
- **Screen brightness stays where you put it.** On battery, MATE forgot the brightness you chose and dimmed the screen again and again, down to black. It now remembers your choice on battery and on the charger, and only you can turn the screen fully dark. Windows+Fn+Right makes it brighter on the Lenovo IdeaPad Slim 3 15IRU8.
- **The installer shows the right serial number** for SATA disks. It could show part of the model name with it, which did not match the label on the disk.
- **Quieter browsers.** Firefox, Brave and Chrome start without promotions and most AI buttons, and tab names in Brave, Chrome and Edge no longer include memory use. Brave's new tab page went from 68 elements to 9. Google is the default search engine in Firefox, Brave and Chrome. [What changed and how to undo it](docs/user-guide.md#quieter-browsers).
- **The cheat sheet opens by itself only once,** the first time you log in. It is still in the menu and on the desktop.
- **The mail button on the panel** opens Evolution. It pointed to Thunderbird, which isn't installed, so the button was missing. It appears at your next login, and Windows+number counts it too.
- **Tapping the touchpad** to click is turned on at the login screen. The login screen always tried to, but the program it needs was missing.
- **Fewer errors in the system log**, at startup, at login and when NextDNS is out of reach.
- **Google Chrome, Discord and Fenrir Terminal** are in the menu only when they are installed. Before, choosing one that was missing did nothing.

## Desktop update for installed systems, December 30, 2026

- **Several Google Drive accounts at once.** Open **Add Google Drive account**, type a name and sign in. Each account has its own folder in `~/Cloud`, connects by itself at login and appears in Caja's side pane. With more than one, **Google Drive** opens a list of them. Your first account stays as it is. See [Cloud storage](docs/user-guide.md#cloud-storage).
- **Rclone Manager** has a **Connect at login** check box for every cloud account, so you don't have to open them again after a restart.
- **Data Disks** is new. It connects a second disk or partition at every startup, and shows the label, model and serial number of each. See [Data Disks](docs/user-guide.md#data-disks).
- **USB sticks stay cooler.** They kept running even when nothing used them. USB sticks now sleep after 30 seconds without use and external disks after 5 minutes, and wake up by themselves. See [USB sticks and disks](docs/user-guide.md#usb-sticks-and-disks).
- A loose charger that connects and disconnects many times no longer keeps a laptop from changing its power mode.
- **Installer, from the next ISO on:** it names each disk by its serial number and partition labels, and asks one last time before it writes, saying which disk will be erased and which ones stay untouched. It is built into the ISO, so there is nothing to set up.
- **SerrebiOS Cheat Sheet** opens at login and is available on the desktop and in app search. It includes dictation, speech recovery, keyboard shortcuts and an offline guide. Uncheck it in Startup Applications to skip it at login.
- Laptops switch to Power Saver when unplugged or started on battery. Plugging in restores Performance and keeps PCI graphics and audio devices awake. You can still choose a different profile until the next charger change or restart.

## Desktop update for installed systems, December 29, 2026

- **Side Party** uses Direct3D 9 in Audiogame Manager to prevent a Wine crash when you choose Exit. Existing per-game DLL settings are preserved.
- **Copy files from Windows programs into Caja.** Select local tracks in foobar2000, press Ctrl+C, then press Ctrl+V in a folder. The file clipboard starts at your next login.
- **A nearly empty battery now shuts the laptop down.** MATE was set to hibernate, which SerrebiOS cannot do without a swap partition. If you chose another action yourself, it stays.
- **Zoom updates** try again when the network is not ready yet, as after sleep.
- **Software Updates** lists only the system updates that will be offered for installation. Steam and Wine no longer show up as updates that never install. An update that needs a package its other repository has not published yet says it is waiting for matching packages.
- **Drivers** in the App Store does the same: it lists only driver updates that will be offered for installation, and names those that are waiting for matching packages separately. It also offers **Solaar** when a Logitech Unifying, Bolt or Lightspeed receiver is plugged in.
- **GameMode** no longer tries to disable the kernel split-lock mitigation, avoiding denied authorization requests when launching games.

## 45.20261228.1

This image includes the December 28 desktop update described below. Existing installations can get the same changes through **Software Updates**.

- **Braille** setup now recognizes Fedora’s commented example and applies the connection settings for the first user and login screen. This prevents BRLTTY from accumulating open process handles as Linda looks for a display. Existing custom authentication settings are preserved. Restart after updating.
- **Notification History** keeps recording after the first notification. If a power loss interrupted the last entry, the next notification still appears.
- **Background updates** retry their notification at the next check if your desktop was unavailable.
- **Rclone Manager** uses the corrected folder address when you retry Nextcloud with a different username. If the setup service cannot start or returns an invalid HTTP response, the window reports the problem.
- **Windows+Shift+M** and **Windows+Home** return you to the window you were in. With Firefox open, the focus could land in Firefox instead.
- **Online Accounts** includes the Google Drive backend on the live image even when DNF skips optional packages.

## 45.20261228

Installed systems already get this with their normal updates. The changes are in the December 27 desktop update below.

Known problems in this image:

- **Notification History** keeps only the first notification after you log in. A coming desktop update fixes it, so install updates after you install SerrebiOS.

## Desktop update for installed systems, December 28, 2026

- **Laptops answer faster on the charger.** The processor stays at full speed, waiting programs get it sooner, memory is freed ahead of time and the sound chip stays awake. On battery everything goes back to saving power. Before, another power service could undo the full speed. A power mode you choose yourself stays until the charger comes or goes.
- **Alt+Tab answers at once.** Before, it drew a small picture of every open window first, so it got slower with each window. It shows their icons now. Programs also faded in as they came to the front and did not answer Linda until that was done, most of all those with long lists, such as BlindPilot and Sona Telegram. That fade is off. Both start after you log in again.
- **Visual effects are off.** Windows have no shadows or transparency, the text cursor does not blink, and panels and the desktop background do not animate. To get shadows back, run `gsettings set org.mate.Marco.general compositing-manager true`.
- **Updates finish sooner.** Automatic updates, and updates of Linda, programs and containers, no longer wait for everything else to finish with the processor and disk.
- **Desktop updates reach older systems again.** Systems that had not yet received the RHVoice repository could not install any desktop update since December 28. They update again by themselves. If you want the RHVoice voice slt there, run `sudo dnf install rhvoice-voice-slt`.
- **Automatic updates work with Docker.** On computers with Fedora's Docker, the new Docker repository stopped every automatic update since December 28, because nobody could accept its key. Its key is trusted now, and Docker's own `containerd.io` replaces Fedora's `containerd` and `runc`. If your updates are stuck, open **Software Updates** once and choose **Update all**, or run `sudo dnf upgrade` and accept Docker's key.
- **Google Drive is one step again.** Open **Google Drive** from app search, or from **Cloud storage** in Caja. Sign in to Google in the browser and choose **Allow**, and your files open in Caja. No terminal and no questions. If Google blocks the sign-in, it helps you make a free key of your own. See [Cloud storage](docs/user-guide.md#cloud-storage).
- **Rclone Manager adds accounts without the terminal.** Choose **Add account**, pick a service such as Nextcloud, OneDrive, Proton Drive or a Windows shared folder, and fill in a short form or sign in through the browser. It tests the connection, says what is wrong, and opens your files in Caja. **Remove account** is new too. See [Cloud storage](docs/user-guide.md#cloud-storage).
- **An interrupted Google Drive sign-in** can be started again. Before, `serrebi-rclone-gdrive-setup` took the half-made account for a finished one and Google Drive never connected. Programs can also save into the folder now, and after a crash the folder comes back by itself.
- **The notification about background updates** now arrives. Before, it never did.
- **Linda comes back** also when the accessibility service needs a long time to start again.
- **Online Accounts is new.** Add a Google, Microsoft 365, Nextcloud or WebDAV account once, and its files are in Caja's side pane. Fedora had dropped Google Drive there, and its window did not work with the keyboard. Both work here. Sign out and in again after the update. See [Cloud storage](docs/user-guide.md#cloud-storage).
- **Linda stays quick after Ctrl+Alt+N.** That shortcut started her without the priority she gets at login. The memory reserved for her now works too, so a busy computer does not push her out to disk. The memory part starts after a restart.
- **Notification History is a window now**, not a terminal. Press Enter to go to the program that sent a notification, or open its link, copy it, delete it, or delete all. It also opens when an entry is damaged. See the [user guide](docs/user-guide.md).
- Setting up **Ubuntu** no longer stops when Mozilla's server does not answer.

## Desktop update for installed systems, December 27, 2026

- **Dell Precision 3480 and other Raptor Lake laptops** now get hardware video decoding on their Intel graphics. Everything on that laptop works except its Broadcom 58200 fingerprint reader, which has no Linux driver yet.
- **Docker CE and Microsoft Edge repositories** are included, next to Fedora, RPM Fusion Free and Nonfree, Brave, Chrome, Mozilla, RHVoice and the driver repositories. No testing repository is turned on.
- **Notification History** in app search reads back notifications you may have missed, newest first, and a notification now says when system updates have been installed in the background. It is sent to the session of the person Linda is configured for, with their Linda settings.
- **RHVoice is installed** with the English voice slt, so `rhvoice` appears in Speech Dispatcher without extra steps. More voices install from its repository, and updates to them arrive with the normal system updates.
- **Telegram Desktop is no longer included.** Sona Telegram is the Telegram client in the image. Telegram Desktop stays available in the App Store if you want it back.
- **Swap is faster.** It now fills the whole memory as compressed RAM with the quickest settings to read it back, which measured about 85 times faster than swap on an NVMe disk. If you changed the swap settings yourself, yours are kept. This part takes effect at the next restart.
- **Game Access** adds [five fighting game launchers](docs/user-guide.md#fighting-games-with-windows-pc-ports) for Mortal Kombat 9, Dragon Ball Z Budokai 1 and 3 HD and Soulcalibur II and III. They install speech mods for your Windows ports. No games are bundled.
- Open **Speech Dispatcher Voice** to choose eSpeak NG for your account. ReLoq C remains the default. Linda keeps her own voice.
- Open **Tailscale** from app search to copy your addresses or press Alt+T for settings. Once you authorize your account, the tray icon starts at login.
- You can now install [RHVoice voices](docs/user-guide.md#rhvoice) from axelek.pl through DNF. The update enables the repository and leaves your current voice unchanged.
- On computers that mistake ordinary headphones for a headset, the built-in microphone stays available. You can still choose a headset microphone in Sound Preferences. After updating an installed system, log out and back in.

## 45.20261226.3

Installed systems already get this with their normal updates.

- **Games from Steam** no longer hang at "Running install script", as Forza Motorsport did. A helper of Linda's could stay behind after a game closed, and Steam waited for it forever. The same is fixed for games outside Steam that use umu-launcher. Restart the computer once after the update.
- The setups of games say when they wait for Steam to finish an installation. Before, they said nothing for up to five minutes.

## 45.20261226.2

Installed systems already get this with their normal updates.

- **Eleven Final Fantasy games** are new in app search: **I** to **VI Pixel Remaster**, **VII**, **VIII**, **X**, **XII** and **Resonance**. Each entry installs the game from your Steam account with its accessibility mod, and starts it. The mods speak through Linda, also the one for VIII, which was made for Windows' own voice. Nobody has tried them with the real games on SerrebiOS yet. See [Games that speak through Prism](docs/user-guide.md#games-that-speak-through-prism).
- **MelonLoader for Steam games**, new in app search, prepares any Unity game from Steam for its accessibility mod. See [MelonLoader](docs/user-guide.md#melonloader-for-other-games).
- **32-bit games** that speak through Prism reach Linda now, not only 64-bit ones.
- **Steam Big Picture**, new in app search, opens Steam in one window for the arrow keys or a controller. The setups of games follow it. See [Steam Big Picture](docs/user-guide.md#steam-big-picture).
- **Game sound** should stutter less on slow computers when a program speaks through Speech Dispatcher. Speech made PipeWire work in very short steps, for the game too. This helps after the next login.
- **Drivers** installs the drivers for Xbox's wireless adapter and for DisplayLink docks and USB monitors when it finds one, and offers OpenRazer for Razer devices. See [Drivers](docs/user-guide.md#drivers). Drivers for older Samsung and Xerox printers and Brother label printers are included.
- **TeamTalk** is in the menu once again. Systems from an older ISO kept its old entry next to the new one. The same is fixed for Godot and Lutris.
- **FastPlay, FastGH, FastEdit, FastSMRW, Postroom, Sona Media Center, Sona MUD and Sona Tools** update again on systems from an older ISO. That ISO installed them without a package. The daily update now replaces such copies with the packages by itself. Your settings stay.
- **Forza Motorsport**: the setup no longer stops with "composed host or Prepare plan changed" after you restart the computer in the middle of it, or after you install the game again or move it. If you delete the game's Windows folder, the setup makes it again. Open Forza Motorsport again to go on where it stopped. If you start the game from Steam before the setup is finished, a notification says so. Before, the game started without Xbox.
- **Linda** says a Windows game's title once. She repeated it whenever the game reported its window again, or when her helper in the game had to restart, as in Killer Instinct. This works after the next login.
- **Dragon Ball Z: Kakarot** no longer crashes when its accessibility mod starts. The same fix is in **Final Fantasy VIII**, **XII** and **Resonance** and in **Hogwarts Legacy**, whose mods could crash in the same way.
- When a game's mod can't be updated without internet, the notification says so instead of showing a broken message.

## 45.20261226

Installed systems already get this with their normal updates, except the seven Steam games, the browser games, Sona Telegram and the other programs from Sona, which you install yourself.

- **Equalizer**, new in app search, shapes the sound of every output and microphone, like Equalizer APO on Windows. It opens files from Equalizer APO, Peace, AutoEq and Squiglink, has presets, and corrects about 6000 headphones by name. Every change is heard at once, and Linda reads all of it. PipeWire does the work inside each device, so changing a setting never disconnects the sound. See [Equalizer](docs/user-guide.md#equalizer).
- **Spatial audio for headphones**, in Equalizer, plays the surround sound of games and films all around you.
- Settings of gaming headsets, such as battery, hearing your own voice, lights and noise cancelling, are in Equalizer for the 60 or so models that HeadsetControl knows, from Logitech, SteelSeries, Corsair, HyperX, Audeze, Sony and others. SerrebiOS adds the **Razer Kraken V3 Pro** with its vibration. This one is new and has not been tried with a real headset yet.
- **Fenrir reads the text consoles**, from the login prompt on. Press Ctrl+Alt+F3 to try it. Before, they were silent, because Fedora draws them in a way no screen reader can read. See [Text consoles](docs/user-guide.md#text-consoles).
- **Seven more Steam games with speech** are included: **Cook, Serve, Delicious!** 1, 2 and 3, **Killer Instinct**, **Dragon Ball Z: Kakarot**, **Soulcalibur VI** and **Hogwarts Legacy**. Each has its own entry in app search, which installs the game from your Steam account with its accessibility mod, and starts it. Nobody has tried them with the real games on SerrebiOS yet. On an installed system, find **serrebios-game-access** in App Store or run `sudo dnf install game-access`. See [Games that speak through Prism](docs/user-guide.md#games-that-speak-through-prism).
- **Games and mods that speak through Prism** now speak through Linda, in Steam and in umu-launcher. Before, most of them were silent.
- **FastSMRW:** R, B, F and the other letters work again after FastSMRW starts with its window hidden, which it does if you hid the window and use the invisible interface. Before, the window ignored every key once you brought it back. FastSMRW now comes from its newest source, because its download can be older.
- **Paperback** and **codestats** follow the build of every change instead of the last numbered release. **EasyMark** and Linda's key helper for Wayland are built from their newest source, because their downloads were old. A daily check now finds any other app whose download falls behind its source.
- **Sona Telegram** is included, a Telegram client made for screen readers and laid out like Unigram on Windows. It makes voice and video calls: Alt+Shift+V calls with your camera on, and Alt+V switches the camera during a call. On an installed system, find it in App Store or run `sudo dnf install sona-telegram`.
- More programs from Sona are in App Store: Sona Chat for Mumble, SonoBus, Sona Jukebox, Sona Studio, Station, Virtual Cables, AudioVault, Talking Maps, Fun with Language, Space Battles, Sona Magnifier, Sona Virtual Machines, Codex Access and Alt+F4 Closer. See [Programs from Sona](docs/user-guide.md#programs-from-sona).
- **Accessible browser games** are included: Cookie Clicker with its mod, Trimps, DodecaDragons, Festerwood, Goblin Inc., MagicTap, Space Company and Swarm Simulator, each in a window of its own. On an installed system, run `sudo dnf install browser-games`. See [Browser games](docs/user-guide.md#browser-games).
- **Plex**, **Emby**, **Sonarr**, **Radarr**, **Prowlarr** and **Jackett** are in App Store. They aren't installed until you choose them. See [Media servers](docs/user-guide.md#media-servers).
- Ten programs from matalvernaz are in App Store, such as genericMud, PlayPalace, Ficary and Audiobook Converter. See [Programs from matalvernaz](docs/user-guide.md#programs-from-matalvernaz).
- The repositories of **Visual Studio Code** and **Tailscale** are set up, and stay off until you turn them on. See [Repositories you can turn on](docs/user-guide.md#repositories-you-can-turn-on).
- **NextDNS** comes back by itself after it was out of reach for a moment. Before, one short network problem at startup left you with the network's own DNS until you connected again.
- **Forza Motorsport**: the setup no longer stops with "composed prefix module is invalid" if you tried the game with another Proton before.

## 45.20261224

Installed systems already get this with their normal updates, except Civilization V Access, Street Fighter V Access, Forza Motorsport, Shadow Rine and Magic: The Gathering Arena, which you install yourself.

- **pCloud** is a cloud provider now, next to SeaDrive, Dropbox and OneDrive. Press Shift+F10 in Caja and choose **Cloud storage**, **pCloud**, or open pCloud from app search. The first time, it downloads pCloud's own app, always the newest version. **Share link** on a file or folder in your pCloud copies a link to it. See [Cloud storage](docs/user-guide.md#cloud-storage).
- pCloud works with Linda. Started the way pCloud does it, its windows are silent, so SerrebiOS starts it with accessibility turned on, also at login.
- **umu-launcher** is included. It runs Windows games that need Proton, without Steam. Audiogame Manager needs it for A Hero's Call, Entombed and Shadow Rine, which it lists as Shadow Line. Installed systems get it with their normal updates. Without it, these games did not install. See [Shadow Rine](docs/user-guide.md#shadow-rine).
- **Steam** is set up for Linda. However you start it, its accessibility is on. Windows games from Steam are connected to Linda by themselves, without launch options, so games that speak through NVDA speak through her. Before, such a game often never started, or Steam showed it as running forever. Steam's overlay is off, because it takes Shift+Tab and can't be read. See [Steam](docs/user-guide.md#steam-lutris-and-battlenet).
- **Civilization V Access** is included. It installs Civilization V from your Steam account with the Civ V Access mod, and starts it. Linda reads its menus, and you play with the keyboard. On an installed system, find it in App Store or run `sudo dnf install civ5-access`. See [Civilization V](docs/user-guide.md#civilization-v).
- **Street Fighter V Access** is included. It installs Street Fighter V from your Steam account with the mod of the same name, and starts both. The mod speaks through Linda. Nobody has tried it with the real game on SerrebiOS yet. On an installed system, find it in App Store or run `sudo dnf install sfv-access`. See [Street Fighter V](docs/user-guide.md#street-fighter-v).
- **Forza Motorsport** is included. It installs the Steam game Forza Motorsport, sets it up, signs you in to Xbox and starts it. You bring one file from Microsoft. A window with buttons explains where to get it and where it goes. This is experimental, and nobody has played the game on SerrebiOS yet. On an installed system, find it in App Store or run `sudo dnf install forza-motorsport`. See [Forza Motorsport](docs/user-guide.md#forza-motorsport).
- **Shadow Rine** is included. It installs the audio game, sets it to English and to speech through Linda, and starts it. On an installed system, find it in App Store or run `sudo dnf install shadow-rine`. See [Shadow Rine](docs/user-guide.md#shadow-rine).
- **Magic: The Gathering Arena** is included. It installs the free card game from Wizards of the Coast with the Accessible Arena mod, and starts it. The mod speaks through Linda, and you play with the keyboard. You don't need Steam. On an installed system, find it in App Store or run `sudo dnf install mtg-arena`. See [Magic: The Gathering Arena](docs/user-guide.md#magic-the-gathering-arena).
- **OSARA** is included, so the audio editor REAPER speaks through Linda. REAPER itself isn't included: install it from its website. On an installed system, run `sudo dnf install osara`, then log out and in. See [REAPER with OSARA](docs/user-guide.md#reaper-with-osara).
- **Arcadelux** and **Tekken 3** start in Audiogame Manager. It installs the compiler that their speech needs. They speak through Linda.
- **A Hero's Call** installs much faster in Audiogame Manager, and speaks through Linda from the start, also if you played it before. It installs one version of Microsoft's .NET instead of five, and no longer waits several minutes after each one while nothing happens. It first tells you which Microsoft files it downloads, and you decide whether to install it. The shorter waits also help other games that need .NET.
- Find **Antigravity CLI** from Google in app search, or run `agy`. It downloads on first use, like Claude Code and Codex, and updates daily.
- **Windows+O** reads the text in the picture of a window that says nothing, with OCRdesktop. See [Windows that say nothing](docs/user-guide.md#windows-that-say-nothing).
- **AntiMicroX** is included, for playing keyboard games with a gamepad. SerrebiOS's version has a fix: Fedora's crashed or stopped sending keys after the Quick Set window closed. On an installed system, run `sudo dnf install antimicrox`.
- **Skullgirls 2nd Encore** from Steam: SerrebiOS chooses its Windows version, whose menus speak through your screen reader. Its Linux version is silent. Nobody has tried it on SerrebiOS yet. The launch option `linda --wine-exec %command%`, which keeps Steam games from opening, is taken out by itself.
- **Manamon** and **Manamon 2** speak through Linda. Until now they spoke over her with a Windows voice, because their own screen reader setting starts turned off. SerrebiOS turns it on once.
- **MewPark** by Brynify is new in the SerrebiOS repository. It's an amusement park and water park you visit online with other people, and play by ear. It speaks through Linda. You need a free Brynify account, which you can create in the game. It isn't in the image: find it in App Store or run `sudo dnf install mewpark`.
- **Tab** goes around the desktop: from the desktop to the new **Super** button, then the running apps, the system tray and the desktop again. Shift+Tab goes the other way. See [Windows shortcuts](docs/user-guide.md#windows-shortcuts).
- Background services that belong to your account restart after the daily update when they changed. Before, systemd said `Failed to set unit properties: Bad message` and left the old ones running.
- The panels are named **System tray** and **Running apps**, and every part of them has a label. Linda says only the name of a window and whether it's minimized. Before, she said "unknown", or read long descriptions.
- New in the SerrebiOS repository, to install from App Store: **PortkeyDrop**, an accessible program for SFTP, FTP and WebDAV file transfers by nick6489; **TTRadioBot**, also by nick6489, which plays internet radio in a TeamTalk channel; and **NVGram**, an accessible Telegram client by ashu-choudhury.
- App Store has **Recently added** first under Browse: the 20 newest apps in the SerrebiOS repository, newest first.
- **RS Games Client** starts, and speaks through Linda. Until now it closed again at once.
- Windows programs with a voice of their own use your Linda settings: her voice, speed, pitch, inflection, volume and sample rate. They follow when you change them in Linda. This works while she uses ReLoq C, her usual synthesizer.
- Other games from Audiogame Manager also speak through Linda when you start them from app search, not only from Audiogame Manager itself.
- Windows audio games that speak through NVDA now speak through Linda. In a game that asks for a screen reader, choose NVDA. Without Linda they still use Speech Dispatcher.
- Steam, Lutris, Blender and Godot no longer need a terminal window to stay open while they run. A terminal opens only the first time, to install the program, and you can close it when the program starts.

## 45.20261223.2

- SerrebiOS starts from USB sticks made with Ventoy before 1.1.18. Until now it stayed on the SerrebiOS logo forever, without speech, on every computer. Fedora 45 moved a folder that older Ventoy versions write to.
- It also gets past the logo on sticks whose files are on NTFS, which is what Rufus's ISO mode makes on computers that start in BIOS mode. DD mode is still the right choice in Rufus. See [Boot and install](docs/user-guide.md#boot-and-install).
- Every image is now started from raw, Ventoy and NTFS sticks before it's released, with its own start menu, and has to speak each time.
- Linda is a package in the SerrebiOS repository now, `getlinda-linda`, built from every change her developers make. She updates with your other software, usually within hours of a change, and your computer no longer spends time building her every night.
- Linda reads the message you are writing in Evolution. Before, she opened browse mode there and took what you typed for commands.
- Casting has new keys: **Windows+C** casts the whole computer, and **Windows+W** casts one window. Ctrl+Shift+C copies in terminals again, and Ctrl+Shift+W closes the window in browsers again. An installed system has them after the next login.
- Minecraft Launcher and Muse always download their newest version, and update every day. Until now each was fixed to one version, and would have refused to install after its maker changed it.

## 45.20261223

- **Ctrl+Shift+C** casts the whole computer to a TV or speaker, and **Ctrl+Shift+W** casts one window. The list shows every Chromecast, AirPlay, DLNA and UPnP device it finds. AirPlay carries sound only. In terminals, Ctrl+Shift+C no longer copies: use the Edit menu. See [Casting](docs/user-guide.md#casting).
- Casts stay much closer to live. On a Chromecast the picture starts sooner and settles a couple of seconds behind, even when the screen is blank or nothing moves, which used to put it up to 20 seconds behind. Sound on AirPlay speakers arrives more than a second sooner than before.
- The window list and the device list in the casting window have names for the screen reader.
- **Your phone on this computer**, in Bluetooth Pairing, works: the programs that show an iPhone's or Android phone's screen were missing.
- Bluetooth pairing codes are spoken again. The program for that has stopped at login since its last update.
- **Search**, in app search, searches the web and reads the results as a plain list: name, description, URL and the search engines that found it. It arrives with the normal system updates. See [Search the web](docs/user-guide.md#search-the-web).
- **App search** searches the web when no app matches: press Enter and Search opens with the results. It speaks only when an app matches.
- Flatpaks, and what you installed with npm, pip, uv, pipx, rustup or Nix, now update once a day by themselves. So do Claude Code, Codex and the other AI tools SerrebiOS downloads for you, which used to stay at a fixed version. See [Automatic updates](docs/user-guide.md#automatic-updates).
- Fedora updates now come from Fedora's main server as well as its mirrors. A mirror can be a day behind, and your computer then missed updates until the next one. The newest version always wins now.
- **Choose when to update**, Alt+W in Software Updates, sets how often each source updates: every hour, 6 hours, day or week, or never.
- App Store, Browse has separate sections for Serrebi apps, Orinks apps, masonasons apps and accessible apps by other developers. Those apps are now in the topics too, before the others, so BlindRSS is also under News and social media. Every app has one topic, and there are new ones for AI assistants, web browsers, news and social media, phones, remote access and money.
- **Remove Applications** no longer risks waiting forever when Arch is set up, or when you close its terminal early. When it removes a Debian, Ubuntu or Arch program, that program's menu entry and command go too.
- The daily Debian, Ubuntu and Arch update no longer gets stuck when App Store or a terminal starts the same one at that moment. It also no longer fails every day because of one half-finished download.
- Programs you open from Debian, Ubuntu or Arch during the daily update stay open when the update ends.
- Flatpak apps can open links in your browser and show the windows for opening and saving files. The service for that never started on MATE.
- Enter on a book, a Word file or a presentation in Caja opens it in Paperback, or in LibreOffice if you installed it. EPUB and Word files used to open in the archive manager. Enter on an MSI file starts the Windows installer in Wine.
- App Store lists Debian and Ubuntu updates, and all details of their packages, when the system language is not English.

## 45.20261222

- **DNS Configuration**, in app search, switches between NextDNS, Cloudflare (1.1.1.1), Google, Quad9, OpenDNS, AdGuard, CleanBrowsing, CIRA Canadian Shield, DNS4EU, about 30 other free choices and your own DNS servers. See [DNS Configuration](docs/user-guide.md#dns-configuration).
- App Store no longer gets stuck on "Searching repositories…" when it lists a category, searches or checks for updates. Browse lists AUR apps, and one slow source no longer holds back the others.
- In App Store, Alt+C, Alt+D and Alt+V always say which section opened. Pressed again, they check again and go to the results. Before, they could be silent.
- Lenovo Vantage, in app search, has the battery, USB charging, fan and Fn key settings of Lenovo laptops. The image also has the drivers for Thunderbolt devices and for calculations on Intel graphics (OpenCL).
- Laptops run at full processor speed on the charger and save power on battery. The file search index waits for the charger.
- On battery, PCIe devices use less power. When the processor is busy, Linda and the accessibility service come before other programs.
- Debian, Ubuntu and Arch update completely, once a day and from Software Updates. Before, Debian was left out, and Ubuntu and Arch held back every package you had not installed yourself, security updates included.
- App Store, Browse, Serrebi apps also lists the Sona programs, Postroom, Fenrir, FastRoute, Whisper, Fauxdacious and OpenEVV. Installed systems get this through DNF.
- Orca on the login screen uses your ReLoq C settings, speed and volume from the desktop. It never drops below 70 percent and is never muted.
- Installed systems check for updates every hour instead of once a day.
- The computer keeps its own name after sleep and when networks change, which stops the SELinux alerts about systemd-hostnamed. The live session no longer renames the PC, which caused the same alert.

## 45.20261221

- Rebuilds reuse KIWI package downloads and verified Evolution RPMs. Successful builds discard the temporary image tree and Linda export.
- Keep the kernel headers required by akmods so the Broadcom Wi-Fi and Sound Blaster AE-9 drivers can rebuild after kernel updates.

## 45.20261220

- **Windows+B** moves to the notification area again. It now puts the keyboard focus on the panel first, so the arrow keys work in the notification area and Linda reads each icon.
- [Upgrade an existing installation](docs/user-guide.md#upgrade-an-existing-installation) through the signed DNF repository. The desktop update fixes a conflict with Fedora's Orca package. Run `serrebios-install-image-apps` separately if you want the full app selection, including apps you previously removed.
- Find Claude Code, OpenAI Codex, Muse Code and muse.ai in app search. The launchers download each tool on first use. Sign in with your own account when you choose to run it.
- The image adds WhatSnap, Paperback, AGNow, GNOME Calculator, Google Chrome and Tor Browser. Installed systems download Discord, Edge, Signal and Portal for Teams alongside Bitwarden and Zoom.
- Blender, Godot, Steam and Lutris are no longer in the image. Their menu entries install the package on first start, on an installed system with an internet connection. The Hearthstone dependency package is installed by the staging helper on its first run instead of with the image.
- Fenrir, FastRoute, Whisper, Fauxdacious and OpenEVV are now packages in the signed DNF repository, like the Sona programs, and update with the system. The image carries no compiler, Go, CMake or development libraries for them, and upgraded systems get the packages through serrebios-desktop, which also turns off the old daily source-build timers.
- [United Minecraft](docs/minecraft.md), a Minecraft Launcher shortcut and [Hearthstone setup helpers](docs/hearthstone.md) are included. The games and Battle.net require separate downloads.
- App Store supports Snap, Flathub Beta and Mozilla channels. Remove Applications lists installed software by source. Ubuntu and Arch programs can run alongside Debian programs.
- Linda handles session speech. Orca handles sign-in. Speech Dispatcher can follow Linda’s ReLoq C settings. The desktop adds FastSMRW keyboard mappings and WireGuard tools.
- The image keeps translations for European languages, including Russian, and the twelve most spoken languages worldwide. It omits selected developer manuals, Talking Clock, Talking Maps and the previously bundled Sona games.
- The Sona programs by chasecichorz (Sona Media Center, Sona MUD, Postroom and the sona-tools helpers) are now packages in the signed DNF repository and update with the system, instead of rebuilding from source on each computer. No Sona games are included.

## 45.20261219.2

- App Store lists the apps of masonasons, trypsynth, orinks, getlinda and AGNow next to the Serrebi apps. Press Alt+B, choose **Serrebi apps**, then press Alt+L.
- App Store installs and updates from current package lists. Before, installing a newly added app could fail with "No match for argument".
- The driver list checks for updates again, instead of waiting for an answer about the repository key.
- The included blindDL and BlindPilot leave out debug data again.

## 45.20261219.1

This version was not published as an image. 45.20261219.2 includes its changes.

- Added FastGH by masonasons and a Serrebi apps category in App Store. Press Alt+B, choose **Serrebi apps**, then press Alt+L. [Browse the signed DNF catalog](https://dnf.serrebiradio.com/).
- Replaced the dedicated Google Drive setup with Rclone Manager. Open configured remotes in Caja and disconnect them with keyboard shortcuts. See [Cloud storage](docs/user-guide.md#cloud-storage).

## 45.20261219

- NVIDIA's driver is no longer in the image. The installer detects your hardware and downloads the driver only if your PC needs it. See [Drivers](docs/user-guide.md#drivers).
- Windows' shortcuts work, such as Windows+E, Windows+R and Windows+1 to Windows+0. They follow the list of [LinDeck](https://github.com/aaron-gh/LinDeck). See [Windows shortcuts](docs/user-guide.md#windows-shortcuts).
- **Copy share link** and **Copy download link** now work in OneDrive and Dropbox folders too, as in SeaDrive and Google Drive. See [Cloud storage](docs/user-guide.md#cloud-storage).
- Internet addresses are looked up through NextDNS, encrypted, which blocks most ads, trackers and malicious sites. See [NextDNS](docs/user-guide.md#nextdns) to turn it off.
- Braille displays work when you plug them in. BRLTTY starts by itself, and Linda and Orca use it. See [Braille](docs/user-guide.md#braille).
- On the Lenovo IdeaPad Slim 3 15IRU8, the right Control key is the Applications key.
- Linda includes the Serrebi Add-on Store. See [Add-ons for Linda](docs/user-guide.md#add-ons-for-linda).
- New keys bring speech back, and important events are spoken. See [Speech and spoken messages](docs/user-guide.md#speech-and-spoken-messages).
- **Alt+Shift+D** types what you say, without sending it anywhere. See [Dictation](docs/user-guide.md#dictation).
- Talking Clock, Talking Maps, Sona Media Center, the Postroom mail program and many audio games are included, with a client for MUDs. See [Programs from Sona](docs/user-guide.md#programs-from-sona) and [Audio games](docs/user-guide.md#audio-games).
- The driver for the Broadcom Wi-Fi of many older Intel Macs is in the image and needs Secure Boot off.
- Updates that fail because the PC is offline, such as just after waking up, try again by themselves.
- Wine can use the kernel's `ntsync` for Windows games.
- The download is 7.7 GB instead of 9.57 GB. It leaves out debug data, a spare boot image, firmware for ARM phones and Bitwarden. An installed system downloads Bitwarden from Flathub a few minutes after it first goes online. To prevent this, run `sudo systemctl disable --now bitwarden-install.timer`.

## 45.20261218.1

- The Windows key search restarts by itself if it stops, and a slow tap still opens it.
- OpenEVV voices in Windows programs start at full volume. Voices you already adjusted keep your settings.
- New microphones and other inputs start at 31% (20000 of 65536). WirePlumber remembers later changes.
- The context menu in SeaDrive folders has **Copy share link** and, for files, **Copy download link**.
- If the PC was offline when the installer opened, the installed system sets its time zone the first time it goes online.
- Google Drive joins the cloud services. Sign in through the browser and choose **Allow**. Its files have the same **Copy share link** and **Copy download link** items.
- BlindRadio, an accessible internet radio player, is included.
- blindDL 0.28.2 lets Linda read its search results, queue and other lists. Ctrl+Tab moves between its tabs.
- **Change boot option**, in app search and its Power menu, lists the systems this computer can start, such as Windows and SerrebiOS. Restart into one once, or make it the default.
- `apt-get` and Debian programs work, with the non-free, backports, source and popular outside repositories. See [Debian programs](docs/user-guide.md#debian-programs).
- Fenrir speaks with ReLoq C at the same speed as Linda.
- Evolution 3.63 or newer is built from GNOME's development branches, with matching Data Server and EWS builds. The login keyring stores Google sign-in tokens and unlocks with your login password.
- Bitwarden Desktop is included from Flathub's stable channel. Software Updates includes its Flatpak updates.
- Open iCloud from app search or Caja. Evolution can also sync iCloud mail, calendars and contacts.
- Linda says the volume or screen brightness percentage after you press their keys.
- On laptops whose camera reports its shutter, such as the Lenovo IdeaPad Slim 3 15IRU8, Linda says "Camera shutter open" or "Camera shutter closed" when you slide it while a program uses the camera. At other times, open **Check camera shutter** from app search. It turns the camera on for a few seconds and saves no picture.
- On the Lenovo IdeaPad Slim 3 15IRU8, Windows+Fn+Up and Windows+Fn+Down change the volume, and Windows+Fn+Left and Windows+Fn+Right change the screen brightness. Fn and the arrows alone are still Page Up, Page Down, Home and End.

## 45.20261218

- The [Drivers tool](docs/user-guide.md#drivers) lists your hardware and its drivers.
- [Telegram and Zoom](docs/user-guide.md#telegram-zoom-and-bitwarden) are available.
- The [Sound Blaster AE-9](docs/user-guide.md#sound-blaster-ae-9) is supported.

## 45.20261217.1

- App search has Folders and Power after the results. See [App search and power](docs/user-guide.md#app-search-and-power).
- **Windows+D** shows the desktop and returns to your app when pressed again, as Ctrl+Alt+D does. **Windows+M** minimizes every window on the current workspace and moves to the desktop. **Alt+F1** opens the Applications menu on the panel.
- [WiFi Settings](docs/user-guide.md#wifi-settings) connects to networks and says whether it worked.

## 45.20261217

- Linda starts with ReLoq C for new users. Existing profiles keep their settings.
- New audio outputs start at 70%.
- A tap on the Windows key or Alt+F3 opens app search.
- Pluma is included for plain text. Evolution provides mail, contacts and calendars, including Exchange support. LibreOffice and Thunderbird are available in the App Store after installation. The image omits network switch firmware, Node.js manuals and cached sources for Fauxdacious and OpenEVV. Their first automatic update downloads the sources again.

### Image size audit

The 45.20261215 image contained two kernels and two rescue images. This release keeps the newer kernel and its rescue image. For future remasters, check for obsolete kernels, kernel development packages and rescue entries before packing.

The following figures are unpacked sizes from the previous image. Compression varies by file.

- LibreOffice, Thunderbird and the headless Java runtime occupied about 1,029 MiB. Pluma was already present through MATE and is now an explicit dependency.
- The two source caches occupied 550 MiB. Spectrum and Prestera switch firmware occupied 173 MiB, and Node.js manuals occupied 49 MiB.
- Optional Amazon S3 upload support for the `sos` diagnostic tool occupied 125 MiB. Install `python3-boto3` to use that upload destination. Local diagnostic reports still work.
- The build retains the 3,093 MiB Nix tree for Linda, speech engines, Braille support and desktop audio firmware. Wine core, Mono and development files account for 1,952 MiB and support Windows apps and audio games.
- Firefox runs the installer. Both browsers remain available.

See the [desktop app review](APP-AUDIT.md) for the decisions by task.
