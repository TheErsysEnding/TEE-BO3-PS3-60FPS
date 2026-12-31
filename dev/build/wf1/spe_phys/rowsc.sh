#!/bin/sh
# rowsc.sh coll_new [ovl@ea] [glue]: rows of collision jobs (and mixed ones), random turns, original against new; the solver stays the original one
P=../r2_waitscene; O=$P/spe_nuge_physics.bin; C=$P/spe_nuge_collision.bin; H=cap/fire_1_phys.bin; K=cap/fire_0_coll.bin; bad=0; n=0
t() { a=$(./simrun img=$O,$C caps=$1 q=1 $2 | cut -d' ' -f1 | tr '\n' ' '); b=$(./simrun img=$O,$N caps=$1 q=1 $X $2 | cut -d' ' -f1 | tr '\n' ' '); n=$((n+1)); if [ "$a" = "$b" ] && [ -n "$a" ]; then :; else bad=$((bad+1)); echo "DIFFERENT $1 $2: $a / $b"; fi; }
N=$1; X=""; [ -n "$2" ] && X="mem=$2"; [ -n "$3" ] && X="$X glue=$3"
t $K,$K,$K n=1; t $K,$H,$K,$H,$K n=1
for s in 1 2 3 4 5 6 7 8; do t $K,$K,$H,$K "n=3 mode=rand seed=$s"; t $K,$K,$H,$K "n=6 mode=rand seed=$s"; done
for l in 0 1 2; do t $K,$K "n=1 late=$l"; t $K,$K,$H,$K "n=3 late=$l lat=2500 atl=1500 mode=rand seed=7$l"; done
echo "$n rows, $bad different"
