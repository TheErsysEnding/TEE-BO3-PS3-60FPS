#!/bin/sh
cd @BO3_WSL@/build/wf2/attack_cond/run; W=/tmp/ac
for s in "r20 1b7e510" "fire 1b7ef40"; do set -- $s; M=@BO3_WSL@/logs/snap/$1/mem.bin
VIEW=$2 SHOW=1c3c:86.93.21 $W/Dold $M $W/x.bin 29 | grep '@1c3c' | awk '{print $3, $5, $7}' > ../out/surf_$1.txt; wc -l ../out/surf_$1.txt; head -3 ../out/surf_$1.txt; done
