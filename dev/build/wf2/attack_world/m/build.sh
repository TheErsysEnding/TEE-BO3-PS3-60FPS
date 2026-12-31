#!/bin/sh
# build.sh: cut.c + start.S -> cut.bin (own code, local address 27000), in WSL
cd @BO3_WSL@/build/wf2/attack_world/m; P=/usr/local/ps3dev/spu/bin/spu-
${P}gcc -O2 -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -mdual-nops=0 $DEF -T cut.ld -o cut.elf start.S cut.c -lgcc && ${P}objcopy -O binary -j .text cut.elf cut.bin && ls -l cut.bin && ${P}nm -n cut.elf | grep -i ' [tTbBdD] ' | tail -40
