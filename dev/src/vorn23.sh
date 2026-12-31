#!/bin/sh
# after fill23.sh: physics jobs in the front queue of the SPEs (words e13894, e138c4), alone and together with the part fill
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/vorn23.txt; :> $L
for i in $(seq 1 400); do grep -q "FERTIG\|ABBRUCH" ../logs/fill23.txt && break; sleep 3; done
step() { echo "== $(date +%T) $*" | cut -c1-260 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 4; }
F=2c98840; N="w32 e13894 0,w32 e138c4 0"; V="w32 e13894 e46850,w32 e138c4 e46850"
step python -u statab.py 14 0 "alt=w32 $F 0,$N" "fill=w32 $F 1,$N" "vorn=w32 $F 0,$V" "beide=w32 $F 1,$V"
step python -u statab.py 14 1 "alt=w32 $F 0,$N" "fill=w32 $F 1,$N" "vorn=w32 $F 0,$V" "beide=w32 $F 1,$V"
echo "FERTIG $(date +%T)" >> $L
