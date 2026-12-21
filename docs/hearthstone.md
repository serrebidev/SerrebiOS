# Hearthstone on SerrebiOS

This page walks through getting Hearthstone running on SerrebiOS: installing the packages, staging the games prefix, installing Battle.net, installing the game, and applying the Hearthstone Access patch. The [user guide](user-guide.md#steam-lutris-and-battlenet) has the short version. Steam is separate: it comes from RPM Fusion and is covered in the user guide, not here.

Hearthstone runs under Wine, through Blizzard's Battle.net program. Battle.net and the game are Blizzard's, you sign in with your own Blizzard account, and the downloads come from Blizzard at install time. SerrebiOS supplies the Wine setup around them, in three packages from its own repository at dnf.serrebiradio.com.

Read the speech section before you start. Battle.net is not meaningfully usable with a screen reader, and whether Hearthstone talks under Wine is untested. This page does not promise that it talks.

## The games prefix

Games live in the games prefix at `~/.local/wine64`. It is a 64-bit Windows 10 prefix, the same one Audiogame Manager uses, so audio games and Hearthstone share it.

Do not use `~/.wine` for games. That prefix belongs to Linda, the screen reader. Nothing on this page touches it.

## What to install

The image includes the stage and access helpers. The first time you run the stage helper, it installs **serrebi-hearthstone-deps** itself, so Lutris and the 32-bit libraries are only downloaded by people who set up Battle.net. On an older installation, run this command in MATE Terminal if the helpers are missing.

```sh
sudo dnf install serrebi-hearthstone-deps serrebi-hearthstone-stage serrebi-hearthstone-access
```

- **serrebi-hearthstone-deps** is a metapackage. It pulls in Wine, Winetricks and Lutris, and the 32-bit libraries Battle.net and Hearthstone need: the 32-bit Mesa Vulkan drivers (which resolve to the freeworld i686 build), the 32-bit Vulkan loader, the 32-bit Mesa DRI, GL and EGL libraries, and the 32-bit gnutls, openldap, libgpg-error and sqlite libraries.
- **serrebi-hearthstone-stage** is the helper that prepares the games prefix and writes the Battle.net launchers, covered in the next section.
- **serrebi-hearthstone-access** is the helper that fetches and applies the Hearthstone Access patch, covered below.

## Staging the prefix

Run the stage helper once:

```sh
serrebi-hearthstone-stage
```

It works only on the existing games prefix, `~/.local/wine64`, and it is safe to run again. It does these things:

- Installs the core fonts with Winetricks if they are not in the prefix already. Battle.net needs Arial.
- Sets the DXVA2 backend registry value to `va` in the prefix.
- Writes a pre-seeded `Battle.net.config` with hardware acceleration turned off, along with the other settings the Battle.net install scripts use.
- Downloads Blizzard's `Battle.net-Setup.exe` from battle.net into `~/Games`. The setup program is downloaded at run time; no Blizzard files are in the package.
- Writes two launchers in `~/Games`: `install-battlenet.sh` and `play-battlenet.sh`. Both run in the games prefix and both set `WINE_SIMULATE_WRITECOPY=1`, which is the fix for a blank sign-in window.

If the helper says the games prefix was not found, it has done nothing. The prefix has to exist first; Audiogame Manager creates it when it installs a game.

## Battle.net

Install Battle.net:

```sh
~/Games/install-battlenet.sh
```

When the install finishes, Battle.net opens a sign-in window. Close that window without signing in. Signing in on the first run, straight after the installer, is the step that goes wrong.

Start Battle.net again and sign in then:

```sh
~/Games/play-battlenet.sh
```

If Blizzard asks for Authenticator approval, approve it in the Battle.net mobile app on your phone.

Be aware of what this step is like. The Battle.net client is a Chromium window and is not meaningfully screen reader accessible. The sign-in may need sighted help, or patience working through a window that does not read. That is a limit of Blizzard's client, not something the SerrebiOS packages can fix.

## Hearthstone

Install Hearthstone from inside Battle.net, with Battle.net's own Install button for the game. It installs into the games prefix, at `drive_c/Program Files (x86)/Hearthstone` under `~/.local/wine64`.

The download is about 10 to 11 GB. Signing in, choosing the game and waiting for the download are your own steps, and how long they take depends on your connection.

Start the game from inside Battle.net, the way you start it on Windows.

## Hearthstone Access

Hearthstone itself has no speech. Hearthstone Access is a community patch that patches the game to speak.

The patch has no licence and contains Blizzard-derived code, so SerrebiOS does not redistribute it and it is not inside any package. The `serrebi-hearthstone-access` helper downloads the current patch from the project's own site, [hearthstoneaccess.com](https://hearthstoneaccess.com/), at run time and stages it on your computer.

After Hearthstone is installed, apply the patch:

```sh
serrebi-hearthstone-access apply
```

Run with no argument, the helper only stages the patch: it downloads the current one and saves it, without touching the game. The `apply` step stages first if there is no staged patch yet, then copies the patch into `drive_c/Program Files (x86)/Hearthstone` in the games prefix.

Run it again after every Hearthstone update. An update replaces the game files and removes the patch, so after an update, fetch the current patch and apply it again:

```sh
serrebi-hearthstone-access stage
serrebi-hearthstone-access apply
```

## Speech and limits

- Battle.net's client is a Chromium window and is not meaningfully screen reader accessible. Expect the sign-in and the game install inside Battle.net to be the hard parts; you may need sighted help for them.
- Hearthstone itself has no speech of its own.
- Hearthstone Access speaks through Windows screen readers or SAPI under Wine. The games prefix does have SAPI voices, from Audiogame Manager.
- Whether the patch's speech works in the games prefix is untested until the game is installed. It may run without speech. The packages make everything ready; they are not a promise that it talks.

## Troubleshooting

### The sign-in window is blank

That is the known Battle.net rendering problem under Wine. The fix is `WINE_SIMULATE_WRITECOPY=1`, and it is already set in both launchers the stage helper writes, so use the launchers in `~/Games` rather than starting Battle.net another way. If you ever run the setup program or the launcher with `wine` directly, put it in front of the command:

```sh
WINEPREFIX=~/.local/wine64 WINE_SIMULATE_WRITECOPY=1 wine <program>
```

### Battle.net stops working after one of its own updates

Battle.net updates itself, and an update can break it under Wine. Work through these in order:

1. Run the stage helper again. It restores anything it staged that the update undid: the core fonts check, the DXVA2 value, the `Battle.net.config` with hardware acceleration off, and the two launchers.

   ```sh
   serrebi-hearthstone-stage
   ```

2. Refresh the runner and dependency packages, so Wine, Winetricks, Lutris and the 32-bit stack are the current ones from the repositories:

   ```sh
   sudo dnf update serrebi-hearthstone-deps serrebi-hearthstone-stage serrebi-hearthstone-access
   ```

   If an update is not offered and you still suspect a damaged install, reinstall them:

   ```sh
   sudo dnf reinstall serrebi-hearthstone-deps serrebi-hearthstone-stage serrebi-hearthstone-access
   ```

3. Start Battle.net again with `~/Games/play-battlenet.sh`. If it opens to a sign-in window, close it and start it once more before signing in, the same as after a fresh install.

### Hearthstone stopped speaking, or a patch error after a game update

The update removed the patch. That is expected. Fetch the current patch and apply it again, as in the Hearthstone Access section above. Do not reapply an old staged copy after an update without staging first: the patch has to match the game version.
