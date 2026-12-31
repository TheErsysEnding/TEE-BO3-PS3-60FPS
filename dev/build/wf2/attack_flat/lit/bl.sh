#!/bin/sh
# bl.sh names..: src/<name>.c -> run/<name>.lit and run/<name>.bin (filter + driver); runs in WSL
S=/usr/local/ps3dev/spu/bin/spu-; cd @BO3_WSL@/build/wf2/attack_flat/lit/src || exit 1; N=$(stat -c %s filt.bin)
{ for s in head S_fd S_o S_oe S_fresh st out walk run swap clock_ add; do a=$(awk -v s=$s '$3==s{print $1}' filt.sym); [ -n "$a" ] || exit 1; echo "$s = 0x$a;"; done; echo "fbase = 0x27000; fpart2 = 0x2b000; fin = 0x1f2c0;"; } > syms.ld || exit 1
for n in "$@"; do ${S}gcc -O2 -g -DFSIZE=$N -ffast-math -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -T lit.ld -o ../run/$n.elf $n.c syms.ld -lgcc || exit 1; ${S}objcopy -O binary -j .text ../run/$n.elf ../run/$n.lit; cat filt.bin ../run/$n.lit > ../run/$n.bin; stat -c '%n %s' ../run/$n.lit; done
