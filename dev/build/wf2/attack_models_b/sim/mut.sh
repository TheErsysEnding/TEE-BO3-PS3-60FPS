#!/bin/sh
# mut.sh : builds the filters with deliberate mistakes and runs each one (fire, list 29 and 1, some random runs); prints only what is reported in the filter
cd @BO3_WSL@/build/wf2/attack_models_b/filt || exit 1
L=${MUT:-$(cat mut/list.txt)}; B=; for n in $L; do B="$B mut/$n"; done; sh build.sh $B
cd ../sim/run || exit 1
for n in $L; do [ -f ../../filt/mut/$n.bin ] || continue; echo "== $n"; for j in depth:29 bsp:7; do timeout 60 ../spe fire.txt ${j%:*} ${j#*:} 0 ${j%:*}_o.img ${j%:*}_n.img ../../filt/mut/$n.bin@d98000 ${1:-9} print=0 vb=1 minst=60 used=0x1c0000 2>&1 | grep "x .*filter\|other content\|only in the new\|stopped at\|x other\|x list\|x command\|x ranges\|x unknown\|another list\|x stack\|x changed\|x depends\|hook\|x address" | grep -v "in the game; 1[34]" | sort | uniq -c | sort -rn | head -7 | cut -c1-230; done; done
