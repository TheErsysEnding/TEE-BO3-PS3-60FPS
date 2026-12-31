#!/bin/sh
# rsp.sh name snapshot out parameters : runs a job with inline parameters
cd @BO3_WSL@/build/wf2/fx/job/run; INL=$4 /tmp/fxjob/$1 @BO3_WSL@/logs/snap/$2/mem.bin /tmp/fxjob/$3.out 0 | tail -${5:-6} | cut -c1-500
