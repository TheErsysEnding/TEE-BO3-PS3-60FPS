#!/bin/sh
# watch2.sh: one line per new line on the boards of processor round 2 (for the Monitor tool)
cd @BO3_SH@
a=$(wc -l < build/wf1/READY2.md); b=$(wc -l < build/wf1/REQUESTS2.md)
while true; do
  sleep 7
  n=$(wc -l < build/wf1/READY2.md); if [ "$n" -gt "$a" ]; then sed -n "$((a+1)),${n}p" build/wf1/READY2.md | grep -v "| lead |" | cut -c1-420; a=$n; fi
  n=$(wc -l < build/wf1/REQUESTS2.md); if [ "$n" -gt "$b" ]; then sed -n "$((b+1)),${n}p" build/wf1/REQUESTS2.md | cut -c1-420 | sed 's/^/ANFRAGE2 /'; b=$n; fi
done
