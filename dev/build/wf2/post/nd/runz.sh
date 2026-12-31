#!/bin/sh
# runz.sh build | cases.bin n : eqz in WSL (own folder /tmp/postnd)
W=/tmp/postnd; mkdir -p $W; cd @BO3_WSL@/build/wf2/post/nd || exit 1
if [ "$1" = build ]; then gcc -O2 -march=native -ffp-contract=off -w -I c -I ../dz/c -I ../../sim -o $W/eqz c/eqz.c -lm && echo built; exit; fi
n=$2; j=0; P=${J:-4}; s=$(( (n + P - 1) / P )); while [ $j -lt $P ]; do $W/eqz $1 $((j * s)) $(((j + 1) * s)) > $W/o$j & j=$((j + 1)); done; wait; j=0; while [ $j -lt $P ]; do cat $W/o$j; j=$((j + 1)); done
