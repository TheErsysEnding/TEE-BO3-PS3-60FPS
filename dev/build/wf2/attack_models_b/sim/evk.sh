#!/bin/sh
# evk.sh blob evk seeds.. : one short overview per kind of made-up mistake
cd @BO3_WSL@/build/wf2/attack_models_b/sim/run || exit 1
B=$1; K=$2; shift 2
for e in "$@"; do for s in fire r20c; do for j in depth:29,30 sm:1,8 bsp:0,7; do timeout 100 ../spe2 $s.txt ${j%:*} ${j#*:} 0 ${j%:*}_o.img ${j%:*}_n.img $B@d98000 ${RUNS:-2} print=3 evk=$K evil=$e noforeign=1 2>&1 | sed "s/^/$s $j evil $e /" | grep "with filter .* ms\|random runs: draws\|x .*;\|behind a cut\|stopped\| ! \|made-up\|Segm\|address"; done; done; done
