#!/bin/sh
# run.sh build | run.sh options : the simulator with the reports in memory
cd @BO3_WSL@/build/wf2/attack_rep/sim || exit 1
if [ "$1" = build ]; then exec gcc -O2 -march=native -ffp-contract=off -w -o repsim repsim.c -lm -lpthread; fi
exec ./repsim "$@"
