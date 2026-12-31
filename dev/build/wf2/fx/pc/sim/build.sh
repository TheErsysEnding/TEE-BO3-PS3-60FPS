#!/bin/sh
cd @BO3_WSL@/build/wf2/fx/pc/sim && gcc -O2 -march=native -ffp-contract=off -w -I../../../sim -o rsxsim_l rsxsim_l.c -lm -lpthread && ls -la rsxsim_l
