#!/bin/sh
# after vorn23.sh: fresh start with the new plugin (36 switch sets), then the queue logs/queue.txt is worked off
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s
for i in $(seq 1 400); do grep -q "FERTIG\|ABBRUCH" ../logs/vorn23.txt && break; sleep 3; done
sh live_start.sh live24.txt; grep -q ABBRUCH ../logs/live24.txt && exit 1
exec sh conq.sh 0
