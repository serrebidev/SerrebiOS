#!/bin/sh
# Make every toolkit expose its accessibility tree to Linda (the X session).
# Chromium, Brave and Electron: only ACCESSIBILITY_ENABLED reliably turns theirs on.
# Qt: the two QT_ variables. GTK 2 and old GNOME libraries: GTK_MODULES and
# GNOME_ACCESSIBILITY. GTK 3/4 follow the toolkit-accessibility gsetting.
export ACCESSIBILITY_ENABLED=1
export QT_ACCESSIBILITY=1
export QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1
export GNOME_ACCESSIBILITY=1
export GTK_MODULES=gail:atk-bridge
if command -v dbus-update-activation-environment >/dev/null 2>&1; then
	dbus-update-activation-environment --systemd ACCESSIBILITY_ENABLED QT_ACCESSIBILITY \
		QT_LINUX_ACCESSIBILITY_ALWAYS_ON GNOME_ACCESSIBILITY GTK_MODULES
fi
