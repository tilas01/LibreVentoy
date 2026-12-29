#!/bin/bash

VENTOY_PATH=$PWD/../

. $VENTOY_PATH/tools/build/fixed-cpio.sh

rm -f ventoy_unix.cpio

mv ./ventoy_unix/DragonFly ./ 
vcpio ventoy_unix.cpio ./ventoy_unix
mv ./DragonFly ./ventoy_unix/

echo '======== SUCCESS ============='

rm -f $VENTOY_PATH/INSTALL/ventoy/ventoy_unix.cpio
cp -a ventoy_unix.cpio $VENTOY_PATH/INSTALL/ventoy/

