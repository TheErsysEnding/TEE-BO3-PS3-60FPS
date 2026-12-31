#!/bin/sh
# flive.sh snap rounds [ENV...]: like full.sh, with the job and the program of the live part
cd @BO3_SH@/build/wf2/shadow/mesh; sed 's#work/final/prog.bin@0xd3bb00#work/live/prog.bin@0xda0100#g; s#/mesh/full #/mesh/live #g; s#out/fref_#out/lref_#g; s#out/full_#out/live_#g; s#fref_%s#lref_%s#; s#full_%s#live_%s#' full.sh > work/live.sh; sh work/live.sh "$@"
