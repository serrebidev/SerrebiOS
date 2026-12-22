# Hearthstone on SerrebiOS

I'll be honest up front: this is the hard one. Battle.net is barely usable with a screen reader, and whether Hearthstone talks under Wine is untested, so I can't promise you that it does. Read [Speech and limits](#speech-and-limits) before you start.

If you still want to try, this page takes you all the way through: installing the packages, preparing the games prefix, installing Battle.net and the game, and applying the Hearthstone Access patch. The [user guide](user-guide.md#steam-lutris-and-battlenet) has the short version, and covers Steam, which is separate and comes from RPM Fusion.

Hearthstone runs under Wine, through Blizzard's Battle.net program. Both are Blizzard's: you sign in with your own Blizzard account, and the downloads come from Blizzard when you install. SerrebiOS supplies the Wine setup around them, in three packages from its own repository at dnf.serrebiradio.com.

## The games prefix

Games live in the games prefix at `~/.local/wine64`. It is a 64-bit Windows 10 prefix, the same one Audiogame Manager uses, so audio games and Hearthstone share it.

Don't use `~/.wine` for games. That prefix belongs to Linda, your screen reader, and nothing on this page touches it.

## What to install

The image already has the stage and access helpers. The first time you run the stage helper, it installs **serrebi-hearthstone-deps** itself, so only people who set up Battle.net have to download Lutris and the 32-bit libraries. If you're on an older installation and the helpers are missing, run this in MATE Terminal:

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

It works only on the existing games prefix, `~/.local/wine64`, and it's safe to run again. Here's what it does:

- Installs the core fonts with Winetricks if they are not in the prefix already. Battle.net needs Arial.
- Sets the DXVA2 backend registry value to `va` in the prefix.
- Writes a pre-seeded `Battle.net.config` with hardware acceleration turned off, along with the other settings the Battle.net install scripts use.
- Downloads Blizzard's `Battle.net-Setup.exe` from battle.net into `~/Games`. It's downloaded when you run the helper; no Blizzard files are in the package.
- Writes two launchers in `~/Games`: `install-battlenet.sh` and `play-battlenet.sh`. Both run in the games prefix and both set `WINE_SIMULATE_WRITECOPY=1`, which is the fix for a blank sign-in window.

If the helper says the games prefix was not found, it has done nothing. The prefix has to exist first, and Audiogame Manager creates it when it installs a game. So install an audio game with it, then come back.

## Battle.net

Install Battle.net:

```sh
~/Games/install-battlenet.sh
```

When the install finishes, Battle.net opens a sign-in window. Close it without signing in. I know that feels backwards, but signing in on the first run, straight after the installer, is the step that goes wrong.

Start Battle.net again and sign in then:

```sh
~/Games/play-battlenet.sh
```

If Blizzard asks for Authenticator approval, approve it in the Battle.net mobile app on your phone.

This is the rough part. The Battle.net client is a Chromium window that barely reads with a screen reader. You may need sighted help to sign in, or a lot of patience. That's Blizzard's client, and nothing in the SerrebiOS packages can fix it.

## Hearthstone

Install Hearthstone from inside Battle.net, with Battle.net's own Install button for the game. It installs into the games prefix, at `drive_c/Program Files (x86)/Hearthstone` under `~/.local/wine64`.

The download is about 10 to 11 GB, so how long it takes depends on your connection.

Then start the game from inside Battle.net, the same way as on Windows.

## Hearthstone Access

Hearthstone doesn't talk by itself. Hearthstone Access is a community patch that makes it.

The patch has no licence and contains Blizzard-derived code, so I don't redistribute it and it isn't inside any package. The `serrebi-hearthstone-access` helper downloads the current patch from the project's own site, [hearthstoneaccess.com](https://hearthstoneaccess.com/), at run time and stages it on your computer.

After Hearthstone is installed, apply the patch:

```sh
serrebi-hearthstone-access apply
```

Without `apply`, the helper only stages the patch: it downloads the current one and saves it, without touching the game. The `apply` step stages first if there is no staged patch yet, then copies the patch into `drive_c/Program Files (x86)/Hearthstone` in the games prefix.

You'll do this again after every Hearthstone update, because an update replaces the game files and removes the patch. Fetch the current one and apply it:

```sh
serrebi-hearthstone-access stage
serrebi-hearthstone-access apply
```

## Speech and limits

- Battle.net's client is a Chromium window that barely reads with a screen reader. Expect the sign-in and the game install inside it to be the hard parts, and you may need sighted help for them.
- Hearthstone has no speech of its own.
- Hearthstone Access speaks through Windows screen readers or SAPI under Wine. The games prefix does have SAPI voices, from Audiogame Manager.
- Whether that speech works in the games prefix is untested. The game may run and say nothing. The packages get everything ready, but they're not a promise that it talks. If you get it talking, or don't, tell us in the [Telegram group](https://t.me/SerrebiProjects).

## Troubleshooting

### The sign-in window is blank

This is a known Battle.net problem under Wine. The fix is `WINE_SIMULATE_WRITECOPY=1`, and it's already set in both launchers the stage helper writes, so use the launchers in `~/Games` rather than starting Battle.net another way. If you ever run either one with `wine` directly, put it in front of the command:

```sh
WINEPREFIX=~/.local/wine64 WINE_SIMULATE_WRITECOPY=1 wine <program>
```

### Battle.net stops working after one of its own updates

Battle.net updates itself, and sometimes an update breaks it under Wine. Work through these in order:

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

The update removed the patch. That's expected, and it happens every time. Fetch the current patch and apply it again, as in the [Hearthstone Access](#hearthstone-access) section. Don't skip the stage step and reapply an old copy: the patch has to match the game version.
