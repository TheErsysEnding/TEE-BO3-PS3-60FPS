#!/bin/sh
# run.sh build | run.sh <options>: my own copy of the simulator (state of 20:40), paths relative to this folder
cd @BO3_WSL@/build/wf2/post/sim || exit 1
if [ "$1" = build ]; then exec gcc -O2 -march=native -ffp-contract=off -w -o rsxsim rsxsim.c -lm -lpthread; fi
exec ./rsxsim "$@"
