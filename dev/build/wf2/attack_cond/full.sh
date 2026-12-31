#!/bin/sh
# full.sh: the command memory of the game runs out in the middle of the lists (pool counter near its end, n = pieces that are left)
cd @BO3_WSL@/build/wf2/attack_cond/run; O=../out/o; W=/tmp/ac
for s in "r20 1b7e510 39d7000c" "fire 1b7ef40 39d4000c"; do set -- $s; M=@BO3_WSL@/logs/snap/$1/mem.bin
for n in 1 2 3 4 5 6 7 8 9 10; do P=$(printf '%x' $((0x375b00 - n * 0x4000))); for x in Dold Dm; do VIEW=$2 POKE=1b64ee8=$P $W/$x $M $O/${x}_$1f${n}_$2_29.bin 29 > /dev/null; done
for x in Lold Lm; do VIEW=$2 POKE=1b64ee8=$P,$3=1 $W/$x $M $O/${x}_$1f${n}_$2_2.bin 2 > /dev/null; done; done; done
