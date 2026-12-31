#!/bin/sh
# sp.sh: depth of the stack at the hook and the deepest stack of the original jobs (own output files)
cd @BO3_WSL@/build/wf2/sim/cond/run; mkdir -p /tmp/ac
for q in "r20 1b7e510" "fire 1b7ef40"; do set -- $q; M=@BO3_WSL@/logs/snap/$1/mem.bin
for l in 29 23 30; do echo "$1 depth list $l"; VIEW=$2 SHOW=1a8:1.3,12108:1 /tmp/simcond/dold $M /tmp/ac/x.bin $l | grep "deepest\|@" | head -4; done
echo "$1 changed depth"; VIEW=$2 SHOW=ab0:1.3,b80:29,1a8:1 /tmp/simcond/dm $M /tmp/ac/x.bin 29 | grep "deepest\|@" | head -5
echo "$1 lit 2"; VIEW=$2 SHOW=1258:1.3 /tmp/simcond/lold $M /tmp/ac/x.bin 2 | grep "deepest\|@"; done
