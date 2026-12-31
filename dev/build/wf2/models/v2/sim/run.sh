#!/bin/sh
# run.sh build | run.sh <options of rsxsim>: my copy of the simulator (build/wf2/sim of 22:05) with the option -patch
cd @BO3_WSL@/build/wf2/models/sim || exit 1
if [ "$1" = build ]; then exec gcc -O2 -march=native -ffp-contract=off -w -o /tmp/models_rsx rsxsim.c -lm -lpthread; fi
exec /tmp/models_rsx "$@"
