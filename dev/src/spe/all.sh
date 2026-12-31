#!/bin/sh
# all.sh blob ...: compile for the SPE, rebuild on the PC, run, compare (Git Bash, from anywhere).  SRC=fpow.c|fpov.c, D=spe2 (work, default) | spe (what fpospe.py loads), OPT, EA, PROF=1, TRACE
export PYTHONIOENCODING=utf8; D=${D:-spe2}; B=@BO3@/build/$D; cd $B || exit 1
MSYS_NO_PATHCONV=1 wsl -e sh -c "MAIN=${MAIN:-fpo_spu.c} SRC=${SRC:-fpow.c} OUT=build/$D OPT=${OPT:-O2} sh @BO3_WSL@/src/spe/build.sh ${EA:-2c96400} 2>&1 | grep -v '^ *[0-9a-f]*:' | grep 'bin\|error\|warning\|_end'" </dev/null
python ../../src/spe/spusim.py sim.c $B/r_shaderpatch.bin@4000:2728-28c8,43f0-44b0 $B/stub.bin@9900 $B/fpo.bin@20e00 && MSYS_NO_PATHCONV=1 wsl -e sh -c "D=$D TRACE=${TRACE:-0} TAILN=$TAILN sh @BO3_WSL@/src/spe/simrun.sh $*" </dev/null
