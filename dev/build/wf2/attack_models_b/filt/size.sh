#!/bin/sh
# size.sh name [flags]: sizes of functions and end of the program, without the limit
S=/usr/local/ps3dev/spu/bin/spu-; cd @BO3_WSL@/build/wf2/attack_models_b/filt || exit 1; for n in "$@"; do echo "== $n"
${S}gcc -O2 -g -fsched-pressure -ffast-math -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -Wno-main -T big.ld -o big.elf $n.c -lgcc 2>&1 | grep -E "error|warning|large"
${S}nm -n --print-size big.elf | awk '$3=="t"||$3=="T"{printf "%s %d; ", $4, strtonum("0x"$2)} END{print ""}'; ${S}nm -n big.elf | grep -E "_fend|_end|dt$|mt$|out$| ib$"
done
