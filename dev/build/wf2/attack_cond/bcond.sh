#!/bin/sh
# bcond.sh: part B's words in the three jobs: every list type of both snapshots, old and new; the outputs that hold more than the head go to out/b
cd @BO3_WSL@/build/wf2/attack_cond/run; W=/tmp/ac; O=../out/b; mkdir -p $O
for s in "r20 1b7e510 39d7000c" "fire 1b7ef40 39d4000c"; do set -- $s; M=@BO3_WSL@/logs/snap/$1/mem.bin
for l in $(seq 0 38); do for x in "Dold Db" "Lold Lb" "Bold Bb"; do for y in $x; do
 case $y in D*) P= ;; *) P=$3=1 ;; esac
 VIEW=$2 POKE=$P LIM=60000000 $W/$y $M $W/b_$y.bin $l > $W/t.txt 2>&1; r=$?
 n=$(stat -c %s $W/b_$y.bin); [ $r = 0 ] && [ $n -gt 3000 ] && cp $W/b_$y.bin $O/${y}_$1_$2_$l.bin && printf '%s %s %s: %s bytes; ' $1 $l $y $n
 [ $r != 0 ] && [ $y = Dold -o $y = Lold -o $y = Bold ] && tail -1 $W/t.txt | cut -c1-90 | sed "s/^/   ($1 $l $y does not run: /; s/$/)/" >> $W/bad.txt
done; done; done; echo; done; sort $W/bad.txt | cut -c1-70 | uniq -c | head -40; rm -f $W/bad.txt
