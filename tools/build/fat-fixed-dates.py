#!/usr/bin/env python
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Set every date and time in a FAT12/16 file system to one fixed moment, and
# clear the free clusters.
#
# The kernel's vfat driver stamps each file with the time it was copied in,
# so two builds of the same commit end up with different disk images. I run
# this on the VTOYEFI partition of a release build, after unmounting it,
# with SOURCE_DATE_EPOCH as the moment. Works with Python 2.7 and 3.
#
# usage: fat-fixed-dates.py <device-or-image> <unix-time>

import struct
import sys
import time


def dos_stamp(epoch):
    t = time.gmtime(epoch)
    d = ((t.tm_year - 1980) << 9) | (t.tm_mon << 5) | t.tm_mday
    s = (t.tm_hour << 11) | (t.tm_min << 5) | (t.tm_sec // 2)
    return d, s


def main():
    path, epoch = sys.argv[1], int(sys.argv[2])
    ddate, dtime = dos_stamp(epoch)
    f = open(path, 'r+b')
    bs = f.read(512)
    bps, spc, rsvd, nfats, nroot = struct.unpack_from('<HBHBH', bs, 11)
    spf = struct.unpack_from('<H', bs, 22)[0]
    if spf == 0:
        raise SystemExit('FAT32 is not handled here')
    fat_off = rsvd * bps
    root_off = (rsvd + nfats * spf) * bps
    root_len = nroot * 32
    data_off = root_off + ((root_len + bps - 1) // bps) * bps
    csize = spc * bps
    f.seek(fat_off)
    fat = f.read(spf * bps)
    fat16 = (len(fat) // 2) > 4085

    def next_cluster(c):
        if fat16:
            return struct.unpack_from('<H', fat, c * 2)[0]
        v = struct.unpack_from('<H', fat, c * 3 // 2)[0]
        return (v >> 4) if c & 1 else (v & 0xFFF)

    end = 0xFFF8 if fat16 else 0xFF8

    def chain(c):
        seen = set()
        while 2 <= c < end and c not in seen:
            seen.add(c)
            yield c
            c = next_cluster(c)

    count = [0]

    def fix_region(off, length):
        f.seek(off)
        buf = bytearray(f.read(length))
        subdirs = []
        for i in range(0, length, 32):
            first = buf[i]
            if first == 0x00:
                break
            if buf[i + 11] == 0x0F:
                continue
            buf[i + 13] = 0
            struct.pack_into('<HHH', buf, i + 14, dtime, ddate, ddate)
            struct.pack_into('<HH', buf, i + 22, dtime, ddate)
            count[0] += 1
            name = bytes(buf[i:i + 11])
            if first != 0xE5 and buf[i + 11] & 0x10 and name not in (b'.          ', b'..         '):
                subdirs.append(struct.unpack_from('<H', buf, i + 26)[0])
        f.seek(off)
        f.write(buf)
        return subdirs

    # Free clusters can still hold what deleted files and folders left
    # behind, dates included, so clear them.
    nclusters = len(fat) // 2 if fat16 else len(fat) * 2 // 3
    f.seek(0, 2)
    last = (f.tell() - data_off) // csize + 2
    zero = b'\0' * csize
    cleared = 0
    for c in range(2, min(nclusters, last)):
        if next_cluster(c) == 0:
            f.seek(data_off + (c - 2) * csize)
            f.write(zero)
            cleared += 1

    todo = fix_region(root_off, root_len)
    while todo:
        c0 = todo.pop()
        for c in chain(c0):
            todo.extend(fix_region(data_off + (c - 2) * csize, csize))
    f.close()
    print('fat-fixed-dates: %d entries set, %d free clusters cleared' % (count[0], cleared))


if __name__ == '__main__':
    main()
