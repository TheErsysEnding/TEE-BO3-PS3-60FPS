cd @BO3_WSL@/build/wf2/attack_lamp/dep || exit 1
M=@BO3_WSL@/logs/snap/r20/mem.bin
ONCE=1 WALK=od_a.txt /tmp/attack_lamp/dep3 $M 1b7ef40 $1 /dev/null | grep "made here"
shift 0; L=$1; shift; n=0
for P in "$@"; do n=$((n+1)); echo "== $P"; POKE=$P ONCE=1 WALK=od_$n.txt /tmp/attack_lamp/dep3 $M 1b7ef40 $L /dev/null | grep "made here\|end "; done
