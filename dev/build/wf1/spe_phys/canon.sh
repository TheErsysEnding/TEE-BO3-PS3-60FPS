#!/bin/sh
# canon.sh coll_new [mem=... for its overlay]: results of the collision without their order, original against new
P=../r2_waitscene; O=$P/spe_nuge_physics.bin; C=$P/spe_nuge_collision.bin; H=cap/fire_1_phys.bin; K=cap/fire_0_coll.bin; N=$1; X=$2
want=$(./simrun img=$O,$C caps=$K q=1 canon=1 n=1 | cut -d' ' -f1); echo "original, one SPE: $want"; n=0; bad=0
t() { for r in $(./simrun img=$O,$1 caps=$2 q=1 canon=1 $3 | cut -d' ' -f1); do n=$((n+1)); [ "$r" = "$want" ] || { bad=$((bad+1)); [ $bad -lt 4 ] && echo "DIFFERENT $1 $2 $3: $r"; }; done; }
for s in 1 2 3; do t $C $K,$K "n=6 mode=rand seed=$s"; t $C $K,$K "n=3 mode=rand seed=$s"; done; t $C $K,$K n=6; echo "original against itself: $n results, $bad different"; n=0; bad=0
t $N $K,$K,$K "n=1 $X"; for l in 0 1 2; do for k in 1 2 3 6; do t $N $K,$K "n=$k late=$l $X"; done; done
for s in 1 2 3 4 5 6 7 8 9 10; do t $N $K,$K,$K "n=6 mode=rand seed=$s $X"; t $N $K,$K "n=3 mode=rand seed=$s late=1 $X"; t $N $K "n=2 mode=rand seed=$s late=2 lat=2500 atl=1500 $X"; done
echo "new: $n results, $bad different"
