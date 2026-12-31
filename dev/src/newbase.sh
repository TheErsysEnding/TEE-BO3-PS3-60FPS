#!/bin/sh
# newbase.sh log "Folder" parts.json : running game -> XMB -> other EBOOT -> map -> checks of the map load parts -> round 20 with the full horde, measured at 700/850 and 500/650
export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1 BUILD=${BUILD:?}; L=../logs/$1; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-200 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 8; }
[ -n "$NOQUIT" ] || step python -u autorun.py quit
step python -u up.py "$2"
step python -u autorun.py start 0
step python -u v20check.py $3
[ -n "$QUICK" ] || step python -u autorun.py clock 700
step python -u zkill.py
[ -n "$QUICK" ] || { step python -u crowdbase.py 4; step python -u autorun.py clock 500; step python -u crowdbase.py 4; }
step python -u v20check.py $3
echo "FERTIG $(date +%T)" >> $L
