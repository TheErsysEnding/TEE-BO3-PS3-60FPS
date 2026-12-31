#!/bin/sh
# runall.sh name...: runs the versions over the six shadow lists of the snapshot r20, results in run/<name><list>.bin
cd @BO3_WSL@/build/wf2/shadow/run; S=@BO3_WSL@/logs/snap/${SNAP:-r20}/mem.bin
for n in "$@"; do echo "== $n"; for t in ${T:-23 24 25 26 27 28}; do timeout 100 /tmp/shadow/$n $S $n$t.bin $t; done; done
