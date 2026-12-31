#!/bin/sh
# run6.sh snapshot lists names...: runs the versions over the lists (environment BIG / DMA is handed on)
S=@BO3_WSL@/logs/snap/$1/mem.bin; L=$2; shift; shift
for n in "$@"; do for t in $L; do r=$(timeout 200 /tmp/atkpost/$n $S /tmp/atkpost/$n$t.bin $t 2>&1 | tail -1); echo "$n: $r"; done; done
cp /tmp/atkpost/*.bin @BO3_WSL@/build/wf2/attack_post/spe/
