#!/bin/sh
# evil.sh from to : commands with made-up mistakes, every list, both snapshots
cd @BO3_WSL@/build/wf2/attack_models_b/sim/run || exit 1
for e in $(seq ${1:-1} ${2:-4}); do for s in fire r20c; do for j in depth:29,30 sm:1,8 bsp:0,7; do ../spe2 $s.txt ${j%:*} ${j#*:} 0 ${j%:*}_o.img ${j%:*}_n.img ${BLOB:-new.bin}@d98000 ${RUNS:-0} print=4 evk=${EVK:-7} evil=$e noforeign=${NF:-1} 2>&1 | sed "s/^/$s evil $e /" | grep "with filter\|random\|x .*;\|behind a cut\|stopped\| ! \|made-up"; done; done; done
