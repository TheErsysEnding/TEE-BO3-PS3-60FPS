#!/bin/sh
# twoviews.sh version from to pictures: split screen with the real table size, several seeds
N=$1; D=@BO3_WSL@/build/wf2/attack_shadow/bench
for x in $(seq $2 $3); do for s in r20 fire; do echo "$N seed $x $s: $(MAXBAD=1000000 sh $D/t.sh $N $4 PAR=1 LATE=1 SEED=$x VIEWS=2 SKIP=40 SNAP=$s 2>&1 | grep 'RESULT' | sed 's/;.*wrong pictures/; wrong pictures/' | cut -c1-200)"; done; done
