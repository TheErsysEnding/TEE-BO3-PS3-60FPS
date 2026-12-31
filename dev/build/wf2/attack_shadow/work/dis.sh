#!/bin/sh
# dis.sh bin address : PPC disassembly
/usr/local/ps3dev/ppu/bin/ppu-objdump -D -b binary -m powerpc:common64 -M cell -EB --adjust-vma=$2 $1 | grep -P '^ *[0-9a-f]+:' | cut -f1,3-
