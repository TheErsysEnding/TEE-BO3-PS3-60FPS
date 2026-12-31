#!/bin/sh
# hel.sh: the four helper functions of the original and of the changed programs against each other
cd @BO3_WSL@/build/wf2/attack_cond/run; W=/tmp/ac
for x in Dold Dh Dm Lold Lh Lm; do o=$(sed -n 's/.*for f in \(.*\); do \[ -f.*/\1/p' $x.sh | sed "s#\([0-9a-f]*_[0-9a-f]*\)#$W/\1.o#g"); case $x in D*) f="968 9f8 aa0 b48";; *) f="1838 18c8 1970 1a18";; esac
gcc -O1 -w -I. -o $W/hel_$x ../hel.c $o ${x}_main.c || exit 1; $W/hel_$x $x.img $f > $W/hel_$x.txt; done
cat $W/hel_Dold.txt; for x in Dh Dm; do cmp $W/hel_Dold.txt $W/hel_$x.txt && echo "$x: the same as the original"; done; for x in Lh Lm; do cmp $W/hel_Lold.txt $W/hel_$x.txt && echo "$x: the same as the original"; done; grep -c 'errors 0' $W/hel_*.txt
