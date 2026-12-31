cd @BO3_WSL@/build/wf2/mem/flat/late
S=/usr/local/ps3dev/spu/bin/spu-; ${S}gcc --version | head -1
i=0
while read -r F; do i=$((i+1))
 ${S}gcc -O2 $F -I../spe -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -w -T late.ld -o x$i.elf start.s late.c -lgcc 2>/dev/null || { echo "$F: no"; continue; }
 ${S}objcopy -O binary -j .text x$i.elf x$i.bin; echo "$(stat -c %s x$i.bin) $(./lsim @BO3_WSL@/logs/snap/frame3/frame.cmd /dev/null 384d6500 184000 x$i.bin | head -1 | cut -c1-70) | $F"; rm -f x$i.elf x$i.bin
done <<'EOL'

-fno-crossjumping
-fno-crossjumping -fno-gcse
-fno-crossjumping -fno-gcse -fno-reorder-blocks
-fno-crossjumping -fno-gcse -fno-tree-pre
-fno-crossjumping -fno-gcse -fno-tree-tail-merge
-fno-crossjumping -fno-gcse -fno-tree-tail-merge -fno-tree-pre -fno-tree-sink
-O3 -fno-crossjumping -fno-gcse
-fno-crossjumping -fno-gcse -funroll-loops
-fno-crossjumping -fno-gcse -mhint-max-nops=2 -mhint-max-distance=250
-fno-crossjumping -fno-gcse -fsched-pressure
-fno-crossjumping -fno-gcse -fmodulo-sched
-fno-crossjumping -fno-gcse -mdual-nops=10
-fno-crossjumping -fno-gcse -mtune=celledp
--param max-goto-duplication-insns=80 -fno-crossjumping
--param max-goto-duplication-insns=80 -fno-crossjumping -fno-gcse
EOL
