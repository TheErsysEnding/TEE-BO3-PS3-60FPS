#!/bin/sh
# bld.sh name flags... : cull/cull.c -> cull/name.bin, translated with exact arithmetic -> /tmp/aob_name   (runs in WSL)
S=/usr/local/ps3dev/spu/bin/spu-; H=@BO3_WSL@/build/wf2/attack_order_b; n=$1; shift; src=${SRC:-cull.c}; cd $H/cull || exit 1
${S}gcc -O2 "$@" -ffast-math -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -Wno-main -T ${LD:-cull.ld} -o $n.elf $src -lgcc || exit 1
${S}objcopy -O binary -j .text $n.elf $n.bin; ${S}objdump -d $n.elf > $n.txt; ls -l $n.bin
cp $n.bin $H/sim/$n.bin; cd $H/sim && python3 spusimx.py $n.c $H/sim/$n.bin@1d000 >/dev/null && gcc -O1 -w -I. -c -o /tmp/aob_$n.o $n.c && gcc -O2 -w -I. -o /tmp/aob_$n jobsim2.c /tmp/aob_$n.o -lm && ls -l /tmp/aob_$n
