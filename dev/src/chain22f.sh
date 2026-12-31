#!/bin/sh
# upper limits: how much faster is the picture when the server frame or the sound job does nothing
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain22f.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-200 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
S1="code 5e8168 $1"; S0="code 5e8168 60000000"; T1="code 5f9884 $2"; T0="code 5f9884 60000000"
for fire in 0 1; do
step python -u statab.py 9 $fire "alt=$S1,$T1" "ohneTon=$S1,$T0" "ohneServer=$S0,$T1" "ohneBeide=$S0,$T0" "alt2=$S1,$T1"
done
echo "FERTIG $(date +%T)" >> $L
