#!/bin/sh
# new2.sh : more tests of the new filter: made-up mistakes, nearly full memory, all switch values, several jobs in a row without reloading
cd @BO3_WSL@/build/wf2/attack_models_b/sim || exit 1; export BLOB=${BLOB:-new.bin}
RUNS=2 sh evil.sh 1 8 > run/new_evil.txt 2>&1
sh full.sh 4 > run/new_full.txt 2>&1
sh sw.sh 4 > run/new_sw.txt 2>&1
N=6 sh seq.sh > run/new_seq.txt 2>&1
echo finished
