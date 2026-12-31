#!/bin/sh
cd @BO3_WSL@/build/wf2/attack_models_b/lit2 || exit 1
gcc -O2 -msse4.1 -w -o spe spe.c -lm && ls -l spe
