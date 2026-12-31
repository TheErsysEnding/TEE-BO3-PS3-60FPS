#!/bin/sh
cd @BO3_WSL@/build/wf2/shadow/sim || exit 1
if [ "$1" = build ]; then exec gcc -O2 -march=native -ffp-contract=off -w -o rsxsim rsxsim.c -lm -lpthread; fi
exec ./rsxsim "$@"
