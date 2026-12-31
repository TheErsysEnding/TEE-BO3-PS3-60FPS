#!/bin/sh
# r20_start.sh log: from the XMB (cursor on the disc icon) into round 20 with the full horde, at the end 500/650
export PYTHONIOENCODING=utf8 BUILD=${BUILD:-bo3zm19s}; L=../logs/$1; shift; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-200 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 8; }
step python -u autorun.py start 0
step python -u autorun.py clock 700
step python -u zkill.py
step python -u crowdbase.py 2
step python -u autorun.py clock ${1:-500}
echo "FERTIG $(date +%T)" >> $L
