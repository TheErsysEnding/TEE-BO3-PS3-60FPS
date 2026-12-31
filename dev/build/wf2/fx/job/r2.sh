#!/bin/sh
cd @BO3_WSL@/build/wf2/fx/job/run; DMA=1 /tmp/fxjob/$1 @BO3_WSL@/logs/snap/$2/mem.bin /tmp/fxjob/x.out 0 > /tmp/fxjob/x.txt; tail -${3:-40} /tmp/fxjob/x.txt | cut -c1-200
