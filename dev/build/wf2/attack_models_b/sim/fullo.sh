#!/bin/sh
# fullo.sh : nearly full command memory, the game's own programs without the filter (orig=1) beside the same with the filter
cd @BO3_WSL@/build/wf2/attack_models_b/sim/run || exit 1
for o in 1 0; do for s in fire r20c; do for u in 0x300000 0x320000 0x340000 0x35c000 0x368000; do for j in depth:29,30 sm:1,8 bsp:0,7; do ../spe $s.txt ${j%:*} ${j#*:} 0 ${j%:*}_o.img ${j%:*}_n.img ${BLOB:-new.bin}@d98000 ${1:-6} print=0 used=$u orig=$o 2>&1 | sed "s/^/orig=$o $s $u $j /"; done; done; done; done
