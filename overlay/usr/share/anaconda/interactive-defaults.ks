# The live installer runs the scripts in this file. It does not run those in post-scripts.
# Runs in the new system at the end of the installation. Without internet it changes nothing,
# and driver-install.timer does the same later.
%post
# FastSMRW's invisible interface reads the keyboard directly (evdev), which
# only the input group may do. The account the installer just created is the
# first one, uid 1000.
first_account=$(awk -F: '$3 == 1000 {print $1; exit}' /etc/passwd)
[ -n "$first_account" ] && usermod -aG input "$first_account"
/usr/local/bin/serrebios-drivers install --auto
# The NVIDIA package also starts akmods in the background. It must end before the disk is unmounted.
timeout 20m pidwait -x akmods || true
%end
