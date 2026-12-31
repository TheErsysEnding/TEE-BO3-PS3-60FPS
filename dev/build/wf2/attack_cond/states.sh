#!/bin/sh
# states.sh: histogram of the state words at our draws (depth and light program, both snapshots)
cd @BO3_WSL@/build/wf2/attack_cond/run; W=/tmp/ac
for s in "r20 1b7e510 39d7000c" "fire 1b7ef40 39d4000c"; do set -- $s; M=@BO3_WSL@/logs/snap/$1/mem.bin
VIEW=$2 SHOW=15260:15.4 $W/Dm $M $W/x.bin 29 > $W/x.txt; echo "$1 depth: $(tail -2 $W/x.txt | head -1)"; grep '@15260' $W/x.txt | awk '{print $3}' | sort | uniq -c | sort -rn | head -20
VIEW=$2 POKE=$3=1 SHOW=1f9d0:15.4 $W/Lm $M $W/x.bin 2 > $W/x.txt; echo "$1 light: $(tail -2 $W/x.txt | head -1)"; grep '@1f9d0' $W/x.txt | awk '{print $3}' | sort | uniq -c | sort -rn | head -40
done
