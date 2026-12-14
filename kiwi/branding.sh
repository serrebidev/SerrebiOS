#!/bin/bash
# Run inside the image. Keep Fedora's profile IDs, EFI path and RPM release data.
set -eu
project=https://sourceforge.net/projects/serrebios
version=$( . /usr/lib/os-release; echo "$VERSION_ID" )
sed -e 's/^NAME=.*/NAME="SerrebiOS"/' \
    -e "s/^PRETTY_NAME=.*/PRETTY_NAME=\"SerrebiOS $version (MATE)\"/" \
    -e "s/^VERSION=.*/VERSION=\"$version (MATE)\"/" \
    -e 's/^VARIANT=.*/VARIANT="MATE"/' \
    -e 's/^DEFAULT_HOSTNAME=.*/DEFAULT_HOSTNAME="serrebios"/' \
    -e 's/^LOGO=.*/LOGO=serrebios/' \
    -e "s|^HOME_URL=.*|HOME_URL=\"$project/\"|" \
    -e "s|^SUPPORT_URL=.*|SUPPORT_URL=\"$project/support/\"|" \
    -e '/^BUG_REPORT_URL=/d' /usr/lib/os-release >/etc/os-release.new
mv -f /etc/os-release.new /etc/os-release
install -m644 /etc/os-release /usr/lib/os-release
printf 'SerrebiOS release %s (MATE)\n' "$version" >/etc/system-release.new
mv -f /etc/system-release.new /etc/system-release
printf 'SerrebiOS %s\n' "$version" > /etc/motd
sed -i '/^GRUB_DISTRIBUTOR=/d' /etc/default/grub
echo 'GRUB_DISTRIBUTOR="SerrebiOS"' >>/etc/default/grub
sed -i -E '/^Name(\[.*\])?=/s/$/ — SerrebiOS/; s/^Name=.*/Name=Install SerrebiOS/; s/^Comment=.*/Comment=Install SerrebiOS on this computer/' /usr/share/applications/liveinst.desktop

# Use the same wordmark on the boot splash, greeter and desktop.
font=/usr/share/fonts/google-noto/NotoSans-Bold.ttf
logo=/usr/share/pixmaps/serrebios.png
magick -background none -fill white -font "$font" -pointsize 40 label:SerrebiOS "$logo"
for dest in /usr/share/plymouth/themes/spinner/watermark.png /usr/share/pixmaps/system-logo-white.png /usr/share/anaconda/pixmaps/sidebar-logo.png; do
    install -m644 "$logo" "$dest"
done
magick -size 128x128 xc:'#0d3548' -gravity center -font "$font" -pointsize 92 -fill '#82f1dc' -annotate +0+0 S /usr/share/pixmaps/serrebios-icon.png
install -Dm644 /usr/share/pixmaps/serrebios-icon.png /usr/share/icons/hicolor/128x128/apps/serrebios.png
magick -size 1920x1080 gradient:'#10394d-#061422' "$logo" -gravity center -compose over -composite /usr/share/backgrounds/serrebios.png
glib-compile-schemas /usr/share/glib-2.0/schemas
