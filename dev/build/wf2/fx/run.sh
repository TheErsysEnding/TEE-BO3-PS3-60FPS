#!/bin/sh
# run.sh build | run.sh <options of rsxsim>: my own copy of the simulator (paths relative to build/wf2/fx)
cd @BO3_WSL@/build/wf2/fx || exit 1
if [ "$1" = build ]; then exec gcc -O2 -march=native -ffp-contract=off -Wall -Wno-unused-function -Wno-unused-variable -Wno-parentheses -Wno-misleading-indentation -o sim/rsxsim sim/rsxsim.c -lm -lpthread; fi
exec ./sim/rsxsim "$@"
