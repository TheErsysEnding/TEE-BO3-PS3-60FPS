#!/bin/sh
# all.sh blob runs : chains X, d, Y (d = list with our driver) on one SPE without loading; prints one line per chain that is not right, and the number of right ones
cd @BO3_WSL@/build/wf2/attack_flat/lit/run || exit 1; B=@BO3_WSL@/build/wf2/attack_models_b/lit2/run; L=$1; N=$2; ok=0; bad=0
for s in ${SNAPS:-r20c33 fire33}; do for d in ${DS:-2 13}; do for x in ${XS:-14 17 9 2 13 19}; do for y in ${YS:-14 17 9 2 13 19 23 7}; do
r=$(timeout 250 ../spe $B/$s.txt lit $y ${FD:-0} lit_o.img lit_n.img $L@d98000 $N print=0 sw=${SW:-0x3d} vb=1 capchk=0 chain=$x.$d 2>&1); rc=$?
w=$(echo "$r" | sed -n '/with filter errors/,$p' | grep -E "other command|stopped|not mapped|Segm|does not|only in the new|another list [1-9]|unknown data in the game|in the hook|foreign|transfer" | grep -v "original" | cut -c1-120 | head -3 | tr '\n' ';')
if [ $rc != 0 ] || [ -n "$w" ]; then bad=$((bad+1)); echo "$s $x.$d>$y rc $rc: $w"; else ok=$((ok+1)); fi; done; done; done; done; echo "$L right $ok not right $bad"
