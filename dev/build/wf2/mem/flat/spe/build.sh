#!/bin/sh
# build.sh: flat.c -> flat.bin (runs in WSL)
S=/usr/local/ps3dev/spu/bin/spu-; cd @BO3_WSL@/build/wf2/mem/flat/spe || exit 1
${S}gcc -O2 -g $CF -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -Wno-parentheses -T flat.ld -o flat.elf flat.c -lgcc || exit 1
${S}objcopy -O binary -j .text flat.elf flat.bin; ${S}nm -n flat.elf | grep -v " U " > flat.sym; ${S}objdump -dl flat.elf > flat.txt; echo "flat.bin $(stat -c %s flat.bin) bytes, end $(grep " _end" flat.sym)"
