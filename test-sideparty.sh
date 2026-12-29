#!/bin/bash
# Test per-game Wine settings without touching the player's games or starting Wine.
set -eu
helper=$(dirname "$0")/overlay/usr/local/bin/serrebios-games-linda
HOME=$(mktemp -d)
export HOME
trap 'rm -rf "$HOME"' EXIT
export XDG_RUNTIME_DIR=$HOME PATH=$HOME:$PATH
prefix=$HOME/.local/wine64
game="$prefix/drive_c/Program Files/Side Party"
mkdir -p "$game"
touch "$prefix/user.reg"
cat >"$HOME/wine" <<'WINE'
#!/bin/bash
printf '%s\n' "$WINEPREFIX" "$@" >>"$HOME/calls"
WINE
chmod +x "$HOME/wine"
# No Linda bridge in this test. The game settings still need to apply.
run_helper() { bash "$helper" || [ "$?" = 1 ]; }
run_helper
test ! -e "$HOME/calls"
touch "$game/SideParty.exe"
run_helper
printf '%s\n' "$prefix" reg add 'HKCU\Software\Wine\AppDefaults\SideParty.exe\DllOverrides' /v dxgi /d '' /f | cmp - "$HOME/calls"
mv "$HOME/calls" "$HOME/first"
cat >"$prefix/user.reg" <<'REG'
[Software\\Wine\\AppDefaults\\sideparty.exe\\DllOverrides] 1234
"dxgi"="native"
REG
run_helper
test ! -e "$HOME/calls"
