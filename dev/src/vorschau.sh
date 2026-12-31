#!/bin/sh
# vorschau.sh : version 20 preview with the plugin in the final layout, first start on the test console
export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1 BUILD=bo3zmt34m; L=../logs/start_vorschau.log; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-200 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; }
step python -u autorun.py quit; sleep 6
step python -u up.py "Zombies 20 Vorschau Leicht"; sleep 6
step python -u autorun.py start 0; sleep 3
step python -u v20check.py ../build/patch/zm_t34.parts.json
echo "FERTIG $(date +%T)" >> $L
