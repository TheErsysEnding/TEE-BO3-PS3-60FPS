#!/bin/sh
# full.sh : the command memory is (nearly) full at the start of the job, every list, both snapshots
cd @BO3_WSL@/build/wf2/attack_models_b/sim/run || exit 1
for s in fire r20c; do for u in 0x240000 0x268000 0x274000 0x27c000 0x280000 0x340000 0x35c000 0x36c000; do for j in depth:29,30 sm:1,8 bsp:0,7; do ../spe $s.txt ${j%:*} ${j#*:} 0 ${j%:*}_o.img ${j%:*}_n.img ${BLOB:-filt.bin}@d98000 ${1:-8} print=3 used=$u noforeign=${NF:-0} 2>&1 | grep -v "in the game; 1[34]\|other content" | sed "s/^/$s $u /" | grep "with filter\|random\|x .*;\|stopped\| ! " | cut -c1-330; done; done; done
