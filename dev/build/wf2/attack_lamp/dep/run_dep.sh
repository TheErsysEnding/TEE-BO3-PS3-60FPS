# run_dep.sh: dependency test for the four lamp lists on both snapshots (one process at a time)
cd @BO3_WSL@/build/wf2/attack_lamp/dep || exit 1
for q in "r20 1b7ef40" "fire 1b7e510"; do set -- $q; for t in ${LISTS:-25 26 27 28}; do WALK=walk_$1_$t.txt /tmp/attack_lamp/dep @BO3_WSL@/logs/snap/$1/mem.bin $2 $t dep_$1_$t.txt; done; [ -n "$ONE" ] && exit; done
