#!/bin/sh
# Fedora's panel has a mail button for Thunderbird, which SerrebiOS does not have, so the button was missing.
# Accounts made before the panel's layout was corrected get Evolution here.
panel_mail=/org/mate/panel/objects/email-client/launcher-location
panel_old=/usr/share/applications/mozilla-thunderbird.desktop
if [ ! -e "$panel_old" ] && [ "$(dconf read $panel_mail 2>/dev/null)" = "'$panel_old'" ]; then
	dconf write $panel_mail "'/usr/share/applications/org.gnome.Evolution.desktop'"
fi
unset panel_mail panel_old
