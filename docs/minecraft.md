# Minecraft

Yes, you can play Minecraft Java with a screen reader on SerrebiOS. What makes it work is [United Minecraft](https://github.com/blindgoofball/united-Minecraft), a community mod by NibbleNerds, under the GNU GPL, version 3. The current release is 2.6.1, for Minecraft 26.4.1. It's client-side only, so you can join any vanilla server without anyone installing anything there.

## What the mod does

- **Narration.** Coordinates, health, time, what is in front of you, chat, books, signs, titles, the scoreboard and boss bars, spoken on demand or as they change.
- **The Scanner.** Cycle through nearby storage, workstations, mobs, items, ores, trees, crops, terrain, biomes, structures, players and your own map markers. Hear what is there, lock on to it, or have the mod walk you to it.
- **Navigation.** Auto-Walk, including ladders and swimming, a way out of water, elytra landing help, Eye of Ender tracking and Structure Voices.
- **Combat.** A lock-on mode, a sound-based Beacon mode, bow aiming by ear and a hostile radar.
- **Audio awareness.** Fall warnings, durability and tool warnings, Wall Tones, and navigation and mining radars.
- **Building and mining.** A Build Mode with a cursor you move by keyboard, and keyboard navigation of menus, containers and the advancements tree.

That's a lot of keys. The full list is in `docs/keybindings.md` in the project, and you can change every one of them in the mod's own Keybindings screen.

## What SerrebiOS installs

New builds include `serrebi-united-minecraft`, Java 25, both Fabric and NeoForge versions of the mod, and Fabric API. If the setup command is missing, find the package in the **App Store** under **Accessible apps by other developers**, or run this in MATE Terminal:

```sh
sudo dnf5 install serrebi-united-minecraft
```

Then run the setup command once for your account. It downloads the Fabric installer.

```sh
serrebi-united-minecraft-setup
```

It puts a Fabric Loader profile for Minecraft 26.4.1 into `~/.minecraft`, and Fabric API and the mod into `~/.minecraft/mods`. When the package updates, run it again to get the new version in place.

The game itself isn't included. You buy Minecraft yourself.

## Start the game

Open **Minecraft Launcher** from app search or run `minecraft-launcher`. The first time, it downloads the official launcher and starts it with screen reader support turned on. Sign in with your own account, choose the Fabric profile for Minecraft 26.4.1 and start the game. Prefer another launcher? If it uses `~/.minecraft`, it can use this setup too.

The first time the mod runs, it turns Minecraft's narrator on for you. Press **F6** for the mod's Settings.

## How speech works

Make sure Linda is running before you open the game. The mod's Prism library talks to her through her Orca-compatible D-Bus service, so the game log says `Orca` even when it's Linda speaking. If you hear a different voice, check that Linda is running and restart the game. A sandboxed launcher may block access to the desktop session bus or use a separate game directory.

## The NeoForge option

Most people should stick with Fabric. It's what the project recommends and what the setup command uses. NeoForge is the documented alternative and its jar is in the package too, but its current build for Minecraft 26.4.1, 26.4.1.3-beta, is a beta. To use it anyway, run `serrebi-united-minecraft-setup --neoforge`: it downloads that beta installer from NeoForge's own Maven server, runs it, and puts the mod's NeoForge jar into `~/.minecraft/mods`.

## Limits

- The bundled Prism library has been tested with Linda. To hear the game itself, you need your own Minecraft installation.
- The mod follows Minecraft 26.4.1. A newer Minecraft version needs a matching mod release first. The DNF repository watches for new mod releases and picks them up as they appear.
- This mod makes Minecraft itself accessible. It doesn't do that for other mods you add.
