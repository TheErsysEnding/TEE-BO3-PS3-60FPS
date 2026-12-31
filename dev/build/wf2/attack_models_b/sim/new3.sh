#!/bin/sh
cd @BO3_WSL@/build/wf2/attack_models_b/sim || exit 1; export BLOB=${BLOB:-new.bin}
RUNS=3 sh evil.sh 1 ${1:-10} > run/new_evil.txt 2>&1
sh full.sh 6 > run/new_full.txt 2>&1
echo finished
