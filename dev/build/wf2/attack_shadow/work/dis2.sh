#!/bin/sh
/usr/local/ps3dev/ppu/bin/ppu-objdump -D -b binary -m powerpc:common64 -M cell -EB --adjust-vma=$2 $1 | grep -P '^ *[0-9a-f]+:' | sed 's/\t[0-9a-f ]*\t/ /; s/\t/ /g' | paste - - - - | expand -t 40
