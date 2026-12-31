#!/bin/sh
# special.sh: all special cases once more with the present program (small ring, moved window, switch, pause, wipe, drift), result in run/special.txt
cd @BO3_SH@/build/wf2/shadow/mesh
sh mring.sh
for t in "r20 200 3" "fire 200 4"; do set -- $t; echo "=== small ring $1 seed $3"; L=23,24,25 sh mtests.sh ring $1 $2 BLOB=../ring.bin@0xd42000 LATE=2 POISON=1 CHECK=1 SEED=$3; done
echo "=== switch fire"; R=69,71,119 L=23,24,25 sh mref.sh mesh fire 120 SWITCH=40,44,70,71,100 CHECK=1 LATE=1 POISON=1 SEED=31
echo "=== pause fire"; R=69,75,119 L=23,24,25 sh mref.sh mesh fire 120 PAUSE=70 CHECK=1 LATE=1 POISON=1 SEED=32
echo "=== wipe r20"; R=59,61,119 L=23,24,25 sh mref.sh mesh r20 120 WIPE=60 CHECK=1 LATE=1 POISON=1 SEED=33
echo "=== window r20"; R=60,139 L=23,24,25 sh mref.sh mesh r20 140 SHIFT=1 SHIFT0=40 CHECK=1 LATE=1 POISON=1 SEED=34
echo "=== end"
