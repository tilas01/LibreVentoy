#!/usr/bin/env python
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Rewrite a newc cpio archive so it doesn't depend on the machine that made it.
#
# cpio stores inode and device numbers and file dates, which change from one
# build to the next. This keeps the files and their order exactly as they are
# and only replaces those fields: inodes are numbered 1, 2, 3 in order (hard
# links keep sharing a number), devices become 0 and every date becomes the
# given time. Works with Python 2.7 and 3.
#
# usage: cpio-normalize.py <in.cpio> <out.cpio> <unix-time>

import sys


def main():
    src, dst, epoch = sys.argv[1], sys.argv[2], int(sys.argv[3])
    data = open(src, 'rb').read()
    out = bytearray()
    pos = 0
    inodes = {}
    while True:
        if data[pos:pos + 6] != b'070701':
            raise SystemExit('not a newc cpio header at offset %d' % pos)
        f = [int(data[pos + 6 + i * 8:pos + 14 + i * 8], 16) for i in range(13)]
        ino, mode, uid, gid, nlink, mtime, size, dmaj, dmin, rmaj, rmin, nsize, chk = f
        name_end = pos + 110 + nsize
        name = data[pos + 110:name_end - 1]
        data_start = (name_end + 3) & ~3
        data_end = (data_start + size + 3) & ~3
        if name == b'TRAILER!!!':
            f[0] = 0
        else:
            key = (dmaj, dmin, ino)
            if key not in inodes:
                inodes[key] = len(inodes) + 1
            f[0] = inodes[key]
            f[5] = epoch
        f[7] = f[8] = 0
        out += b'070701' + b''.join(('%08X' % v).encode('ascii') for v in f)
        out += data[pos + 110:data_end]
        pos = data_end
        if name == b'TRAILER!!!':
            out += data[pos:]
            break
    open(dst, 'wb').write(out)
    print('cpio-normalize: %d entries' % len(inodes))


if __name__ == '__main__':
    main()
