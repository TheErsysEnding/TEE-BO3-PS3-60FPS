#!/bin/sh
cd @BO3_WSL@/build/wf2/fx/job/run; /tmp/fxjob/$1 @BO3_WSL@/logs/snap/$2/mem.bin /tmp/fxjob/$1_$2.out 0 | tail -30 | cut -c1-600; ls -la /tmp/fxjob/$1_$2.out
