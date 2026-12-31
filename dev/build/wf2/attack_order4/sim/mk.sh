#!/bin/sh
cd @BO3_WSL@/build/wf2/attack_order4/sim && gcc -O2 -frounding-math -fno-strict-aliasing -w -o /tmp/ao4_m4 m4.c -lm
