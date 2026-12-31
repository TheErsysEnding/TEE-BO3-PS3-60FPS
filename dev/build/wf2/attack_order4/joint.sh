#!/bin/sh
# joint.sh [runs] [options]: r_draw_lit with my figure lists (lit5) against the same program with the driver of the models' own lists in it (litall = complete build with both parts), strict simulator of attack_models_b (only read), scenes of mkscene.py ... 5
cd @BO3_WSL@/build/wf2/attack_order4/run || exit 1
S=@BO3_WSL@/build/wf2/attack_models_b/lit2/spe; N=${1:-6}; [ $# -gt 0 ] && shift
for s in ${SC:-r20v5 firev5}; do for f in 1 0; do
 r() { l=$1; n=$2; shift 2; echo "=== $s $f list $l $*"; timeout 250 $S ${s}_$f.txt lit $l $f ../bin/lit5.bin ../bin/litall.bin ../bin/ilists_d3ec80.bin@d3ec80 $n sw=${SW:-0x3d} vb=1 print=3 "$@" 2>&1; }
 r 2,13 $N; r 2 $N prev=13; r 13 $N prev=2; r 2 $N prev=2; r 2,13 $N used=0x340000; r 2 $N lat=1200 bw=60
done; done
