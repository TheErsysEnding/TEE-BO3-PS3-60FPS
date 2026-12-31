#!/bin/sh
# after the hang (stubs were written over two old test stubs at d15600): restart, then the first test of the hints, stubs at d16000
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain22c.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 8; }
step python -u restart.py
step python -u autorun.py start 0
step python -u autorun.py clock 700
step python -u zkill.py
step python -u layout/hintload.py a
step python -u statab.py 16 0 "alt=words 0" "neu=words 1"
step python -u statab.py 16 1 "alt=words 0" "neu=words 1"
echo "FERTIG $(date +%T)" >> $L
