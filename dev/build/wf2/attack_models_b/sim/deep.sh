#!/bin/sh
# deep.sh blob [runs]: the stack of the job begins n bytes lower than in the game (as if another kind of draw needed more)
cd @BO3_WSL@/build/wf2/attack_models_b/sim/run || exit 1
for n in 0x400 0x800 0xb00 0xc00 0xc80 0xd00 0xe00 0x1000 0x1400 0x1800 0x2000; do for s in fire r20c; do for j in depth:29,30 sm:1,8 bsp:0,7; do timeout 100 ../spe $s.txt ${j%:*} ${j#*:} 0 ${j%:*}_o.img ${j%:*}_n.img $1@d98000 ${2:-3} print=2 vb=1 sub=$n 2>&1 | sed "s/^/$n $s $j /"; done; done; done
