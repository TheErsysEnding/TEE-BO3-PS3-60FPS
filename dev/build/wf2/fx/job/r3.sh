#!/bin/sh
# r3.sh name snapshot SHOW [lines]
cd @BO3_WSL@/build/wf2/fx/job/run; SHOW=$3 /tmp/fxjob/$1 @BO3_WSL@/logs/snap/$2/mem.bin /tmp/fxjob/x.out 0 > /tmp/fxjob/x.txt; grep "^@" /tmp/fxjob/x.txt | cut -d' ' -f1 | sort | uniq -c; head -${4:-40} /tmp/fxjob/x.txt | cut -c1-220; tail -2 /tmp/fxjob/x.txt | cut -c1-200
