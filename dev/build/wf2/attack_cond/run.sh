#!/bin/sh
# run.sh [versions of depth] [versions of lit]: runs old and changed jobs on both snapshots with all kinds of lists, results /tmp/ac/o/<version>_<snapshot>_<view>_<list>.bin
cd @BO3_WSL@/build/wf2/attack_cond/run; W=/tmp/ac; O=$W/o; mkdir -p $O
D=${1:-Dold Dh Dm Ds}; L=${2:-Lold Lh Lm Ls}
one() { VIEW=$3 POKE=$5 $W/$1 @BO3_WSL@/logs/snap/$2/mem.bin $O/$1_$2_$3_$4.bin $4 > $W/t.txt; r=$?; }
for s in r20 fire; do for v in 1b7e510 1b7ef40; do
 [ $v = 1b7e510 ] && P=39d7000c=1 || P=39d4000c=1
 for l in 23 24 25 26 27 28 29 30; do for x in $D; do one $x $s $v $l; done; done
 for l in 0 2 3 4 9 10 11 13 14 17 19 22; do for x in $L; do one $x $s $v $l $P; done; done
done; done
# the folder is on the Linux side; copy what the Python check needs
mkdir -p @BO3_WSL@/build/wf2/attack_cond/out/o; cp $O/*_29.bin $O/*_2.bin @BO3_WSL@/build/wf2/attack_cond/out/o/
for x in $D; do n=0; g=0; for f in $O/Dold_*; do n=$((n+1)); cmp -s $f $(echo $f | sed "s/Dold/$x/") && g=$((g+1)) || echo "  $x differs: $(basename $f) $(cmp $f $(echo $f | sed "s/Dold/$x/") 2>&1 | cut -c1-20 >/dev/null; stat -c %s $f $(echo $f | sed "s/Dold/$x/") | tr '\n' ' ')"; done; echo "$x: $g of $n outputs byte for byte like the original"; done
for x in $L; do n=0; g=0; for f in $O/Lold_*; do n=$((n+1)); cmp -s $f $(echo $f | sed "s/Lold/$x/") && g=$((g+1)) || echo "  $x differs: $(basename $f) $(stat -c %s $f $(echo $f | sed "s/Lold/$x/") | tr '\n' ' ')"; done; echo "$x: $g of $n outputs byte for byte like the original"; done
