#!/bin/bash
# Check serrebios-cpu-power with a pretend laptop: bash test-cpu-power.sh
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work"/{bin,supplies/BAT0,cpufreq/policy0}
printf '#!/bin/sh\ntest -e %s/ac\n' "$work" >"$work/bin/systemd-ac-power"
printf '#!/bin/sh\necho "$2" >>%s/profiles\ntest ! -e %s/broken\n' "$work" "$work" >"$work/bin/powerprofilesctl"
chmod +x "$work"/bin/*
echo Battery >"$work/supplies/BAT0/type"
echo intel_pstate >"$work/cpufreq/policy0/scaling_driver"
touch "$work"/{profiles,preempt,watermark,codec,cpufreq/policy0/scaling_governor,cpufreq/policy0/energy_performance_preference}
run() {
	PCI_DEVICES=$work/pci PATH="$work/bin:$PATH" SUPPLIES=$work/supplies CPUFREQ=$work/cpufreq STATE=$work/state PREEMPT=$work/preempt \
		WATERMARK=$work/watermark CODEC=$work/codec bash "$(dirname "$0")/overlay/usr/local/bin/serrebios-cpu-power"
}
is() { [[ $(paste -sd' ' "$work/$1") == "$2" ]] || { echo "$1 is $(paste -sd' ' "$work/$1"), not $2" >&2; exit 1; }; }
for class in 030000 040300 020000 040100; do
    mkdir -p "$work/pci/$class/power"
    echo "0x$class" >"$work/pci/$class/class"
    echo auto >"$work/pci/$class/power/control"
done
echo on >"$work/pci/040100/power/control"
touch "$work/ac"; run
is pci/030000/power/control on
is pci/040300/power/control on
is pci/020000/power/control auto
is profiles performance; is watermark 125; is codec 0; is state charger
run # The battery reports: the mode the user picked meanwhile stays.
is profiles performance
rm "$work/ac"; run
is pci/030000/power/control auto
is pci/040300/power/control auto
is pci/040100/power/control on
is profiles "performance power-saver"; is watermark 10; is codec 10
touch "$work/ac" "$work/broken"; run # Without the power service it writes the governor itself.
is cpufreq/policy0/scaling_governor performance
rm "$work/ac"; run
is cpufreq/policy0/scaling_governor powersave
is cpufreq/policy0/energy_performance_preference power
touch "$work/ac"; rm "$work/broken" # The charger is taken out while the script runs.
printf '#!/bin/sh\necho "$2" >>%s/profiles\nrm -f %s/ac\n' "$work" "$work" >"$work/bin/powerprofilesctl"
: >"$work/profiles"; run
is profiles "performance power-saver"; is state battery; is codec 10
touch "$work/ac"
echo Device >"$work/supplies/BAT0/scope"; rm "$work/ac" "$work/state"; run # Only a mouse has a battery.
[[ ! -e $work/state ]]
echo "serrebios-cpu-power: all checks passed"
