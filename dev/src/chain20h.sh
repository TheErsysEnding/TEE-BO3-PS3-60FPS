#!/bin/sh
# 2026-12-30: the game's own minimum register count (state byte 1200, set to 0 at 42a3a4 and after one pass of the post-processing at 3d4dac): also reaches the fixed programs
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain20h.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
v() { h=$(printf '%08x' $((0x38800000+$3))); echo "w32 2c96418 $1,w32 2c9641c $2,code 42a3a4 $h,code 3d4dac $h"; }
step python -u remote.py "r32 42a3a0 5; r32 3d4dac 1; code 42a3ac 38800000; wait 200; code 42a3a8 989f04b0; wait 500; r32 42a3a0 5; where" 12
step python -u pausab.py 3 4 "r0=$(v 0 0 0)" "spe8=$(v 8 1 0)" "spiel8=$(v 8 1 8)" "spiel10=$(v a 1 10)" "spiel12=$(v c 1 12)"
step python -u pausgpu.py 0 3 "r0=$(v 0 0 0)" "spe9=$(v 9 1 0)" "spiel9=$(v 9 1 9)" "spiel24=$(v 18 1 24)"
echo "FERTIG $(date +%T)" >> $L
