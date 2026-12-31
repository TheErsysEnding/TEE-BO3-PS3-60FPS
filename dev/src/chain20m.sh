#!/bin/sh
# 2026-12-30: version 19: three fresh starts, then the clean version onto the console
export PYTHONIOENCODING=utf8 BUILD=bo3zm19m; L=../logs/chain20m.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
step python -u autorun.py clock 500
step python -u autorun.py quit
step python -u startloop.py 3 40
step python -u up.py "Zombies 19 Zum Spielen"
echo "FERTIG $(date +%T)" >> $L
