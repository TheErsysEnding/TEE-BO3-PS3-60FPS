#!/bin/sh
# live_start.sh log [config ...]: starts the measuring build with free room (zm19s), brings it into round 20 with the full horde (700/850) and loads finished parts (switched off, places not hooked yet)
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/$1; shift; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-200 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 8; }
step python -u autorun.py quit
step python -u up.py "Zombies 19 Abschnitt"
step python -u autorun.py start 0
step python -u autorun.py clock 700
step python -u zkill.py
step python -u crowdbase.py 2
for c in "$@"; do step python partlive.py $c upload; done
echo "FERTIG $(date +%T)" >> $L
