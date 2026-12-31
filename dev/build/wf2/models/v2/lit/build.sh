#!/bin/sh
# build.sh: lit.c -> lit.bin (runs in WSL). Needs ../filt/filt.sym and filt.bin
S=/usr/local/ps3dev/spu/bin/spu-; cd @BO3_WSL@/build/wf2/models/v2/lit || exit 1
N=$(stat -c %s ../filt/filt.bin)
{ for s in head S_fd S_o S_oe S_fresh st out walk run swap clock_ add; do a=$(awk -v s=$s '$3==s{print $1}' ../filt/filt.sym); [ -n "$a" ] || { echo "no symbol $s" >&2; exit 1; }; echo "$s = 0x$a;"; done
  echo "fbase = 0x27000; fpart2 = 0x2b000; fin = 0x1f2c0;"; } > syms.ld || exit 1
${S}gcc -O2 -g -DFSIZE=$N -ffast-math -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -T lit.ld -o lit.elf lit.c syms.ld -lgcc || exit 1
${S}objcopy -O binary -j .text lit.elf lit.bin; ${S}nm -n lit.elf | grep -v " U " > lit.sym; ls -l lit.bin; ${S}objdump -dl lit.elf > lit.txt
