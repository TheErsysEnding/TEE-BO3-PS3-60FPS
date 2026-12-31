#!/bin/sh
# watch.sh: one line per finished queue line, per new line of the agents' boards (for the Monitor tool)
cd @BO3_SH@
a=$(wc -l < logs/queue.log); b=$(wc -l < build/wf1/READY.md); c=$(wc -l < build/wf2/READY.md); d=$(wc -l < build/wf2/REQUESTS.md)
while true; do
  sleep 6
  n=$(wc -l < logs/queue.log); if [ "$n" -gt "$a" ]; then sed -n "$((a+1)),${n}p" logs/queue.log | grep -a -E "^FERTIG|ABBRUCH|FEHLER|Traceback|^ENDE" | cut -c1-200; a=$n; fi
  n=$(wc -l < build/wf1/READY.md); if [ "$n" -gt "$b" ]; then sed -n "$((b+1)),${n}p" build/wf1/READY.md | cut -c1-420; b=$n; fi
  n=$(wc -l < build/wf2/READY.md); if [ "$n" -gt "$c" ]; then sed -n "$((c+1)),${n}p" build/wf2/READY.md | grep -v "| lead |" | cut -c1-420; c=$n; fi
  n=$(wc -l < build/wf2/REQUESTS.md); if [ "$n" -gt "$d" ]; then sed -n "$((d+1)),${n}p" build/wf2/REQUESTS.md | cut -c1-420 | sed 's/^/ANFRAGE /'; d=$n; fi
done
