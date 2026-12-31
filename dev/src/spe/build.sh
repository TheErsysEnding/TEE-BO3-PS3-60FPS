#!/bin/sh
# build.sh EA(hex, 16-aligned): fpo.bin (code for the job) and stub.bin for this address in main memory; runs in WSL
S=/usr/local/ps3dev/spu/bin/spu-; O=@BO3_WSL@/${OUT:-build/spe}; cd @BO3_WSL@/src/spe || exit 1
${S}gcc -g -${OPT:-O2} -ffast-math -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -Wno-main -T fpo.ld -o $O/fpo.elf ${MAIN:-fpo_spu.c} ${SRC:-fpow.c} -lgcc || exit 1
${S}objcopy -O binary -j .text $O/fpo.elf $O/fpo.bin; ${S}nm $O/fpo.elf | grep -i ' _end\| start\| fpo$\| T \| t ' ; L=$(stat -c %s $O/fpo.bin)
${S}as --defsym EAH=0x$(printf %x $((0x$1 >> 16))) --defsym EAL=0x$(printf %x $((0x$1 & 0xffff))) --defsym SIZE=$L -o $O/stub.o stub.s || exit 1
${S}objcopy -O binary -j .text $O/stub.o $O/stub.bin; ls -l $O/fpo.bin $O/stub.bin | awk '{print $5,$9}'; ${S}objdump -d $O/stub.o | tail -26
