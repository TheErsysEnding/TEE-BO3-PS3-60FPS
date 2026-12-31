#!/bin/sh
# 2026-12-30: faster version of the shortening (fpow.c). Which programs are worth it: long / short from 40 units on / also the rain (from 30 on) / every program, same horde, 500/650, then pictures
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain20c.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 6; }
A="lang=w32 2c96404 0"; B="kurz40=w32 2c96404 1,w32 2c96408 28"; C="kurz30=w32 2c96404 1,w32 2c96408 1e"; D="alle30=w32 2c96404 5,w32 2c96408 1e"
step python -u remote.py "pad 150 0008; wait 900; where" 10
step python -u fpospe.py out
step python -u fpospe.py load
step python -u fpospe.py on
step python -u fpospe.py stat 2000
step python -u statab.py 9 0 "$A" "$B" "$C" "$D"
step python -u statab.py 9 1 "$A" "$B" "$C" "$D"
step python -u fpospe.py stat 2000
step python -u fpopic.py fp22 3 0,1,5,0
echo "FERTIG $(date +%T)" >> $L
