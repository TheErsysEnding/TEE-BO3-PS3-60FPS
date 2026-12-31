#!/bin/sh
O=@BO3_WSL@/build/wf2/fx/pc; cd @BO3_WSL@/build/wf2/fx/job/run
for s in fire r20; do LSDUMP=$O/ls_$s.bin /tmp/fxjob/old @BO3_WSL@/logs/snap/$s/mem.bin /tmp/fxjob/x.out 0 | tail -2 | cut -c1-200; done
