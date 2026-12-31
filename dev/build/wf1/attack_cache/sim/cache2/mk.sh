#!/bin/sh
# mk.sh EXT_EA(hex): assembles ext.S (local store 26080) and boot.S (1f640) -> ext.bin, boot.bin, sym.txt
cd @BO3_WSL@/build/wf1/attack_cache/sim/cache2 || exit 1
B=/usr/local/ps3dev/spu/bin/spu-
${B}gcc -c -x assembler-with-cpp -o ext.o ext.S && ${B}ld -e _start -Ttext 0x26080 --defsym a210f0=0x210f0 -o ext.elf ext.o && ${B}objcopy -O binary -j .text ext.elf ext.bin || exit 1
S=$(stat -c %s ext.bin); S=$(( (S + 15) / 16 * 16 ))
${B}gcc -c -x assembler-with-cpp -Wa,--defsym,EXT_EA=$1,--defsym,EXT_LS=0x26080,--defsym,EXT_SIZE=$S -o boot.o boot.S && ${B}ld -e _start -Ttext 0x1f640 --defsym a1f6d8=0x1f6d8 --defsym ext_entry=0x26080 -o boot.elf boot.o && ${B}objcopy -O binary -j .text boot.elf boot.bin || exit 1
${B}nm ext.elf > sym.txt; ${B}nm boot.elf >> sym.txt; ls -l ext.bin boot.bin; ${B}objdump -d ext.elf | head -120
