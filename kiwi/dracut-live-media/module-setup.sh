#!/usr/bin/bash
# Let the live image start from USB sticks that hold the ISO as a file or its files on NTFS.
# build.sh puts this in the image as a dracut module. Without it, both kinds of stick stay on
# the boot splash forever.

check() {
	# Only for the live image: an installed system's own initramfs is host-only.
	[[ $hostonly ]] && return 1
	require_binaries ntfs-3g fusermount mount.fuse || return 1
	return 0
}

depends() {
	# Sticks written in Rufus's ISO mode are NTFS, because the live system is over 4 GB.
	echo dmsquash-live-ntfs
}

install() {
	# dracut 111 moved its hooks to /var/lib. Ventoy before 1.1.18 still adds its own to /lib,
	# and without them the ISO on the stick never becomes a disk.
	[[ -e $initdir/usr/lib/dracut/hooks ]] || ln -s ../../../var/lib/dracut/hooks "$initdir/usr/lib/dracut/hooks"
}
