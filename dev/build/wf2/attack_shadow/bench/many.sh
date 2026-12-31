#!/bin/sh
# many.sh version from to pictures [ENV=..]: random meshes and lamps, one line per seed
N=$1; A=$2; B=$3; P=$4; shift 4; D=@BO3_WSL@/build/wf2/attack_shadow/bench
for x in $(seq $A $B); do echo "seed $x: $(sh $D/t.sh $N $P SEED=$x SCR=$x LMOVE=$x "$@" | grep 'RESULT\|VIOL\|NOT EQ\|OVERWR' | tail -2 | cut -c1-330)"; done
