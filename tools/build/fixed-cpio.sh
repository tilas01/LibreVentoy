# SPDX-License-Identifier: GPL-3.0-or-later
#
# Sourced by the packing scripts that make initramfs archives. Release builds
# (SOURCE_DATE_EPOCH set) get the same bytes every time: the files go in sorted
# order, and cpio-normalize.py takes out inode numbers and dates. Other builds
# get plain cpio, as before.
#
# Needs VENTOY_PATH.

# vcpio OUT.cpio PATH
vcpio() {
    if [ -z "$SOURCE_DATE_EPOCH" ]; then
        find "$2" | cpio -o -H newc --owner=root:root > "$1"
        return
    fi
    find "$2" | LC_ALL=C sort | cpio -o -H newc --owner=root:root > "$1.raw"
    python "$VENTOY_PATH/tools/build/cpio-normalize.py" "$1.raw" "$1" "$SOURCE_DATE_EPOCH" || exit 1
    rm -f "$1.raw"
}
