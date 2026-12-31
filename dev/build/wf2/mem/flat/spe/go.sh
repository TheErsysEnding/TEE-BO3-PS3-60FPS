#!/bin/sh
cd @BO3_WSL@/build/wf2/mem/flat/spe || exit 1
gcc -O2 -msse4.1 -w -o sim sim.c -lm || exit 1
for r in frame2 frame3; do ./sim @BO3_WSL@/logs/snap/$r/frame.cmd spe_$r.bin 384d6500 184000 flat.bin S=0x$(awk '$3=="S"{print $1}' flat.sym) "$@"; done
