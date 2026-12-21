# Minecraft

Minecraft Java runs accessibly on SerrebiOS with [United Minecraft](https://github.com/blindgoofball/united-Minecraft), a community mod by NibbleNerds, under the GNU GPL, version 3. The current release is 2.6.1, for Minecraft 26.4.1. The mod is client-side only: it works on any vanilla server, and nothing has to be installed on the server.

## What the mod does

- **Narration.** Coordinates, health, time, what is in front of you, chat, books, signs, titles, the scoreboard and boss bars, spoken on demand or as they change.
- **The Scanner.** Cycle through nearby storage, workstations, mobs, items, ores, trees, crops, terrain, biomes, structures, players and your own map markers. Hear what is there, lock on to it, or have the mod walk you to it.
- **Navigation.** Auto-Walk, including ladders and swimming, a way out of water, elytra landing help, Eye of Ender tracking and Structure Voices.
- **Combat.** A lock-on mode, a sound-based Beacon mode, bow aiming by ear and a hostile radar.
- **Audio awareness.** Fall warnings, durability and tool warnings, Wall Tones, and navigation and mining radars.
- **Building and mining.** A Build Mode with a cursor you move by keyboard, and keyboard navigation of menus, containers and the advancements tree.

The full key bindings are in the project's own documentation, in `docs/keybindings.md` in the project. Every binding can be changed in the mod's own Keybindings screen.

## What SerrebiOS installs

New builds include `serrebi-united-minecraft`, Java 25, both Fabric and NeoForge versions of the mod, and Fabric API. If the setup command is missing, find the package in the **App Store** under **Serrebi apps** or run the following command in MATE Terminal.

```sh
sudo dnf5 install serrebi-united-minecraft
```

Run the setup command once for your account. It downloads the Fabric installer.

```sh
serrebi-united-minecraft-setup
```

The setup stages a Fabric Loader profile for Minecraft 26.4.1 into `~/.minecraft`, and puts Fabric API and the mod into `~/.minecraft/mods`. Run it again after the package updates to stage the new version the same way.

The game itself is not included. Minecraft is your own purchase, and SerrebiOS does not provide it.

## Start the game

Open **Minecraft Launcher** from app search or run `minecraft-launcher`. First use downloads the official launcher and starts it with screen reader support enabled. Sign in with your own account. Choose the staged Fabric profile for Minecraft 26.4.1 and start the game. Another launcher that uses `~/.minecraft` can also use this setup.

The first time the mod runs, it turns Minecraft's narrator on for you. Press **F6** for the mod's Settings.

## How speech works

Start Linda before opening the game. The mod's Prism library calls Linda through her Orca-compatible D-Bus service. The game log calls this backend `Orca` even when Linda is speaking. If you hear a different voice, check that Linda is running and restart the game. A sandboxed launcher may block access to the desktop session bus or use a separate game directory.

## The NeoForge option

The package also carries the mod's NeoForge jar. NeoForge is the project's documented alternative loader, but its current build for Minecraft 26.4.1, 26.4.1.3-beta, is a beta. Fabric is the project's recommended default, and it is the one the setup command stages. To stage NeoForge instead, run `serrebi-united-minecraft-setup --neoforge`: it downloads that beta installer from NeoForge's own Maven server, runs it, and puts the mod's NeoForge jar into `~/.minecraft/mods`.

## Limits

- The bundled Prism library has been tested with Linda. In-game narration requires a separate Minecraft installation.
- The mod follows Minecraft 26.4.1. A newer Minecraft version needs a matching mod release first. The DNF repository's update watch picks new mod releases up as they appear.
- A program still has to be accessible itself, and this mod is what makes Minecraft accessible. Other mods are not covered by it.
