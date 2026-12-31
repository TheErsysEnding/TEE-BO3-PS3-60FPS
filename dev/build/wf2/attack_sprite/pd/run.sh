#!/bin/sh
# run.sh build | run.sh cases.blob0 cases.bin : tools of attack_fx in WSL (own folder /tmp/atksprite)
F=@BO3_WSL@/build/wf2/attack_sprite/pd; S=@BO3_WSL@/src/spe; W=/tmp/atksprite; X=@BO3_WSL@/build/wf2/fx/spe; mkdir -p $W; cd $F || exit 1
if [ "$1" = build ]; then
  gcc -O2 -march=native -ffp-contract=off -w -I c -I ../../sim -o $W/eq c/eq.c -lm || exit 1
  [ -x $W/simtest ] || { gcc -O1 -w -I$S -c -o $W/sim.o $X/sim.c && gcc -O1 -w -I$S -o $W/simtest $S/simtest.c $W/sim.o -lm; }
  echo built; exit; fi
if [ "$1" = short ]; then cd @BO3_WSL@/build; D=wf2/fx/spe $W/simtest $F/$2 $F/$3 | tail -${T:-3}; exit; fi
if [ "$1" = eq ]; then n=$3; j=0; P=${J:-4}; s=$(( (n + P - 1) / P )); while [ $j -lt $P ]; do $W/eq $2 $((j * s)) $(((j + 1) * s)) > $W/o$j & j=$((j + 1)); done; wait; j=0; while [ $j -lt $P ]; do cat $W/o$j; j=$((j + 1)); done; exit; fi
exec "$@"
