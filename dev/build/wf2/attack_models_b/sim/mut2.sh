#!/bin/sh
# mut2.sh runs : deliberate mistakes in the new common filter (filt/mut2, made by mutate2.py); each one with fire list 29 and 7, prints only what is reported
cd @BO3_WSL@/build/wf2/attack_models_b/filt || exit 1
L=${MUT:-$(cat mut2/list.txt)}; B=; for n in $L; do B="$B mut2/$n"; done; sh build.sh $B
cd ../sim/run || exit 1
F='grep "x .*filter\|other content\|only in the new\|stopped at\|x other\|x list\|x command\|x ranges\|x unknown\|x stack\|x changed\|x depends\|hook\|x address\|x wrong note\|x limit\|Segm\|was changed\|x over\|x bad"'
for n in $L; do [ -f ../../filt/mut2/$n.bin ] || { echo "== $n: does not fit"; continue; }; echo "== $n"; for j in depth:29 bsp:7; do J="${j%:*} ${j#*:} 0 ${j%:*}_o.img ${j%:*}_n.img ../../filt/mut2/$n.bin@d98000 ${1:-6}"; case $n in
 g_top|g_top2) C="timeout 60 ../spe2 fire.txt $J print=0 evil=3 evk=3 noforeign=0";;
 g_deep*) C="timeout 90 ../spe fire.txt $J print=0 vb=1 sub=0x1400";;
 g_dead*) C="timeout 90 ../spe2 fire.txt $J print=0 vb=1 evil=${EV:-3} evk=40 noforeign=1";;
 g_far*) C="timeout 90 ../spe2 fire.txt $J print=0 vb=1 evil=${EV:-3} evk=64 noforeign=1";;
 g_call*) C="timeout 60 ../spe2 fire.txt $J print=0 vb=1 evil=${EV:-3} evk=16 noforeign=1";;
 g_over*|g_zero) C="timeout 60 ../spe2 fire.txt $J print=0 evil=${EV:-3} evk=12 noforeign=1";;
 g_*) C="timeout 60 ../spe fire.txt $J print=0 vb=1 pprev=0x340000 pnote=25 capchk=1";;
 *) C="timeout 60 ../spe fire.txt $J print=0 vb=1 minst=60 used=0x1c0000";; esac
 $C 2>&1 | eval $F | grep -v "in the game; 1[34]" | sort | uniq -c | sort -rn | head -6 | cut -c1-230; done; done
