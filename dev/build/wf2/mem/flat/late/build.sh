#!/bin/sh
# build.sh: late.c -> late.bin (runs in WSL)
S=/usr/local/ps3dev/spu/bin/spu-; cd @BO3_WSL@/build/wf2/mem/flat/late || exit 1
${S}gcc -O2 -g $CF -I../spe -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -Wno-parentheses -T late.ld -o late.elf start.s late.c -lgcc || exit 1
${S}objcopy -O binary -j .text late.elf late.bin; ${S}nm -n late.elf | grep -v " U " > late.sym; ${S}objdump -dl late.elf > late.txt; echo "late.bin $(stat -c %s late.bin) bytes, end $(grep " _end" late.sym)"
