#!/bin/sh
# version 19 again (room of the SPE programs free for live tests), new plugin: which data does the processor wait for
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain22a.txt; :> $L
for i in $(seq 1 60); do grep -q "FERTIG\|ABBRUCH" ../logs/chain21f.txt && break; sleep 5; done
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
step python -u autorun.py quit
step python -u up.py "Zombies 19 Abschnitt"
step python -u autorun.py start 0
step python -u autorun.py clock 700
step python -u zkill.py
step python -u crowdbase.py 1
step python -u regtake.py q0 30 0
step python -u regtake.py q1 30 1
echo "FERTIG $(date +%T)" >> $L
