#!/bin/sh
# compact disassembly of the Zombies EBOOT: dis.sh start end [start end ...]
while [ -n "$2" ]; do echo "== $1"; @SDK_SH@/cell/host-win32/ppu/bin/ppu-lv2-objdump.exe -d --start-address=0x$1 --stop-address=0x$2 @BO3@/input/EBOOT.elf | grep -E '^ +[0-9a-f]+:' | cut -f1,3 | grep -vE 'nop$|std  .*\(r1\)|ld  .*\(r1\)|mflr|mtlr' | awk -F'\t' '{print $1" "$2}' | sed -E 's/^ *//;s/ +/ /g' | paste -d'|' - - - - - | column -t -s'|' | cut -c1-175; shift 2; done
