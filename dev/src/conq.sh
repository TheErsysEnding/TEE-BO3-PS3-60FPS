#!/bin/sh
# conq.sh [lines already done]: works through logs/queue.txt line by line (one console, one thing at a time); lines can be added while it runs. A line is a command run in src, "ende" stops. Output: logs/queue.log
# After a failed line the game is asked once: it answers = next line ("FEHLER"), it does not = everything stops ("ABBRUCH"), so that nobody writes into a game that hangs.
# ("KEINE ANTWORT" prints the last old answer behind it: on 2026-12-30 22:38 this was taken for an answer.)
# A line that begins with "!" must succeed, otherwise everything stops.
export PYTHONIOENCODING=utf8 BUILD=${BUILD:-bo3zm19s}; Q=../logs/queue.txt; L=../logs/queue.log; n=${1:-0}; touch $Q $L
while :; do
  n=$((n+1)); while [ $(wc -l < $Q) -lt $n ]; do sleep 3; done
  c=$(sed -n "${n}p" $Q | tr -d '\r'); [ -z "$c" ] && continue; [ "$c" = ende ] && { echo "ENDE $(date +%T)" >> $L; exit 0; }
  must=0; case "$c" in "!"*) must=1; c=${c#!};; esac
  echo "== $n $(date +%T) $c" | cut -c1-300 >> $L; sh -c "$c" >> $L 2>&1; r=$?
  if [ $r != 0 ]; then
    [ $must = 1 ] && { echo "ABBRUCH $r in Zeile $n: $c" | cut -c1-200 >> $L; exit $r; }
    sleep 6; python remote.py "where" 10 > ../logs/conq_where.log 2>&1; cat ../logs/conq_where.log >> $L
    { grep -q "client .* health" ../logs/conq_where.log && ! grep -q "KEINE ANTWORT" ../logs/conq_where.log; } || { echo "ABBRUCH $r in Zeile $n, das Spiel antwortet nicht: $c" | cut -c1-200 >> $L; exit $r; }
    echo "FEHLER $r in Zeile $n, das Spiel antwortet noch, weiter: $c" | cut -c1-200 >> $L
  fi
  echo "FERTIG $n $(date +%T)" >> $L; sleep 4
done
