#!/bin/sh
# build.sh name [name ..] : <name>.c -> <name>.bin (runs in WSL, own folder)
S=/usr/local/ps3dev/spu/bin/spu-; cd @BO3_WSL@/build/wf2/attack_models_b/filt || exit 1
for n in "$@"; do
rm -f $n.bin
${S}gcc -${OPT:-O2} -g ${DEF--fsched-pressure} -ffast-math -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -Wno-main -T filt.ld -o $n.elf $n.c -lgcc 2>&1 | grep -E "error|warning|large|ASSERT" 
[ -f $n.elf ] && ${S}objcopy -O binary -j .text $n.elf $n.bin && { [ -n "$KEEP" ] && { ${S}nm -n $n.elf > $n.sym; ${S}objdump -dl $n.elf > $n.txt; }; echo $n $(stat -c %s $n.bin) $(md5sum < $n.bin | cut -c1-8) $(${S}nm -n $n.elf | grep " _end"); }
rm -f $n.elf; done
