#!/bin/sh
cd @BO3_WSL@/build/wf2/attack_models_b/sim || exit 1
gcc -O2 -msse4.1 -Wall -Wno-misleading-indentation -Wno-unused-value -Wno-unused-variable -o spe2 spe2.c -lm 2>&1 | head -40
ls -l spe2
