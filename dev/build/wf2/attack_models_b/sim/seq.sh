#!/bin/sh
# seq.sh runs : a job runs on an SPE that has just finished another list with the same program (not loaded again)
cd @BO3_WSL@/build/wf2/attack_models_b/sim/run || exit 1
for s in fire33 r20c33; do for p in "depth 29 24" "depth 29 30" "depth 30 29" "depth 24 29" "depth 25 30" "depth 29 29" "depth 30 23" "sm 1 8" "sm 8 1" "sm 1 1" "bsp 0 7" "bsp 7 0" "bsp 7 7"; do set -- $p; ../spe $s.txt $1 $2 0 $1_o.img $1_n.img ${BLOB:-filt.bin}@d98000 ${N:-8} prev=$3 vb=1 print=3 2>&1 | sed "s/^/$s $1 $2 after $3: /" | grep "with filter .* ms\|random\|x .*;\|stopped\| ! \|only in\|other cont" | grep -v "in the game; 1[34]\|write outside\|without sync" | cut -c1-360; done; done
