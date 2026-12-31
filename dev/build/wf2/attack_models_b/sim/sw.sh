#!/bin/sh
# sw.sh : all values of the switch, with counters, with a limit for small draws
cd @BO3_WSL@/build/wf2/attack_models_b/sim/run || exit 1
for v in "sw=0" "sw=2 count=0x2c9e600" "sw=1" "sw=4" "sw=8" "sw=13 small=37" "sw=15 count=0x2c9e600" "sw=15 count=0"; do for j in depth:29,30 sm:1,8 bsp:0,7; do ../spe ${S:-fire}.txt ${j%:*} ${j#*:} 1 ${j%:*}_o.img ${j%:*}_n.img ${BLOB:-filt.bin}@d98000 ${1:-6} print=3 $v 2>&1 | grep -v "in the game; 1[34]\|other content" | sed "s/^/$v /" | grep "with filter .* ms\|random\|x .*;\|stopped\| ! \|only in" | cut -c1-330; done; done
