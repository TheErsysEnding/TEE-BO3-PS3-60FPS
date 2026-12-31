#!/bin/sh
# build.sh: count2.S -> c_depth.bin / c_lit.bin (624 bytes each), m_depth.bin / m_lit.bin (the piece in the dead function) and the addresses of the labels
S=/usr/local/ps3dev/spu/bin/spu-; cd @BO3_WSL@/build/wf2/attack_cond || exit 1; F=${1:-count2.S}; O=${2:-obj}; mkdir -p $O
for p in "DEPTH 0x968 depth 0x15560 0x4728 0x4428 0x4ab4 0x4a78 0x12a38 0x1a8 0x1610c 0x15260" "LIT 0x1838 lit 0x1fcd0 0x83c0 0x80c8 0x92e4 0x92a8 0x1cfd8 0x1258 0x20544 0x1f9d0"; do set -- $p
${S}gcc -D$1 $X -c -o $O/$3.o $F || exit 1
${S}ld -Ttext=$2 --section-start=.more=${12} -e _start --defsym K_ALWAYS=$4 --defsym FETCH=$5 --defsym DRAW=$6 --defsym BACK=$7 --defsym AGAIN=$8 --defsym READ=$9 --defsym START=${10} --defsym RETLS=${11} -o $O/$3.elf $O/$3.o || exit 1
${S}objcopy -O binary -j .text $O/$3.elf $O/c_$3.bin; ${S}objcopy -O binary -j .more $O/$3.elf $O/m_$3.bin; ${S}nm -n $O/$3.elf | grep -v ' [AUBDb] ' > $O/$3.sym; ${S}objdump -d $O/$3.elf > $O/$3.txt; ls -l $O/c_$3.bin $O/m_$3.bin; tr '\n' ' ' < $O/$3.sym; echo; done
