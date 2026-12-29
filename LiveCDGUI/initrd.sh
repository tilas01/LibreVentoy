#!/bin/bash

VENTOY_PATH=$PWD/../

if ! [ -f $VENTOY_PATH/INSTALL/grub/grub.cfg ]; then
    echo "no grub.cfg detected"
    exit 1
fi

version=$(grep 'set.*VENTOY_VERSION=' $VENTOY_PATH/INSTALL/grub/grub.cfg | awk -F'"' '{print $2}')

if ! [ -e $VENTOY_PATH/INSTALL/ventoy-${version}-linux.tar.gz ]; then
    echo "no ventoy-${version}-linux.tar.gz detected"
    exit 1
fi

echo "Ventoy LiveCD GUI $version"

[ -d _INITRD_ ] && rm -rf _INITRD_
mkdir _INITRD_
cd _INITRD_

xzcat ../EXT/initrd.xz | cpio -idmu --quiet >/dev/null 2>&1
cp -a ../EXT/*.xzm ./
cp -a ../VTOY ./
cp -a ../EXT/ntfs-3g.tar.gz ./VTOY/
cp -a ../EXT/busybox-x86_64 ./VTOY/busybox

chown -R 0:0 ./VTOY
chmod -R 777 ./VTOY


mkdir ventoy
tar -xf $VENTOY_PATH/INSTALL/ventoy-${version}-linux.tar.gz -C .
mv ./ventoy-${version}  ./ventoy/ventoy
chmod -R 777 ./ventoy
if [ -n "$SOURCE_DATE_EPOCH" ]; then
    # Release builds: fixed dates and owners, one thread so the layout is the
    # same every time, then the image's own creation time set to the commit.
    find ventoy -exec touch -h -d @$SOURCE_DATE_EPOCH {} +
    mksquashfs ventoy ventoy.xzm -comp xz -all-root -processors 1 -noappend
    python -c "import struct,sys; f=open('ventoy.xzm','r+b'); f.seek(8); f.write(struct.pack('<I', int(sys.argv[1]))); f.close()" $SOURCE_DATE_EPOCH
else
    mksquashfs ventoy ventoy.xzm  -comp xz 
fi
rm -rf ./ventoy


rm -f ../initrd.img
if [ -n "$SOURCE_DATE_EPOCH" ]; then
    find . | LC_ALL=C sort | cpio --quiet -o -H newc -R 0:0 > ../initrd.raw
    python $VENTOY_PATH/tools/build/cpio-normalize.py ../initrd.raw ../initrd.img $SOURCE_DATE_EPOCH || exit 1
    rm -f ../initrd.raw
else
    find . | cpio --quiet -o -H newc  > ../initrd.img
fi

cd ..
rm -rf _INITRD_

