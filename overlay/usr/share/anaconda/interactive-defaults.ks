# The live installer runs the scripts in this file. It does not run those in post-scripts.
# Runs in the new system at the end of the installation. Without internet it changes nothing,
# and driver-install.timer does the same later.
%post
/usr/local/bin/serrebios-drivers install --auto
# The NVIDIA package also starts akmods in the background. It must end before the disk is unmounted.
timeout 20m pidwait -x akmods || true
%end
