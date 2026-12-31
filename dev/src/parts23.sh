#!/bin/sh
# parts23.sh log "variant=command,..." ... : loads nothing, compares switch sets in the horde, first calm, then with constant fire (used behind partlive.py ... upload)
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/$1; R=$2; shift 2
step() { echo "== $(date +%T) $*" | cut -c1-260 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 4; }
step python -u statab.py $R 0 "$@"
step python -u statab.py $R 1 "$@"
echo "FERTIG $(date +%T)" >> $L
