#!/bin/sh
# v4.sh runs : the job r_draw_lit of order's version 4 + the driver of the second part, lists 2 and 13, both picture blocks, also behind each other without loading the program again
cd @BO3_WSL@/build/wf2/attack_models_b/v4/run || exit 1
B=../../lit2/run/lit.bin; S=../../lit2/spe; N=${1:-6}
for s in ${SC:-r20v4 firev4}; do for f in 1 0; do
 r() { l=$1; n=$2; shift 2; echo "=== $s $f list $l $*"; timeout 250 $S ${s}_$f.txt lit $l $f lit_o4.img lit_n4.img $B@d98000 $n sw=0x3d vb=1 print=3 "$@" 2>&1; }
 r 2,13 $N; r 2 $N prev=13; r 13 $N prev=2; r 2 $N prev=2; r 2,13 $N used=0x340000; r 2 $N lat=1200 bw=60
done; done
