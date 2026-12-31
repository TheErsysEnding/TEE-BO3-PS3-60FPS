#!/bin/sh
# rows.sh res ovl@ea [coll image] [coll mem]: original against new in rows of jobs without loading, several SPEs, random turns, late transfers
P=../r2_waitscene; O=$P/spe_nuge_physics.bin; C=$P/spe_nuge_collision.bin; R=$1; M=$2; C2=${3:-$C}; H=cap/fire_1_phys.bin; K=cap/fire_0_coll.bin
bad=0; n=0
t() { a=$(./simrun img=$O,$C caps=$1 q=1 $2 | cut -d' ' -f1 | tr '\n' ' '); b=$(./simrun img=$R,$C2 caps=$1 q=1 mem=$M glue=${4:-e768-11068} $2 | cut -d' ' -f1 | tr '\n' ' '); n=$((n+1)); if [ "$a" = "$b" ] && [ -n "$a" ]; then :; else bad=$((bad+1)); echo "DIFFERENT $1 $2: $a / $b"; fi; }
t $H,$H,$H n=1; t $H,$H,$H n=2; t $H,$K,$H,$K,$H n=1; t $H,$K,$H,$H,$K n=3; t $K,$H,$H,$K,$H n=6; t $H,$H n=6
for s in 1 2 3 4 5 6 7 8; do t $H,$H,$K,$H "n=3 mode=rand seed=$s"; t $H,$H,$K,$H "n=6 mode=rand seed=$s"; done
for l in 0 1 2; do t $H,$H "n=1 late=$l"; t $H,$H,$K,$H "n=3 late=$l lat=2500 atl=1500 mode=rand seed=7$l"; done
echo "$n rows, $bad different"
