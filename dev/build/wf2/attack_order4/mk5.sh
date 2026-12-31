#!/bin/sh
# mk5.sh: builds my form completely: culling program, both job programs, part.json for the patch, live form, copies for the simulator
export OPENBLAS_NUM_THREADS=1 PYTHONIOENCODING=utf8 BUILD=bo3zmt35s; cd @BO3@/build/wf2/attack_order4 || exit 1
MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/attack_order4/src/cull/build.sh </dev/null > run/cull.log 2>&1 || { tail -5 run/cull.log; exit 1; }; grep "_end\|cull.bin" run/cull.log | cut -c1-90
(cd src/part && python mkpart.py final 2>&1 | tail -1 | cut -c1-200 && python mkpart.py live4 2>&1 | tail -1 | cut -c1-200) && python get5.py
