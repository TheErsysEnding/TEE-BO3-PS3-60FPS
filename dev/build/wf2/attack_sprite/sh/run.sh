#!/bin/sh
# run.sh sn name end(hex) [frame index]: the shortener job over the list sh/<name>_<sn>.mem
J=@BO3_WSL@/build/wf2/attack_sprite; W=/tmp/atksprite/sh; cd $J/sh/run
export MEMF=$J/sh/$2_$1.mem INL="0 40010000 $3 ${4:-0}000000"
$W/job @BO3_WSL@/logs/snap/$1/mem.bin $W/$2_$1.out 0 > $W/$2_$1.txt 2>&1; echo "exit $?"; tail -3 $W/$2_$1.txt | cut -c1-600; cp $W/$2_$1.out $J/sh/
