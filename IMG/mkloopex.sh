#!/bin/bash

VENTOY_PATH=$PWD/../

. $VENTOY_PATH/tools/build/fixed-cpio.sh

rm -f vtloopex.cpio
cp -a vtloopex vtloopex_tmp
cd vtloopex_tmp


for dir in $(ls); do
    cd $dir    
    if [ -n "$SOURCE_DATE_EPOCH" ]; then
        find vtloopex | LC_ALL=C sort | tar --no-recursion -T - --mtime=@$SOURCE_DATE_EPOCH --owner=0 --group=0 --numeric-owner -cJf vtloopex.tar.xz
    else
        tar -cJf vtloopex.tar.xz vtloopex    
    fi
    rm -rf vtloopex
    cd ..
done

vcpio ../vtloopex.cpio .

cd ..

rm -rf vtloopex_tmp

rm -f $VENTOY_PATH/INSTALL/ventoy/vtloopex.cpio
cp -a vtloopex.cpio $VENTOY_PATH/INSTALL/ventoy/

echo '======== SUCCESS ============='

