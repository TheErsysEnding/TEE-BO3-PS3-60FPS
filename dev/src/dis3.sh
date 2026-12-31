#!/bin/sh
# disassembly of the Zombies EBOOT, three full instructions per line: dis3.sh start end [start end ...]
while [ -n "$2" ]; do echo "== $1"; @SDK_SH@/cell/host-win32/ppu/bin/ppu-lv2-objdump.exe -d --start-address=0x$1 --stop-address=0x$2 @BO3@/input/EBOOT.elf | grep -E '^ +[0-9a-f]+:' | cut -f1,3 | grep -vE 'nop$|mflr|mtlr' | awk -F'\t' '{print $1" "$2}' | sed -E 's/^ *//;s/ +/ /g' | awk '{printf "%-52s", $0; if (NR % 3 == 0) print ""} END {print ""}'; shift 2; done
