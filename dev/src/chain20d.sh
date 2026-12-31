#!/bin/sh
# 2026-12-30: chip experiments in the horde without fire, 500/650: more registers per program (fewer pixels in flight), cost of anti-aliasing and colour correction (first unit of the program replaced by a plain copy for the test)
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain20d.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 6; }
C="9e811700 c8011c9d c8000001 c8003fe1"
prog() { a=$1; shift; echo "w32 c${a}0 $1,w32 c${a}4 $2,w32 c${a}8 $3,w32 c${a}c $4"; }
step python -u remote.py "r32 c31c7840 4; r32 c31dc980 4; where" 6
step python -u remote.py "pad 150 0008; wait 900; where" 10
step python -u fpospe.py out
step python -u fpospe.py load
step python -u fpospe.py on
step python -u statab.py 8 0 "r0=w32 2c96418 0" "r1=w32 2c96418 1" "r2=w32 2c96418 2" "wieder0=w32 2c96418 0"
step python -u statab.py 8 0 "ohneFXAA=$(prog 31c784 $C)" "mitFXAA=$(prog 31c784 90802f00 0c011c9c 00020000 c800bfe1)"
step python -u statab.py 8 0 "ohneFarbe=$(prog 31dc98 $C)" "mitFarbe=$(prog 31dc98 8e801704 c8011c9d c8000001 c8003fe1)"
step python -u remote.py "r32 c31c7840 4; r32 c31dc980 4; where" 6
echo "FERTIG $(date +%T)" >> $L
