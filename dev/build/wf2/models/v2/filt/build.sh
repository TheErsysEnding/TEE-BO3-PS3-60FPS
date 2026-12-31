#!/bin/sh
# build.sh: filt.c -> filt.bin (runs in WSL)
S=/usr/local/ps3dev/spu/bin/spu-; cd @BO3_WSL@/build/wf2/models/v2/filt || exit 1
${S}gcc -${OPT:-O2} -g ${DEF--fsched-pressure} -ffast-math -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -Wno-main -T filt.ld -o filt.elf filt.c -lgcc || exit 1
${S}objcopy -O binary -j .text filt.elf filt.bin; ${S}nm -n filt.elf > filt.sym; grep -v " U " filt.sym; ls -l filt.bin; ${S}objdump -dl filt.elf > filt.txt
