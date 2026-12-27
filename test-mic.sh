#!/bin/bash
# Check the generated paths against the installed PipeWire profiles.
set -eu
cd "$(dirname "$0")"
runtime=$(mktemp -d)
trap 'rm -rf "$runtime"' EXIT
stock=/usr/share/alsa-card-profile/mixer/paths
helper=overlay/usr/local/bin/serrebios-mic-paths
env -u ACP_PATHS_DIR "$helper" "$runtime"
paths=$(sed -n 's/^ACP_PATHS_DIR=//p' "$runtime/paths.env")
for file in "$stock"/*; do
    name=${file##*/}
    case $name in
        analog-input-internal-mic.conf|analog-input-internal-mic-always.conf)
            grep -A1 -Fx '[Jack Mic]' "$paths/$name" | grep -Fxq 'state.plugged = yes'
            sed '/^\[Jack Mic\]$/,+1s/^state.plugged = yes$/state.plugged = no/' "$paths/$name" | cmp - "$file" ;;
        *) cmp "$file" "$paths/$name" ;;
    esac
done
test -s "$paths/analog-input-internal-mic.conf"
ACP_PATHS_DIR=/custom "$helper" "$runtime"
test ! -e "$runtime/paths.env"
