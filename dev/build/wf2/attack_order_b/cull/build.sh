#!/bin/sh
# build.sh: cull.c -> cull.bin (runs in WSL)
S=/usr/local/ps3dev/spu/bin/spu-; cd @BO3_WSL@/build/wf2/attack_order_b/cull || exit 1
${S}gcc -${OPT:-O2} $DEF -ffast-math -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -fstack-usage -Wno-misleading-indentation -Wno-main -T cull.ld -o cull.elf cull.c -lgcc || exit 1
${S}objcopy -O binary -j .text cull.elf cull.bin; ${S}nm -n cull.elf | grep -v ' U ' ; ls -l cull.bin; ${S}objdump -d cull.elf > cull.txt
