cd @BO3_WSL@/build/wf2/attack_lamp/dep
for s in "r20 1b7ef40" "r20 1b7e510" "fire 1b7e510" "fire 1b7ef40"; do set -- $s; for L in 25 26 27 28; do echo "== $1 $2 $L"; ONCE=1 /tmp/attack_lamp/dep3 @BO3_WSL@/logs/snap/$1/mem.bin $2 $L /dev/null | grep "sum\|end\|NOT"; done; done
