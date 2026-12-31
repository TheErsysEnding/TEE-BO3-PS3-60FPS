#!/bin/sh
# new1.sh runs: the new filter (run/new.bin) in every case: random runs, then the limit of the command memory with made-up values of the picture before
cd @BO3_WSL@/build/wf2/attack_models_b/sim || exit 1; export BLOB=${BLOB:-new.bin}
sh all.sh ${1:-20} > run/new_rand.txt 2>&1
cd run; : > new_cap.txt
for s in fire r20c; do for v in "pprev=0x2cc000 pnote=46" "pprev=0x2cc000 pnote=0" "pprev=0x300000 pnote=46" "pprev=0x35c000 pnote=0" "pprev=0x35c000 pnote=20" "pprev=0x36c000 pnote=64" "pprev=0x36c000 pnote=3" "pprev=0x80000 pnote=65" "pprev=0x340000 pnote=0x12345678" "pprev=0xffffffff pnote=10" "pprev=0x7fffffff pnote=1"; do for j in depth:29,30 sm:1,8 bsp:0,7; do
 ../spe $s.txt ${j%:*} ${j#*:} 1 ${j%:*}_o.img ${j%:*}_n.img $BLOB@d98000 ${2:-4} print=3 $v 2>&1 | grep -v "in the game; 1[34]\|other content" | sed "s/^/$s $v /" | grep "with filter .* ms\|random\|x .*;\|stopped\| ! " ; done; done; done >> new_cap.txt 2>&1
echo finished
